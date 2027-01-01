"""2026-12-26 · Codex。核对 glTF 连杆的 −Z 轴、臂的中立位置、端点和四胎接地。"""
from pathlib import Path
from math import atan, tan, radians
import json
import struct
import sys

import numpy as np
from scipy.spatial.transform import Rotation

base=Path(__file__).resolve().parents[1]
src=base/(sys.argv[1] if len(sys.argv)>1 else 'MCL40.glb')
model=json.loads((base/'checks/axes.json').read_text(encoding='utf8'))
buf=src.read_bytes()
size,=struct.unpack_from('<I',buf,12)
doc=json.loads(buf[20:20+size])
nodes=doc['nodes']
by_name={n['name']:i for i,n in enumerate(nodes)}
parents={c:i for i,n in enumerate(nodes) for c in n.get('children',())}
eye=np.eye(4)


def local(i):
    n=nodes[i]
    if 'matrix' in n:
        return np.asarray(n['matrix']).reshape(4,4).T
    out=eye.copy()
    out[:3,:3]=Rotation.from_quat(n.get('rotation',[0,0,0,1])).as_matrix() * n.get('scale',[1,1,1])
    out[:3,3]=n.get('translation',[0,0,0])
    return out


def world(i):
    return world(parents[i])@local(i) if i in parents else local(i)


def positions(idx):
    primitive=doc['meshes'][nodes[idx]['mesh']]['primitives'][0]
    acc=doc['accessors'][primitive['attributes']['POSITION']]
    view=doc['bufferViews'][acc['bufferView']]
    return np.ndarray((acc['count'],3),dtype='<f4',buffer=buf,
        offset=28+size+view.get('byteOffset',0)+acc.get('byteOffset',0),strides=(view.get('byteStride',12),4))


def verify_link(i):
    item=nodes[i]
    attrs=item['extras']
    j=by_name[attrs['suspension_target']]
    sign=-1 if item['name'][-1]=='L' else 1
    assert 'mesh' not in item and 'mesh' not in nodes[j]
    assert nodes[parents[i]]['name']=='Chassis' and nodes[parents[j]]['name']=='King'+item['name'][-2:]
    m=world(i)
    arm=next(k for k in item['children'] if nodes[k].get('extras',{}).get('source_index')==3)
    neutral_error=float(abs(world(arm)-eye).max())
    length=attrs['suspension_length']
    p=m[:3,3]
    u=-m[:3,2]
    q=world(j)[:3,3]
    error=float(np.linalg.norm(p+u*length-q))
    assert error<1.e-6 and neutral_error<1.e-6,(item['name'],error,neutral_error)
    axle=model['front']
    pivot=np.array([sign*(axle['x']-model['kingpin_inset']),axle['y'],axle['z']+model['kingpin_trail']])
    lengths=[]
    for deg in range(-18,19):
        t=tan(radians(deg))
        yaw=atan(t/(1-sign*axle['x']*t/model['wheelbase']))
        turn=Rotation.from_rotvec([0,-yaw,0])
        target=turn.apply(q-pivot)+pivot
        lengths.append(float(np.linalg.norm(target-p)/length))
    return dict(rest_m=length,endpoint_error_m=error,neutral_matrix_error=neutral_error,
                modelled_scale=[min(lengths),max(lengths)])


links={n['name']:verify_link(i) for i,n in enumerate(nodes) if 'suspension_target' in n.get('extras',{})}
assert set(links)=={'TieFL','TieFR','LowerFL','LowerFR'}
tyres={}
for tag in ('FL','FR','RL','RR'):
    if 'Carrier'+tag not in by_name:
        continue
    carrier=by_name['Carrier'+tag]
    chain=[nodes[i]['name'] for i in [carrier,parents[carrier],parents[parents[carrier]],parents[parents[parents[carrier]]]]]
    assert chain==[name+tag for name in ('Carrier','Spin','Camber','King')]
    subjects=[c for c in nodes[carrier]['children'] if nodes[c]['name'].startswith(('Tyre','P Zero'))]
    point_sets=[]
    for k in subjects:
        matrix=world(k)
        point_sets.append(positions(k)@matrix[:3,:3].T+matrix[:3,3])
    tyre=np.concatenate(point_sets)
    contact=float(tyre[:,1].min())
    assert abs(contact)<1.e-6,(tag,contact)
    tyres[tag]=dict(ground_m=contact,vertices=len(tyre),axis=world(carrier)[:3,0].tolist())
if src.name=='MCL40.glb':
    assert len(tyres)==4
brakes={}
for tag in tyres:
    galleries=by_name['Rotor • open galleries '+tag]
    assert nodes[parents[galleries]]['name']=='Spin'+tag
    parts=[nodes[i] for i in nodes[by_name['Camber'+tag]]['children']
           if nodes[i]['name'].startswith('Shroud • disc ')]
    assert bool(parts)==tag.startswith('F')
    meta=nodes[galleries]['extras']
    assert meta['bore_min_mm']>=2.5 and meta['cooling_cells']>0
    brakes[tag]=dict(shield_nodes=len(parts),cells=meta['cooling_cells'])
    if tag.startswith('F'):
        cover,=[o for o in parts if o['name']=='Shroud • disc caliper duct '+tag]
        assert cover['extras']['vent_mouths']==2
        brakes[tag].update(mouths=cover['extras']['vent_mouths'])
    if tag.startswith('R'):
        rear=[nodes[i] for i in nodes[by_name['Camber'+tag]]['children']]
        frame,=[o for o in rear if o['name']=='Shroud • rear window frame '+tag]
        bank,=[o for o in rear if o['name']=='Caliper • pin bank '+tag]
        lining,=[o for o in rear if o['name']=='Shroud • rear porous lining '+tag]
        assert frame['extras']['windows']==8 and bank['extras']['pins']==97
        brakes[tag].update(windows=frame['extras']['windows'],pins=bank['extras']['pins'],
                           shield_nodes=sum(o['name'].startswith('Shroud • rear ') for o in rear))
report=dict(date='2026-12-27',author='Codex',file=src.name,links=links,tyres=tyres,brakes=brakes)
(base/f'checks/wheels-glb-{src.stem}.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(src.name,'4 links; endpoint errors',max(r['endpoint_error_m'] for r in links.values()),
      'neutral',max(r['neutral_matrix_error'] for r in links.values()),
      'tyres',[r['ground_m'] for r in tyres.values()])
