"""2026-12-26 Codex。单独在本地复测方向盘。"""
import bpy,sys,os,shutil,time,math,runpy
from pathlib import Path
from mathutils import Vector,Matrix

start=time.monotonic()
folder=Path(__file__).resolve().parent
os.chdir(folder)
if "base" not in sys.argv:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source=next(folder.parent.glob("original/*/source/*.glb"))
    tmp=folder/"probe-copy.glb"
    if not tmp.exists():
        shutil.copyfile(source,tmp)
    bpy.ops.import_scene.gltf(filepath=str(tmp),merge_vertices=False)
    src=next(ob for ob in bpy.context.scene.objects if ob.type=="MESH")
    bpy.context.view_layer.objects.active=src
    src.select_set(True)
    src.matrix_world=Matrix.Translation((0,0,.046))@Matrix.Rotation(math.pi/2,4,"X")
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    mats=list(src.data.materials)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    sc=bpy.context.scene
    def empty(n,loc):
        ob=bpy.data.objects.new(n,None)
        sc.collection.objects.link(ob)
        ob.location=loc
        return ob
    sw=empty("steering_wheel",(0,-.45,.62496))
    body=empty("body",(0,0,0))
    for ob in list(sc.objects):
        if ob.type!="MESH":continue
        m=ob.data.materials[ob.data.polygons[0].material_index];i=mats.index(m)
        ob.name='src_'+str(i)
        ob.data.materials.clear()
        ob.data.materials.append(m)
        ob.parent=sw if i>=18 else body
        ob.data.transform(Matrix.Translation(-ob.parent.location))
        print(i,ob.name,m.name,ob.data.vertices[0].co,flush=True)
        nt=m.node_tree
        if i==23:
            bs=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
            tx=bs.inputs["Base Color"].links[0].from_node
            nt.links.new(tx.outputs["Alpha"],bs.inputs["Alpha"])
        if i==18:
            bs=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
            for l in list(bs.inputs["Base Color"].links):nt.links.remove(l)
            bs.inputs["Base Color"].default_value=(.02,.02,.024,1)
    bpy.context.view_layer.update()
if "base" in sys.argv:
    bpy.ops.wm.open_mainfile(filepath=str(folder.parent/"work"/"base.blend"))
    sc=bpy.context.scene
    sw=bpy.data.objects["steering_wheel"]
    body=bpy.data.objects["body"]
    for ob in sc.objects:
        if ob.type in ("CAMERA","LIGHT"):ob.hide_render=True
        if ob.type=="MESH" and "cab" not in sys.argv:ob.hide_render=ob not in sw.children_recursive
if 'source' not in sys.argv:
    lib=runpy.run_path(str(folder/"build.py"))
    if not bpy.data.objects.get("LCD_14"):
        lib["enhance"]()
    elif not any(ob.name.startswith("Cockpit • SW") for ob in sc.objects):
        lib["_inner_trim"](body,*[bpy.data.materials[k] for k in ("SW • microfibre","Seals • EPDM","Hardware • Ti","Hard anodized • graphite")])
    bpy.context.view_layer.update()
sc.render.engine="CYCLES"
sc.cycles.device='CPU'
sc.cycles.samples=3 if "test" in sys.argv else 6
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.cycles.transparent_max_bounces=8
sc.render.resolution_percentage=100
sc.render.resolution_x=1250
sc.render.resolution_y=770
sc.render.threads_mode='FIXED'
sc.render.threads=3
sc.render.image_settings.file_format='PNG'
if not sc.world:sc.world=bpy.data.worlds.new("World")
sc.world.color=(.18,.21,.25)
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Medium High Contrast"
bpy.ops.object.camera_add()
cam=bpy.context.object;sc.camera=cam
cam.data.lens=26 if "cab" in sys.argv else 58;cam.data.clip_start=.001
for pos,power,size,color in [((.18,-.19,.88),2,.27,(1,.95,.89)), ((-.32,-.30,.85),1.3,.14,(.69,.83,1)), ((-.13,-.67,.87),3,.21,(.87,.95,1)),((.13,-.59,.53),.5,.17,(.79,.86,1))]:
    bpy.ops.object.light_add(type="AREA",location=pos)
    l=bpy.context.object
    l.data.energy=power;l.data.size=size;l.data.color=color
    l.rotation_euler=(Vector((0,-.43,.64))-l.location).to_track_quat("-Z","Y").to_euler()
targets=[("front",(.01,.1,.862),(.0,-.407,.644)),("rear",(-.195,-.945,.76),(.0,-.44,.643))]
if "cab" in sys.argv:targets=[("cab",(0,.09,.845),(0,-.33,.679)),("seat",(.065,-.45,1.25),(0,.004,.44))]
elif "base" not in sys.argv:
    for ob in body.children_recursive:ob.hide_render=True
for name,pos,tgt in targets:
    cam.location=pos;cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat("-Z","Y").to_euler()
    sc.render.filepath=str(folder/(('original_' if 'source' in sys.argv else '')+name+'.png'))
    bpy.ops.render.render(write_still=True)
print("耗时",time.monotonic()-start)

