"""Codex 2026-12-26 · 从作者原件的副本创建可动、可重建的 AMR26。"""
import bpy,sys,os,json,math
import numpy as np
from mathutils import Matrix,Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def run(path):
    file=root/path
    exec(compile(file.read_text(encoding='utf8'),str(file),'exec'),globals())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.import_scene.gltf(filepath=str(root/'work/base.glb'))
src=bpy.context.object
mats=list(src.data.materials)
assert len(src.data.polygons)==271170 and len(mats)==26
bpy.data.objects.remove(src,do_unlink=True)
run('source/finish.py')
collections={}
def collection(name):
    if name not in collections:
        col=bpy.data.collections.new(name)
        s.collection.children.link(col)
        collections[name]=col
    return collections[name]
def obj(name,data=None,parent=None,loc=(0,0,0),section='00   /   Controls'):
    o=bpy.data.objects.new(name,data)
    collection(section).objects.link(o)
    o.parent=parent
    o.location=loc
    if data is None:o.empty_display_size=.026
    return o
groups={}
def pivot(name,loc=(0,0,0),parent='AMR26'):
    o=obj(name,None,groups.get(parent),loc)
    groups[name]=o
    return o
car=pivot('AMR26')
car.empty_display_size=.28
body=pivot('body')
pivot('suspension')
pivot('front_linkage')
pivot('rear_linkage')
pivot('steering_wheel',(0,-.450,.62496))
pivot('front_flap',(0,-2.189,.227))
pivot('drs_flap',(0,2.521,.966))
for sign,side in [(1,'l'),(-1,'r')]:
    arm=pivot('steer_f'+side,(sign*.602,-1.479064,.348))
    pivot('upright_f'+side,parent=arm.name)
    cam=pivot('camber_f'+side,(sign*.175,0,.00615),arm.name)
    cam.rotation_euler.y=-sign*math.asin(.050588)
    pivot('wheel_f'+side,parent=cam.name)
    for name in ['upright_r','wheel_r']:
        pivot(name+side,(sign*.7367,1.919903,.3542))
bpy.context.view_layer.update()
drs={3:{24,28,30,118,133,137,235,236,237},
     7:{5,6,9,10,12,14,15,16,17,21,23,24,25,26,28,29,30,35,36,37,39,40,41,42,44,49,50,51,53,57,58},
     8:{18,20,29,30,109},10:{14,15,16,17}}
front={2:{28,33},3:{63,116,191},10:{12,58}}
uprights={2:{7,8,10,11,16,17,19,20,21,22,23,30,47,48,49,50,51,52,53,54,55,56,57,58},
          3:{32,231},8:{2,3,4,9,10,11,12,13,14,15,23,24,25,26,100,101,103,104,106,110,111,113,114,116,117,118,119,120}}
links={9,12,13,14,18,24,25,26,27,29,31,34,35,36,37,38,39,40,41,42,43,45}
def identify(i,k,mid):
    x,y,z=mid
    corner=('f' if y<0 else 'r')+('l' if x>0 else 'r')
    if i>=18:return 'steering_wheel'
    if i in (11,12,13,14):return 'wheel_'+corner
    if i==3 and k in (25,71,120,141,146,196,232):return 'front_linkage'
    if i==3 and k in (128,131):return 'rear_linkage'
    if k in uprights.get(i,()):return 'upright_'+corner
    if k in front.get(i,()):return 'front_flap'
    if k in drs.get(i,()):return 'drs_flap'
    if i==2 and k in links:return 'suspension'
    return 'body'
def surface_uv(pos,nor,scale):
    # 以三角形主轴投影到毫米级局部坐标，避免原件退化 UV。
    axis=np.abs(nor.mean(axis=1)).argmax(1)
    u=np.where((axis==0)[:,None],pos[:,:,1],pos[:,:,0])
    v=np.where((axis==2)[:,None],pos[:,:,1],pos[:,:,2])
    return np.stack((u*.866+v*.5,v*.866-u*.5),axis=-1)/scale
