"""Preserve the existing, edited gallery cars even when author GLBs are absent."""
import bpy as b,sys
from pathlib import Path
from mathutils import Matrix
h=Path(__file__).resolve().parents[2]/'Hall'
sys.path.insert(0,str(h/'src'))
from setup import *
for c in cars:
    k=c['key']
    if k in ('rb14','rb14d'):continue
    col=b.data.collections.get('CAR · '+k)
    if not col:raise KeyError(k)
    obj=next(o for o in col.objects if not o.parent)
    obj.matrix_world=(Matrix.Translation(centre(c))@Matrix.Rotation(radians(c['turn']-c['angle']),4,'Z')).inverted()@obj.matrix_world
    b.context.view_layer.update()
    b.data.libraries.write(str(work/(k+'.blend')),{col},compress=True)
    print('retained',k,flush=True)
