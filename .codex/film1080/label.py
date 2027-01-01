# Codex 2026-12-26，检查头盔贴图采样、活动 UV 和绑定。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cine import *
b.ops.wm.open_mainfile(filepath=str(library("MP421")),load_ui=False,use_scripts=False)
s=b.context.scene
for ob in [s.objects['Visor band'],vehicle('MP421')['Helmet']]:
    print('OBJ',ob.name,[(x.name,x.active_render,x.active) for x in ob.data.uv_layers])
    for m in ob.data.materials:
        if not 'Markings' in m.name:continue
        print('material',m.name)
        for nd in m.node_tree.nodes:
            if nd.type in ['TEX_IMAGE','BSDF_PRINCIPLED']:
                print('node',nd.type,[(i.name,i.links[0].from_node.name) for i in nd.inputs if i.is_linked])
            if nd.type=='TEX_IMAGE':
                im=nd.image
                print(im.name,im.packed_file is not None,tuple(im.size),im.filepath)
                if im.name.startswith('Markings.'):
                    import numpy as np
                    buf=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(buf)
                    f=buf.reshape(im.size[1],im.size[0],4)
                    j=list(ob.data.materials).index(m)
                    uv=np.array([tuple(ob.data.uv_layers[0].data[l].uv) for pol in ob.data.polygons if pol.material_index==j for l in pol.loop_indices])
                    x,y=(uv.min(0)*im.size).astype(int);a,c=(uv.max(0)*im.size).astype(int)
                    print(x,y,a,c,f[y:c,x:a,0].min(),f[y:c,x:a,0].max(),f[y:c,x:a,0].mean())

