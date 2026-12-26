"""Offline package containing the game, editable model and inspection gallery."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from hashlib import sha256
import json
base=Path(__file__).resolve().parents[1]
top=base.parent
archive=top/'Play/RB22.zip'
files=['index.html','Play/RB22.html','Play/Race.html','Garage/index.html','Garage/THREE-LICENSE.txt','Garage/CREDITS.md','R26/source/assets/CREDITS.md','Garage/models/rb22_2026.glb','RB22/RB22.blend','RB22/RB22.glb','RB22/index.html','RB22/README.md','RB22/CREDITS.md']
for folder in ['Garage/data','Garage/previews','RB22/previews','RB22/checks','RB22/source','RB22/game','RB22/textures']:
    files.extend(str(p.relative_to(top)) for p in sorted((top/folder).iterdir()) if p.is_file() and not p.name.startswith('.') and p.name!='rb22_2026.js')
def digest(f):
    h=sha256()
    with f.open('rb') as stream:
        while data:=stream.read(2**20):h.update(data)
    return h.hexdigest()
manifest=''.join(digest(top/f)+'  '+f+'\n' for f in files)
(base/'SHA256SUMS').write_text(manifest)
with ZipFile(archive.with_suffix('.part'),'w',ZIP_DEFLATED,compresslevel=1) as z:
    for f in files:
        z.write(top/f,f,compress_type=ZIP_STORED if f.endswith(('.blend','.png','.jpg')) else ZIP_DEFLATED)
    z.writestr('SHA256SUMS',manifest)
    z.writestr('打开说明.txt','先完整解压。打开 Play/RB22.html 查看 3 号车，按 P 退出查看，W 加速。打开 RB22/index.html 查看对比图。原生工程在 RB22/RB22.blend。车库中另有非商业授权的模型，参见 Garage/CREDITS.md 和 RB22/CREDITS.md。\n')
with ZipFile(archive.with_suffix('.part')) as z:
    assert z.testzip() is None
    assert all(a in z.namelist() for a in files)
    assert z.read('index.html').count(b'function makeRB22(remote=false)')==1
archive.with_suffix('.part').replace(archive)
print('ZIP OK',len(files)+2,archive.stat().st_size,digest(archive))
