"""Cross-check each original island against the assembly and export manifests."""
from parts import ROOT,source,file
from collections import defaultdict,Counter
from hashlib import sha256
from pathlib import Path
import csv,json,numpy as np
from PIL import Image

def digest(path):return sha256(path.read_bytes()).hexdigest()
checks=ROOT/'checks'
by_id=defaultdict(list)
for k,i,s,n,chapter,name,owner,mat in json.loads((checks/'components.json').read_text()):
    by_id[k,i].append((s,n,chapter,name,owner,mat))
stat={}
for line in (ROOT/'work/islands').read_text().splitlines():
    a,n,*bounds=line.split()
    stat[tuple(map(int,a.split('.')))]=(int(n),list(map(int,bounds)))
assert len(stat)==989 and set(by_id)<=set(stat)
geo=json.loads((checks/'geometry.json').read_text());kept=Counter()
inputs=[];meta={}
for k,(mi,t,a) in enumerate(source.primitives()):
    m=source.j['materials'][mi]
    def refs(obj):
        for name,value in obj.items():
            if isinstance(value,dict):
                if name.endswith('Texture'):
                    yield [name,value.get('texCoord',0),value.get('scale',1),value.get('extensions',{}).get('KHR_texture_transform')]
                yield from refs(value)
    refs=list(refs(m))
    assert all(transform is None and (uv==0 or (k==18 and uv==1 and scale==0 and where=='normalTexture')) for where,uv,scale,transform in refs)
    meta[k]=m['name']
    inputs.append(dict(mesh=k,material=m['name'],attributes=list(a.keys()),uv_access=refs,components=sum(1 for kk,i in stat if kk==k),source=len(t)))
white=Image.open(ROOT/'textures/sf25_carbon1_white_24.png').convert('RGB')
assert max(e for _,e in white.getextrema())<=45
with (checks/'islands.csv').open('w',newline='') as f:
    csvout=csv.writer(f)
    csvout.writerow(['mesh.island','material','input_faces','kept_faces','removed_faces','xmin_mm','ymin_mm','zmin_mm','xmax_mm','ymax_mm','zmax_mm','action','attachment_and_face_count'])
    for (k,i),(n,bounds) in sorted(stat.items()):
        rows=by_id[k,i]
        used=sum(cnt for s,cnt,sec,*_ in rows if sec!='Rebuilt')
        assert 0<=used<=n
        details=[f'{name} / {parent} ({cnt})' for s,cnt,sec,name,parent,m in rows]
        accounted=sum(row[1] for row in rows);missing=n-accounted
        corner=('F' if bounds[2]<0 else 'R')+('L' if bounds[0]<0 else 'R')
        if missing:
            assert k in (3,4,5,6,9,10,11)
            if k in (9,10,11):title='Telemetry / LCD'
            elif k==3:title='Rebuilt carbon disc / Spin'+corner
            else:
                part={4:'Sidewall',5:'Barrel, lock or spindle',6:'Tread and shoulder'}[k]
                title='Rebuilt '+part+' / Carrier'+corner
            details.append(f'{title} ({missing})')
        action='replaced' if not used else 'partial' if n>used else 'retained'
        if k==5 and used:action+=' • wheel fit'
        if k==0 and i in [93,94,95,96]:action+=' • inner seal clearance'
        if k==20 and i in [0,6]:assert all(v[4]=='Rack' for v in rows)
        kept[k]+=used
        csvout.writerow([f'{k:02d}.{i:03d}',meta[k],n,used,n-used,*bounds,action,' | '.join(details)])
for m in inputs:
    k=m['mesh'];m['retained']=kept[k]
    assert kept[k]==geo['results'].get(str(k),{}).get('kept',0)
assert sum(kept.values())==geo['retained']
assert sum(r[0] for r in stat.values())==geo['source_faces']
survey=json.loads((checks/'survey.json').read_text())
proof=dict(original=digest(file),high_resolution_source='ed671317baa51cc334573d466779c10be8fc0cd9a20521944ac68daec17131d4',
  original_to_cache="(-x, -z, -y), Y up, -Z forward. The exported car stays in this coordinate frame.",
  hull_translation_m=survey['hull_translation'],wheelbase_m=survey['wheelbase'],islands=len(stat),meshes=inputs,
  uv_access_key=['usage','TEXCOORD','scale','transform'],source24=dict(name=meta[24],sRGB_8bit_min_max=white.getextrema(),
  check='Dark carbon weave. The name includes white but none of the pixels is white. White lettering and paint use separate layers.'),
  source20=['20.000 and 20.006 follow Rack','Remaining numbers follow Chassis'],
  textures={f.name:digest(f) for f in sorted((ROOT/'textures').glob('*.png'))})
if (ROOT/'work/full.glb').exists():assert digest(ROOT/'work/full.glb')==proof['high_resolution_source']
(checks/'inputs.json').write_text(json.dumps(proof,indent=2))
print('Source audit',len(inputs),'meshes',len(stat),'components',sum(kept.values()),'retained faces')
