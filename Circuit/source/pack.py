"""Sync world sources and compressed materials into the offline entry page."""
from pathlib import Path
import json,base64,sys,tempfile
here=Path(__file__).resolve().parent
html=here.parents[1]/'index.html'
stamp=html.stat().st_mtime_ns
slots={'// VD:x01\n':('// /VD:x01',b'\nconst x01Bake='+(here.parents[1]/'X01/source/occlusion.json').read_bytes().strip()+b';\n'+(here.parents[1]/'X01/source/x01.js').read_bytes().strip())}
for src in sorted(here.glob('*.js')):
    slots['// VD:'+src.stem+'\n']=('// /VD:'+src.stem,b'\n'+src.read_bytes().strip())
slots['// W11:renderer\n']=('// /W11:renderer',(here.parents[1]/'W11/source/w11.js').read_bytes().strip())
# The driving loop schedules the chrome probe with the two other lenses.
# Keep its implementation in the same atomic publication as the scheduler.
mp=here.parents[1]/'MP421/source'
slots['// MP421:reflection\n']=('// /MP421:reflection',b'\n'.join(
    (mp/name).read_bytes().strip() for name in ('wing_mirror.js','chrome.js','studio.js')))
if '--js' not in sys.argv:
    cuts={p.stem:base64.b64encode(p.read_bytes()).decode('ascii') for p in sorted((here.parent/'models').glob('*.bin'))}
    woodland=cuts.pop('woodland')
    assert cuts.keys()=={'road','single'}
    engines=(here.parents[1]/'Audio/engines.json').read_text('ascii').strip()
    assert '<' not in engines and set(json.loads(engines))=={'W11','RB20','MP421','points'}
    slots['<!-- VD:driver -->\n']=('<!-- /VD:driver -->',
         ('<script id="vd-woodland" type="application/octet-stream">'+woodland+'</script>\n'
          '<script id="vd-engines" type="application/json">'+engines+'</script>\n'
          '<script id="vd-gloves" type="application/json">'+json.dumps(cuts,separators=(',',':'))+'</script>').encode())
    sources={}
    for path in sorted((here.parent/'textures').glob('*.webp')):
        sources[path.stem]='data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
    slots['<!-- VD:materials -->\n']=('<!-- /VD:materials -->',
        ('<script id="vd-materials" type="application/json">'+json.dumps(sources,separators=(',',':'))+'</script>').encode())
# Scan marker lines once. Avoid copying the embedded cars for every JS module.
def compiled():
    active=None
    seen=set()
    with html.open('rb') as src:
        for line in src:
            if active is not None:
                if line.strip()==active:
                    yield line
                    active=None
                continue
            yield line
            if len(line)>80 or not line.startswith((b'// VD:',b'// W11:',b'// MP421:',b'<!-- VD:')):continue
            key=line.decode('utf-8')
            if key in seen:raise RuntimeError('Duplicate asset slot '+key.strip())
            if key in slots:
                seen.add(key)
                end,body=slots.pop(key)
                active=end.encode()
                yield body+b'\n'
    if active is not None or slots:
        raise RuntimeError('Missing asset slot '+repr((active,list(slots))))
contents=b''.join(compiled())
if '--check' in sys.argv:
    assert contents==html.read_bytes(),'Source files differ from embedded assets'
else:
    # The car and track can be edited independently. Do not publish a stale
    # copy of a vehicle if its build completed during the world update.
    with tempfile.NamedTemporaryFile(dir=html.parent,suffix='.html.tmp',delete=False) as output:
        output.write(contents)
    replacement=Path(output.name)
    try:
        replacement.chmod(html.stat().st_mode & 0o777)
        if html.stat().st_mtime_ns!=stamp:raise RuntimeError('Concurrent car update. Rerun pack.py.')
        replacement.replace(html)
    finally:
        replacement.unlink(missing_ok=True)
print(f'{len(contents)/1048576:.2f} MiB • {html.name}')
