"""Exercise the real restorer in an isolated directory. No downloads or writes to the user's build."""
import json,hashlib,tempfile,shutil,subprocess,sys
from pathlib import Path
from share import ROOT,WORK,GAME
def hashof(data):return hashlib.sha256(data).hexdigest()
def exercise(tmp):
    def put(name):
        p=tmp/name
        p.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/name,p)
    for name in ['restore_assets.py','Circuit/source/game_script.py','Nordschleife/Karussell/game/source/entry.js','Nordschleife/Karussell/game/source/share.py']:
        put(name)
    m=json.loads((ROOT/'project-assets.json').read_text())
    rows=m['files']
    main=next(r for r in rows if r['path']=='index.html')
    page=(ROOT/'index.html').read_bytes()
    start=page.rindex(b'// Karussell start\n')
    end=page.index(b'// Karussell end\n',start)+len(b'// Karussell end\n')
    original=page[:start]+page[end:]
    assert hashof(original)==main['base_sha256'] and hashof(page)==main['sha256']
    # Stand in for the original downloaded release with the same verified bytes in one cached part.
    asset='offline-base.part'
    cache=tmp/'.asset-cache'
    cache.mkdir()
    (cache/asset).write_bytes(original)
    h=hashof(original)
    m['parts'][asset]=[len(original),h]
    m['raw_parts'].append(asset)
    m['pieces'][h]=[asset,0,len(original)]
    main['chunks']=[h]
    for r in rows:
        name=r['path']
        if name.startswith(('Garage/data/','Garage/previews/')) or name=='Nordschleife/Karussell/previews/Karussell-1.png':
            put(name)
    (tmp/'project-assets.json').write_text(json.dumps(m))
    def restore(*args,code=0):
        p=subprocess.run([sys.executable,'restore_assets.py','--offline','--game',*args],cwd=tmp,text=True,capture_output=True)
        print(p.stdout.strip(),p.stderr.strip(),flush=True)
        assert p.returncode==code
        return p.stdout
    restore()
    assert (tmp/'index.html').read_bytes()==page
    count=restore('--verify').strip()
    assert count=='32 of 32 verified'
    (tmp/'index.html').write_bytes(original)
    restore()
    assert (tmp/'index.html').read_bytes()==page
    edited=original+b'<!-- fixture: this file was edited by the player -->'
    (tmp/'index.html').write_bytes(edited)
    renderer=tmp/'Nordschleife/Karussell/game/assets/engine.js'
    renderer.write_bytes(b'// local renderer fixture')
    restore(code=1)
    assert (tmp/'index.html').read_bytes()==edited and renderer.read_bytes()==b'// local renderer fixture'
    return dict(offlineBase='byte-identical release in one temporary raw part',verified=count,previousReleaseUpgraded=True,localEditsPreserved=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        report=exercise(Path(folder))
    (GAME/'checks/restore.json').write_text(json.dumps(report,indent=2)+'\n')
