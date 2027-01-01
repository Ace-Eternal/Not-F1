# 2026-12-26 Codex，核对转向盘面板的实际材质和车轮的接地高度。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from road import *
for n in args():
    b.ops.wm.read_factory_settings(use_empty=True)
    rig=asset(n)
    for key in ['FR','RR','FL','RL']:
        ob=rig[key]
        m=ob.matrix_basis
        a=[(m@v.co).z for v in ob.data.vertices]
        print(n,key,tuple(round(j,4) for j in ob.location),round(float(ob['radius']),4),min(a),max(a),flush=True)
    if n=='W11':
        rack=rig['Rack']
        for i,mat in enumerate(rack.data.materials):
            if mat and any(k in mat.name.lower() for k in ['led','lcd','dash','display','rev','digi','readout','screen']):
                inds=set(l.vertex_index for p in rack.data.polygons if p.material_index==i for l in (rack.data.loops[j] for j in p.loop_indices))
                if not inds:continue
                v=np.array([rack.data.vertices[j].co[:] for j in inds])
                print(i,mat.name,len(inds),v.min(axis=0).round(5),v.max(axis=0).round(5),[k.type for k in mat.node_tree.nodes],flush=True)
        print([m.name for m in rack.data.materials if m])
