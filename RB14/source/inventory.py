"""Hash the local RB14 release, separately from unrelated remote release manifests."""
import hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
top=root.parent
output=root/'SHA256SUMS'
def included(p):
 path=p.relative_to(top)
 return not (set(path.parts)&{'.venv','node_modules','__pycache__','work','reference','study','.git'} or any(x.startswith('.') for x in path.parts) or p.suffix in ['.log','.tmp','.pyc','.blend1'] or p==output or not p.is_file())
paths=set(p for p in root.rglob('*') if included(p))
for pat in ['Play/RB14*.html','Play/RB14.zip','Play/Vale-Dourado-Hall.zip','index.html','Garage/data/rb14*.js','Garage/previews/rb14*.jpg','Garage/index.html','Garage/CREDITS.md','Garage/source/cars.js','Hall/plates/rb14*.webp','Hall/assets/rb14*','Hall/index.html','Hall/Vale-Dourado.blend','Hall/assets/room.js','Hall/gallery.js','Hall/Originals/rb14*.png','Hall/credits.html']:
 paths.update(top.glob(pat))
for cam in ['Hall','Balcony','Arrival','East','West']:
 for folder,ext in [('Originals','png'),('plates','webp')]:
    paths.add(top/'Hall'/folder/(cam+'.'+ext))
lines=[]
for p in sorted(paths):
 with p.open('rb') as f:d=hashlib.file_digest(f,'sha256').hexdigest()
 lines.append(d+'  '+p.relative_to(top).as_posix())
output.write_text('\n'.join(lines)+'\n')
print('Recorded',len(paths),'files',sum(p.stat().st_size for p in paths))
