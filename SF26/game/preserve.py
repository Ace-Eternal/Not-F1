"""Before/after hashes for the original owners of the car assets."""
import json,sys,hashlib
from pathlib import Path
base=Path(__file__).resolve().parents[1];top=base.parent
def hashfile(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
proof=base/'work/preserved-inputs.json'
if '--record' in sys.argv:
    paths=[]
    for f in ['Garage/models','Garage/data','Garage/previews','Play']:
        paths.extend(p for p in (top/f).glob('*') if p.is_file() and not p.name.startswith(('.','SF26')) and p.name not in ['sf26-44.jpg','ferrari_sf26_44.js'])
    for f in ['RB22','RB20','R26','MP421','W11','X01']:
        paths.extend(p for p in (top/f).glob('*') if p.suffix in ('.glb','.blend','.html'))
    data={str(p.relative_to(top)):hashfile(p) for p in sorted(paths)}
    assert data['Garage/models/ferrari_sf26.glb']=='1e748c772c6d87b7f46f3af0c89577310e9a62fe87d90f758151723e50e054b3'
    assert 'Garage/data/ferrari_sf26.js' in data
    proof.write_text(json.dumps(data,indent=1))
    print('Input fingerprints',len(data));sys.exit()
data=json.loads(proof.read_text())
diff=[k for k,v in data.items() if not (top/k).exists() or hashfile(top/k)!=v]
out=dict(files=data,changed=diff)
(base/'checks/preserved.json').write_text(json.dumps(out,indent=1))
print('Checked',len(data),'pre-existing assets. Changed since staging:',diff)
assert not diff
