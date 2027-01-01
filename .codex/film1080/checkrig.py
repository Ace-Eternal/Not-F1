# 2026-12-26 Codex，确认轮子父级、动静几何和隐藏集合。
import sys,bpy as b
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from data import *
from mathutils import Vector as V
f=(D/'rig.txt').open('w',encoding='utf8')
def p(*a):print(*a,file=f,flush=True)
def vv(v):return tuple(round(w,4) for w in v)
for n in ['E20']+[n for n in names if n!='E20']:
    if n=='E20':
        b.ops.wm.read_factory_settings(use_empty=True)
        b.ops.import_scene.gltf(filepath=str(library(n)))
        for o in b.context.scene.objects:
            if o.type=='MESH':
                ps=list(zip(*[o.matrix_world@V(pt) for pt in o.bound_box]))
                p(o.name,len(o.data.polygons),vv(map(min,ps)),vv(map(max,ps)),[m.name for m in o.data.materials])
        continue
    b.ops.wm.open_mainfile(filepath=str(library(n)),use_scripts=False,load_ui=False)
    s=b.context.scene;rt=s.objects[rootname(n)]
    p('\n',n,'root',vv(rt.location),'隐藏集合',[a.name for a in b.data.collections if a.hide_render])
    p('直接子级',[(o.name, o.type,len(o.data.polygons) if o.type=='MESH' else len(o.children_recursive),o.hide_render) for o in list(rt.children)[:13]])
    p('有修改器',list({m.type for o in s.objects for m in o.modifiers}),'多分辨率',[(o.name,[m.levels for m in o.modifiers if m.type=='SUBSURF']) for o in s.objects if o.modifiers][:3])
    for k in ['SpinFL','RotorFL','SpinRL','RotorRL','Helmet','Pilot','Rack','SteerFL','Monocoque']:
        a=s.objects.get(k)
        if a:p(k,a.parent.name if a.parent else '-',len(a.children_recursive),vv(a.matrix_world.translation),vv(a.matrix_world.to_euler()),vv(a.matrix_world.to_scale()),a.hide_render)
    p('隐藏',sum(o.hide_render for o in s.objects), '有动画',sum(o.animation_data is not None for o in s.objects),'图像',sum(max(i.size)>=4096 for i in b.data.images),'坐标依赖',list({k.type for m in b.data.materials if m.node_tree for k in m.node_tree.nodes if k.type in ['TEX_COORD','UVMAP','OBJECT_INFO','ATTRIBUTE']}))

