"""Pack RB20 meshes into the single-file game using the common pivot/LOD codec."""
import sys,json,hashlib,os,tempfile,io,base64
from pathlib import Path
from PIL import Image
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
COMMON=ROOT.parent/'W11/source'
sys.path.insert(0,str(COMMON))
import pack as codec
assert Path(codec.__file__).resolve()==COMMON/'pack.py'
cache=codec.CACHE
portable='--portable' in sys.argv
source=ROOT.parent/'RB20.html' if portable else codec.GAME
def repaint():
    """Keep the car geometry and controls and replace any edited maps."""
    with source.open('rb') as document:
        line=next(row for row in document if row.startswith(b'<script id="rb20-data"'))
    data=json.loads(line.split(b'>',1)[1].rsplit(b'</script>',1)[0])
    del line
    maps=data['textures']
    assert len(maps)==33
    changed=0
    for name,uri in maps.items():
        master=ROOT/'textures'/(name+'.png')
        with Image.open(master) as image, Image.open(io.BytesIO(base64.b64decode(uri.split(',',1)[1]))) as old:
            if image.size!=old.size:
                raise ValueError(f'{master.name} must keep its original dimensions {old.size}')
            if image.convert('RGB').tobytes()==old.convert('RGB').tobytes():
                continue
        maps[name]=texture(master)
        print('Updated',master.name,flush=True)
        changed+=1
    (cache/'car.json').write_text(json.dumps(data,separators=(',',':')))
    print('Textures changed:',changed)
def texture(path):
    # Cache compression if only geometry or game code changed.
    key=hashlib.sha256(path.read_bytes()+b'RGB WebP lossless 92/5').hexdigest()[:22]
    out=cache/(key+'.webp')
    if not out.exists():
        im=Image.open(path).convert('RGB')
        # Preserve the original RGB channels, including fine normal gradients
        # and small lettering on the 6144 × 3072 nose sheet.
        with tempfile.NamedTemporaryFile(dir=cache,suffix='.webp',delete=False) as tmp:
            stage=Path(tmp.name)
        try:
            im.save(stage,lossless=True,quality=92,method=5)
            with Image.open(stage) as packed:
                assert packed.size==im.size and packed.convert('RGB').tobytes()==im.tobytes(),path
            stage.replace(out)
        finally:
            stage.unlink(missing_ok=True)
    return 'data:image/webp;base64,'+codec.b64(out.read_bytes())
def build():
    asset={'lod':[],'arms':codec.arms.payload(),
           'version':'RB20 • 2024 launch',
           'normal16':['FrontWing','Markings','Nose','Body_L','Body_R','Carbon'],
           'relief':{'FrontWing':.92,'Carbon':.88,'Nose':.58,'Markings':.69,'Body_L':.58,'Body_R':.58}}
    for i in range(3):
        f=cache/('RB20.glb' if i==2 else f'RB20-{i}.glb')
        groups,mats,plain,models=codec.meshes(f,i,fine_normals=asset['normal16'],
            preserve_uv=(*asset['normal16'],'Glove1','Nomex1','Microfibre','Slick','Sidewall'))
        if i:
            assert groups==asset['groups'] and plain==asset['plain']
        asset.update(groups=groups,materials=mats,plain=plain)
        asset['lod'].append(models)
    asset['textures']={p.stem:texture(p) for p in sorted((ROOT/'textures').glob('*.png'))}
    (cache/'car.json').write_text(json.dumps(asset,separators=(',',':')))
def publish():
    # Leave the other cars, renderer library and scenery in their original
    # byte streams. Transform only the lightweight page skeleton. This keeps
    # the Unicode edits bounded even when the game contains large GLBs.
    output=Path(os.environ.get('RB20_PAGE',codec.GAME))
    if portable:
        output=source.with_name('RB20-Custom.html')
        count=1
        while output.exists():
            count+=1
            output=source.with_name(f'RB20-Custom-{count}.html')
    marker=b'@@RB20.OFFLINE.PAYLOAD.'
    stamp=source.stat().st_mtime_ns
    assets={};lines=[]
    with source.open('rb') as page:
        for line in page:
            if len(line)>524288:
                key=marker+str(len(assets)).encode()
                if not line.startswith(b'<script id="rb20-data"'):
                    assets[key]=line
                lines.append(key+b'\n')
            else:
                assert marker not in line
                lines.append(line)
    html=b''.join(lines).decode('utf-8')
    if not portable:
        from launch import integrate
        html=integrate(html)
    key=marker+b'NEW'
    html=codec.swap(html,'<!-- RB20:asset -->','<!-- /RB20:asset -->',key.decode())
    # A livery-only rebuild can use the installed renderer while other
    # vehicles are being edited. A full rebuild still syncs all shared code.
    if not portable and '--keep-renderer' not in sys.argv:
        html=codec.swap(html,'// W11:renderer','// /W11:renderer',(COMMON/'w11.js').read_text().rstrip())
    with tempfile.NamedTemporaryFile(dir=output.parent,suffix='.rb20.tmp',delete=False) as stage:
        pending=Path(stage.name)
        try:
            writes=0
            for encoded in io.BytesIO(html.encode('utf-8')):
                line=encoded.rstrip(b'\n')
                if line==key:
                    stage.write(b'<script id="rb20-data" type="application/json">')
                    with (cache/'car.json').open('rb') as data:
                        while piece:=data.read(1048576):stage.write(piece)
                    stage.write(b'</script>\n');writes+=1
                elif line.startswith(marker):
                    stage.write(assets.pop(line))
                else:
                    stage.write(encoded)
            assert not assets and writes==1
            stage.flush()
            pending.chmod(source.stat().st_mode&0o777)
            assert source.stat().st_mtime_ns==stamp,'Game changed while packing. Retry --sync.'
            pending.replace(output)
        finally:
            pending.unlink(missing_ok=True)
    print('Offline game',output,output.stat().st_size,'bytes')
if __name__=='__main__':
    cache.mkdir(parents=True,exist_ok=True)
    if '--textures-only' in sys.argv:
        if not portable:
            raise SystemExit('Use --portable --textures-only from the game and model bundle.')
        repaint()
    elif '--sync' not in sys.argv:build()
    if '--cache' not in sys.argv:publish()
