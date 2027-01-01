"""Codex 2026-12-26 · 灰模检查，绝不保存含 GEN22 的工程。"""
import bpy, numpy as np,os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
s.cycles.samples=4
s.render.resolution_x=900
s.render.resolution_y=506
s.render.resolution_percentage=100
car=bpy.data.objects['AMR26']
m=bpy.data.materials.new('Only for occlusion test')
m.use_nodes=True
bs=m.node_tree.nodes.get('Principled BSDF')
bs.inputs[0].default_value=(.135,.156,.164,1)
bs.inputs['Roughness'].default_value=.74
def render(name,cam):
    s.camera=bpy.data.objects[cam]
    s.render.filepath=str(root/'checks'/('fit-'+name+'.png'))
    bpy.ops.render.render(write_still=True)
def coverage():
    # 测量 LCD 平面与眼位之间的车手遮挡率。
    dg=bpy.context.evaluated_depsgraph_get()
    lcd=bpy.data.objects['LCD_14']
    points=[lcd.matrix_world@v.co for v in lcd.data.vertices]
    eye=bpy.data.objects['Eye'].location
    hit={}
    for p in points:
        d=p-eye
        start=eye+d.normalized()*.012
        found,pt,n,k,o,M=s.ray_cast(dg,start,d.normalized(),distance=d.length-.0126)
        owner=o.name if found else 'clear'
        hit[owner]=hit.get(owner,0)+1
    return hit
render('empty','Eye')
for idx,deg in [(None,0.),(0,17.),(3,-17.)]:
    car['Steer']=deg
    car.update_tag()
    objects=[]
    for part in ['driver','helmet']:
        d=np.load(root/'work'/(part+str(idx)+'.npz'))
        mesh=bpy.data.meshes.new(part)
        mesh.from_pydata(d['v'].tolist(),[],d['t'].tolist())
        mesh.update()
        mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
        mesh.materials.append(m)
        o=bpy.data.objects.new(part,mesh)
        s.collection.objects.link(o)
        objects.append(o)
    bpy.context.view_layer.update()
    if idx is None:
        render('helmet','Cockpit')
        print('With helmet',coverage(),flush=True)
    objects[1].hide_render=True
    objects[1].hide_set(True)
    bpy.context.view_layer.update()
    print('Hands',deg,coverage(),flush=True)
    render(str(int(deg)),'Eye')
    for o in objects:bpy.data.objects.remove(o,do_unlink=True)