def mesh_part(i,group,pts,n,tri,uv,label):
    parent=groups[group]
    inv=np.array(parent.matrix_world.inverted())
    local=pts@inv[:3,:3].T+inv[:3,3]
    normals=n@inv[:3,:3].T
    name=group+' · '+label
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(local.tolist(),[],tri.tolist())
    mesh.update()
    def layer(name,values):
        a=mesh.uv_layers.new(name=name)
        a.data.foreach_set('uv',np.asarray(values,dtype='f').ravel())
    if i in (1,2,8,18):
        layer('Twill',surface_uv(pts[tri],n[tri],.022 if i in (1,18) else .028))
    else:
        layer('UVMap',uv[tri])
    if i==7:layer('Grain',surface_uv(pts[tri],n[tri],.135))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(tri),dtype=bool))
    mesh.normals_split_custom_set_from_vertices(normals.tolist())
    mesh.materials.append(mats[i])
    section=('04   /   Cockpit' if i>=15 or i in (5,9) else
             '03   /   Running gear' if group.startswith(('wheel','upright','suspension')) else
             '02   /   Active aero' if group.endswith(('flap','linkage')) else '01   /   Bodywork')
    o=obj(name,mesh,parent,section=section)
    o['source_index']=i
    return o
for i,mat in enumerate(mats):
    with np.load('work/%02d.npz'%i) as d:
        v,t,uv,n,c=(d[key] for key in ('v','t','uv','n','c'))
    v=v.astype(float)*[1,-1,-1]+[0,0,.046]
    n=n.astype(float)*[1,-1,-1]
    uv[:,1]=1-uv[:,1]
    if i==10 and 'shape' in args:run('source/livery.py')
    if i==12:
        # 轴头与轮辋共用材质，拆卸时留在制动盘上，行驶时和轮毂同转。
        for k,corner in ((2,'fr'),(91,'fl'),(35,'rr'),(73,'rl')):
            ids,faces=np.unique(t[c==k],return_inverse=True)
            pts=v[ids].copy()
            pts[:,2]+={'fl':-.00277,'fr':-.00291,'rr':.00034,'rl':.00034}[corner]
            mesh_part(i,'wheel_'+corner,pts,n[ids],faces.reshape(-1,3),uv[ids],'Spindle_core')
        keep=~np.isin(c,[2,91,35,73])
        t,c=t[keep],c[keep]
    if i==6:
        # 保留原高精度转向柱，把重复低面套管剔除，在快拆插口后收住轴头。
        valid=c!=135
        t,c=t[valid],c[valid]
        ids=np.unique(t[c==132])
        v[ids,1]=np.interp(v[ids,1],[-.752,-.568,-.456],[-.752,-.568,-.511])
    parts={}
    for k in np.unique(c):
        f=t[c==k]
        p=v[f].mean((0,1))
        key=identify(i,k,p)
        parts.setdefault(key,[]).append(f)
    for key,fs in parts.items():
        f=t if len(parts)==1 else np.concatenate(fs)
        if i==15:f=f[2322:4728] if 'occupied' not in args else f[:2598]
        if i==16:f=f[952:12722] if 'occupied' not in args else f[:952]
        index,tri=np.unique(f,return_inverse=True)
        pts=v[index].copy()
        norm=n[index].copy()
        if key=='drs_flap':
            # 外端在开合全程给固定端板留隙。一起移动封边、饰面和铆钉。
            x=pts[:,0]
            pts[:,0]-=np.sign(x)*np.maximum(0,np.abs(x)-.525)*(.006/.047)
        if i==0:
            # 中间原贴图的白色灯珠被独立发光阵列替代。
            ids=index[np.abs(pts[:,0])<.06]
            uv[ids]=(.01,.98)
        if key.startswith('wheel_f'):
            pts[:,2]-=.00277 if key.endswith('l') else .00291
        if key.startswith('wheel_r'):pts[:,2]+=.00034
        if 'shape' in args:
            run('source/shape.py')
        part=mesh_part(i,key,pts,norm,tri.reshape(-1,3),uv[index],mat.name)
        if key in ('front_linkage','rear_linkage','suspension'):
            run('source/linkage.py')
bpy.context.view_layer.update()
print('BASE',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),flush=True)
if 'mechanics' in args:run('source/mechanics.py')
if 'interior' in args:
    env={'__file__':str(root/'interior/build.py'),'__name__':'interior'}
    exec(compile(Path('interior/build.py').read_text(encoding='utf8'),'interior/build.py','exec'),env)
    env['enhance']()
bpy.context.view_layer.update()
if 'rig' in args:run('source/rig.py')
if 'export' in args:
    bpy.ops.export_scene.gltf(filepath=str(root/'AMR26.glb'),export_format='GLB',export_animations=False,export_yup=True,export_tangents=True,export_extras=True,export_cameras=False,export_lights=False,export_image_format='AUTO')
if 'stage' in args:run('source/stage.py')
if 'occupied' in args:
    run('source/driver_probe.py')
else:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(root/('AMR26.blend' if 'final' in args else 'work/base.blend')),compress=False)
