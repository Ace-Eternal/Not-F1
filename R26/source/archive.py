"""Package authored and licensed files only. Verify all payload digests."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
from hashlib import sha256
root=Path(__file__).resolve().parents[1]
def digest(p):
    with open(p,'rb') as src:
        h=sha256()
        for b in iter(lambda:src.read(2**20),b''):h.update(b)
        return h.hexdigest()
entries=[root/f for f in ('README.md','Showroom.html','compare.html','R26.blend','R26.glb','R26-27.blend','R26-27.glb')]
for key in ('source','textures','previews','checks'):
    for p in sorted((root/key).rglob('*')):
        if p.is_file() and not {'node_modules','__pycache__','.DS_Store'}.intersection(p.parts) and not p.name.startswith('.'):
            entries.append(p)
manifest={p.relative_to(root).as_posix():digest(p) for p in entries}
(root/'SHA256SUMS').write_text(''.join(f'{value}  {name}\n' for name,value in manifest.items()))
entries.append(root/'SHA256SUMS')
out=root/'Audi-R26-Studio.zip'
with ZipFile(out,'w',allowZip64=True) as z:
    for p in entries:
        z.write(p,'R26/'+p.relative_to(root).as_posix(),compress_type=ZIP_STORED if p.suffix in ('.blend','.png') else ZIP_DEFLATED,compresslevel=2)
with ZipFile(out) as z:
    assert len(z.namelist())==len(entries)
    for k,h in manifest.items():
        assert sha256(z.read('R26/'+k)).hexdigest()==h,k
print('Archive verified:',len(entries),'files',out.stat().st_size,'bytes')
