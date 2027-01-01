# 2026-12-26 Codex，核对抬头标记 UV 以及各组装件的贴图槽。
import sys,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cine import *
for n in ['MP421','W14','SF26','R26','UNO-X01','W11','RB20','RB22','MAC26','W17']:
    b.ops.wm.open_mainfile(filepath=str(library(n)),load_ui=False,use_scripts=False)
    s=b.context.scene
    def info(o):
        print(o.name,[(uv.name,tuple(round(q,5) for q in uv.data[0].uv)) for uv in o.data.uv_layers],[(m.name,[(node.image.name if node.image else '') for node in m.node_tree.nodes if node.type=='TEX_IMAGE']) for m in o.data.materials],flush=True)
    print('UV',n,collections.Counter(tuple(x.name for x in o.data.uv_layers) for o in s.objects if o.type=='MESH'),flush=True)
    if n!='MP421':continue
    for o in s.objects:
        if o.name.startswith('Visor band'):info(o)
    baked=vehicle(n)
    o=baked['Helmet']
    print('helmet',[(m.name,m.node_tree is not None) for m in o.data.materials],flush=True)
    for m in o.data.materials:
        if not m.name.startswith('Markings'):continue
        j=list(o.data.materials).index(m)
        faces=[f for f in o.data.polygons if f.material_index==j]
        print('F',j,len(faces),[(uv.name,tuple(round(q,5) for q in uv.data[faces[-1].loop_start].uv)) for uv in o.data.uv_layers],flush=True)

