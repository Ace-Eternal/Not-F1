"""Install RB14 selection in the existing U-key practice sector.

Create and verify a private build of the user's current sector. Publish only
the catalog, tyre footprint and resulting runtime if no input changed.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from install import ROOT, digest, stamp

TRACK = Path('Nordschleife/Karussell')
SUB = TRACK/'game'
PREVIEW=ROOT/'RB14/work/game/karussell'


def adapt(source):
    def insert(name,old,new):
        path=source/name
        body=path.read_text()
        if body.count(new)==1:
            return
        if body.count(old)!=1:
            raise ValueError(f'Practice code changed at {name} {old}')
        path.write_text(body.replace(old,new))
    insert('loader.js'," ['w17','Mercedes'", """ ['rb14','Red Bull','RB14 · 33','2018'],['rb14d','Red Bull','RB14 Disruptobull · 3','2018'],
 ['w17','Mercedes'""")
    insert('loader.js'," if(model==='rb22')redBull={data:{arms:krRuntime.rbArms}};", """ if(rb14Key(model))await prepareRB14(model);
 if(rb14Key(model)||model==='rb22')redBull={data:{arms:krRuntime.rbArms}};""")
    insert('physics.py','const widths=w17?', 'const widths=rb14?[chassis.frontTrack*.5,chassis.rearTrack*.5]:w17?')
    insert('physics.py','const centreOffset=w14?', 'const centreOffset=rb14?chassis.centreOffset:w14?')


def prepare(root,target):
    source=root/SUB/'source'
    destination=target/SUB/'source'
    target.mkdir(parents=True,exist_ok=True)
    shutil.copytree(source,destination,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    adapt(destination)
    for relative in ('index.html','Garage/data','Circuit/source',TRACK/'source',TRACK/'index.html'):
        p=target/relative
        p.parent.mkdir(parents=True,exist_ok=True)
        if p.is_symlink():
            p.unlink()
        p.symlink_to(root/relative,target_is_directory=(root/relative).is_dir())
    assets=target/SUB/'assets'
    assets.mkdir(exist_ok=True)
    for f in (root/SUB/'assets').glob('*.js'):
        if f.name=='race.js':
            continue
        q=assets/f.name
        if q.is_symlink():q.unlink()
        q.symlink_to(f)
    (target/SUB/'checks').mkdir(exist_ok=True)
    (target/'Play').mkdir(exist_ok=True)
    for extra in ([],['--check']):
        subprocess.run([sys.executable,destination/'build.py',*extra],check=True)
    for name in ('Karussell.html','Karussell-Photo.html'):
        if digest(target/'Play'/name)!=digest(root/'Play'/name):
            raise RuntimeError(f'Unrelated practice launcher changed: {name}. No replacement made.')
    print('Practice sector preview',target/'Play/Karussell.html')


def main(root,publish):
    if publish and root!=ROOT:
        raise ValueError('Only the project root can receive the verified practice build.')
    if not (root/SUB/'source/build.py').exists():
        raise FileNotFoundError(root/SUB/'source/build.py')
    products=[SUB/'source/loader.js',SUB/'source/physics.py',SUB/'assets/race.js',SUB/'checks/playable.sha256']
    sources=[root/'index.html',root/TRACK/'index.html',root/TRACK/'source/daylight.py']
    for folder in [SUB/'source',SUB/'assets',Path('Circuit/source')]:
        sources.extend(p for p in (root/folder).iterdir() if p.is_file())
    baseline={p:stamp(p) for p in sources+[root/path for path in products]}
    target=PREVIEW
    prepare(root,target)
    if not publish:return
    if any(stamp(p)!=t for p,t in baseline.items()):
        raise RuntimeError('Concurrent changes to the circuit. No replacement made.')
    # A manually edited generated bundle also deserves protection when the
    # launcher or a newer track build is active in another session.
    manifest=dict(row.split('  ',1)[::-1] for row in (root/products[-1]).read_text().splitlines())
    if manifest.get(products[-2].as_posix())!=digest(root/products[-2]):
        raise RuntimeError('Existing course bundle has local unrecorded edits.')
    for path in products:
        p=root/path
        if p.read_bytes()!=(target/path).read_bytes():
            with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
                f.write((target/path).read_bytes())
            tmp=Path(f.name)
            try:
                if stamp(p)!=baseline[p]:raise RuntimeError(f'Concurrent edit to {p}')
                tmp.chmod(p.stat().st_mode&0o777)
                tmp.replace(p)
            finally:tmp.unlink(missing_ok=True)
    subprocess.run([sys.executable,root/SUB/'source/build.py','--check'],check=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--publish',action='store_true')
    a=p.parse_args()
    main(a.root.resolve(),a.publish)
