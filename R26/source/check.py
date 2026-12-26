"""Blender 5.2 load test. Run in a factory-startup background process."""
from pathlib import Path
import bpy,sys,os,math,struct,json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parents[1]
for name in ('R26','R26-27'):
    bpy.ops.wm.open_mainfile(filepath=str(root/(name+'.blend')),load_ui=False,use_scripts=False)
    scene=bpy.context.scene;objects=scene.objects
    fileimages=[i for i in bpy.data.images if i.source=='FILE']
    missing=[i.name for i in fileimages if not i.packed_file]
    assert not missing,missing
    assert all(i.size[0]>0 and i.size[1]>0 for i in fileimages)
    rig=objects['R26'];assert 'CC BY' in rig['Creator']
    car=[o for o in objects if o.type=='MESH' and o.parent]
    assert not any(o.hide_render or o.hide_get() for o in car)
    def measure(meshes):
        corners=[o.matrix_world@V(c) for o in meshes for c in o.bound_box]
        return [tuple(round(fun(axis),6) for axis in zip(*corners)) for fun in (min,max)]
    lo,hi=measure(car)
    print(name,'Bounds',lo,hi)
    print('Dimensions',[(a-b) for a,b in zip(hi,lo)])
    assert abs(lo[2])<.002
    for suf in ('FL','FR','RL','RR'):
        spin=objects['Spin'+suf]
        children=spin.children
        assert len(children)>40
        tire=[o for o in children if 'tread' in o.name]
        print(suf,'tyre',measure(tire),'center',tuple(round(c,4) for c in spin.matrix_world.translation))
        assert abs(measure(tire)[0][2])<.001
    bpy.context.view_layer.update()
    for setting in [(14.,49.,1.,0.,.45),(-16.,-15.,.5,.5,0.),(0.,0.,0.,1.,1.)]:
        for prop,value in zip(['Steer','Roll','Aero','Rain','Display'],setting):rig[prop]=value
        rig.update_tag();bpy.context.view_layer.update()
        drivers=[d for o in list(objects)+[m.node_tree for m in bpy.data.materials if m.node_tree] if o.animation_data for d in o.animation_data.drivers]
        assert all(d.driver.is_valid for d in drivers)
        assert len(drivers)==12,len(drivers)
        for wheel in ('FL','FR','RL','RR'):
            assert abs(objects['Spin'+wheel].rotation_euler.x+math.radians(setting[1]))<1.e-5
        assert abs(objects['Steering'].rotation_euler.y-setting[0]*.182387)<1.e-5
        for wing in ('Front flap L','Front flap R','Rear flap'):
            assert len(objects[wing].children)>0
            assert objects[wing].rotation_euler.x>setting[2]*.065-1.e-5
        for mat,key,power in [('Lamp',3,3.8),('LCD',4,1.465)]:
            val=next(n for n in bpy.data.materials[mat].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
            assert abs(val.default_value-setting[key]*power)<1e-5
    print(name,'Verified',len(drivers),'drivers',len(car),'meshes',len(fileimages),'packed images')
    cameras=[o for o in objects if o.type=='CAMERA']
    print('Cameras:',len(cameras))
    for c in cameras:
        if c.name not in ['Premiere','Apex','Stage','Right','Profile','Berlin','Plan','Face','Rear','Front','Tail','Chase','High','Perspective']:continue
        scene.render.resolution_x=1600;scene.render.resolution_y=round(1600/c['Aspect ratio'])
        # Evaluate projected silhouette with all vertices, not loose object bounds.
        import numpy as np
        mtx=c.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1600,y=scene.render.resolution_y)@c.matrix_world.inverted()
        points=[]
        for o in car:
            vec=np.empty(len(o.data.vertices)*3,dtype='f');o.data.vertices.foreach_get('co',vec)
            pm=np.array(mtx@o.matrix_world)
            q=vec.reshape(-1,3)@pm[:,:3].T+pm[:,3]
            points.append(q[:,:2]/q[:,3:4])
        uv=np.vstack(points)*.5+.5
        assert uv.min()>=0 and uv.max()<=1,(c.name,uv.min(0),uv.max(0))
        print('  frame',c.name,uv.min(0).round(3),uv.max(0).round(3))
    with open(root/(name+'.glb'),'rb') as glb:
        sig,ver,size,n,t=struct.unpack('<4sIIII',glb.read(20));doc=json.loads(glb.read(n))
        assert sig==b'glTF' and size==glb.seek(0,2)
        assert not any('uri' in i for i in doc['images']+doc['buffers'])
        assert len(doc['meshes'])==len(car)
        assert len(doc['images'])>24
        assert 'R26' in [t['name'] for t in doc['nodes']]
        print('GLB',name,sum(doc['accessors'][p['indices']]['count']//3 for mesh in doc['meshes'] for p in mesh['primitives']),'triangles')
print('R26 checks passed')
