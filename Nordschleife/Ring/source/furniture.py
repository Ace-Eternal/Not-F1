"""Install the common Ring safety hardware and structures in a Blender scene.

No GIS dependencies are needed here. Inputs are the ribbon and rails.npz
products in the Ring's metre-based ENU frame. Repeated post/bolt assemblies
remain instances; circulated panels and every gap remain editable meshes.
"""
from __future__ import annotations

from pathlib import Path
import importlib.util
import os
import sys
import numpy as np
import bpy
from mathutils import Matrix, Vector

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
UP=np.array([0.,0.,1.])
BOX,TRI,TEXT,NET,RETURN,BOUNDS,GRID=range(1,8)
LOCAL=1<<27
BEAM,AMBER,WHITE,CONCRETE=1,4,8,32
CUBE=np.array([[0,2,3,1],[4,5,7,6],[0,1,5,4],[1,3,7,5],[3,2,6,7],[2,0,4,6]],'i')
CORNERS=np.array([[x,y,z] for z in (-.5,.5) for y in (-.5,.5) for x in (-.5,.5)])
SECTION=np.array([
    [.052,-.314],[.033,-.314],[.020,-.301],[-.029,-.250],[-.033,-.237],
    [-.033,-.215],[-.028,-.206],[.036,-.170],[.042,-.163],[.042,-.145],
    [.036,-.138],[-.028,-.097],[-.033,-.088],[-.033,-.063],[-.029,-.054],
    [.029,-.008],[.040,0],[.061,0],[.061,-.005]])


def old_shaders():
    """Reuse the authored galvanisation and chain-link shaders, in isolation."""
    path=ROOT.parent/'Karussell/source'
    previous=sys.modules.get('studio')
    cwd=os.getcwd()
    try:
        for name in ('studio','hardware'):
            spec=importlib.util.spec_from_file_location(name,path/(name+'.py'))
            module=importlib.util.module_from_spec(spec)
            if name=='studio':sys.modules[name]=module
            spec.loader.exec_module(module)
        zinc,net=module.zinc_sheet(),module.chainlink()
    finally:
        if previous is None:sys.modules.pop('studio',None)
        else:sys.modules['studio']=previous
        os.chdir(cwd)
    zinc.name='Ring / weathered double flutes'
    net.name='Ring / diamond catch mesh'
    return zinc,net


def collection(parent,name):
    group=bpy.data.collections.new(name)
    parent.children.link(group)
    return group


def put(data,tag,array,fmt='f'):
    data.foreach_set(tag,np.ascontiguousarray(array,dtype=fmt).ravel())


def link(col,name,mesh):
    ob=bpy.data.objects.new(name,mesh)
    col.objects.link(ob)
    return ob


def mesh(col,name,p,f,mat,uv=None,tint=None,ids=None):
    p=np.asarray(p,'f').reshape(-1,3)
    m=bpy.data.meshes.new(name)
    m.vertices.add(len(p))
    put(m.vertices,'co',p)
    if len(f):
        idx=np.asarray(f,'i')
        m.loops.add(idx.size)
        m.polygons.add(len(idx))
        put(m.loops,'vertex_index',idx,'i')
        put(m.polygons,'loop_start',np.arange(len(idx))*idx.shape[1],'i')
        for material in mat:m.materials.append(material)
        if ids is not None:put(m.polygons,'material_index',ids,'i')
        if uv is not None:
            key,values=uv
            uvmap=m.uv_layers.new(name=key)
            put(uvmap.data,'uv',np.asarray(values).reshape(-1,2)[idx])
        if tint is not None:
            color=m.color_attributes.new(name='Tint',domain='POINT',type='BYTE_COLOR')
            rgba=np.ones((len(p),4),'f')
            rgba[:,:3]=np.asarray(tint).reshape(-1,3)
            put(color.data,'color',rgba)
        m.update(calc_edges=True)
    return link(col,name,m)


def unit(vec):
    return vec/np.maximum(.00001,np.linalg.norm(vec,axis=-1,keepdims=True))


def srgb(code):
    a=np.asarray(code,dtype='i8')
    value=((a[...,None]>>np.array([16,8,0]))&255)/255.
    return np.where(value>.04045,((value+.055)/1.055)**2.4,value/12.92)


def material(name,color,rough=.72,metal=0.,tinted=False,grain=0.):
    m=bpy.data.materials.new('Ring / '+name)
    m.use_nodes=True
    tree=m.node_tree
    bs=next(node for node in tree.nodes if node.type=='BSDF_PRINCIPLED')
    tint=tuple(srgb(color))+(1.,)
    m.diffuse_color=bs.inputs['Base Color'].default_value=tint
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if tinted:
        paint=tree.nodes.new('ShaderNodeVertexColor')
        paint.layer_name='Tint'
        paint.location=(-830.,240.)
        tree.links.new(paint.outputs['Color'],bs.inputs['Base Color'])
    if grain:
        xyz=tree.nodes.new('ShaderNodeNewGeometry')
        xyz.location=(-1050.,-180.)
        noise=tree.nodes.new('ShaderNodeTexNoise')
        noise.location=(-740.,-145.)
        noise.inputs['Scale'].default_value=grain
        noise.inputs['Detail'].default_value=4.45
        noise.inputs['Roughness'].default_value=.67
        tree.links.new(xyz.outputs['Position'],noise.inputs['Vector'])
        bump=tree.nodes.new('ShaderNodeBump')
        bump.location=(-315.,-230.)
        bump.inputs['Strength'].default_value=.38
        bump.inputs['Distance'].default_value=.0031
        tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],bs.inputs['Normal'])
        if tinted:
            layer=tree.nodes.new('ShaderNodeMixRGB')
            layer.blend_type='MULTIPLY'
            layer.location=(-380.,250.)
            layer.inputs[0].default_value=.365
            tree.links.new(paint.outputs['Color'],layer.inputs[1])
            tree.links.new(noise.outputs['Fac'],layer.inputs[2])
            tree.links.new(layer.outputs[0],bs.inputs['Base Color'])
    return m



def concrete_shader():
    """Gravity-aligned seepage, exposed aggregate and faint oxide streaks."""
    mat=material('T13 concrete',0x938d80,.84,.026,True,47.)
    tree=mat.node_tree
    bs=next(node for node in tree.nodes if node.type=='BSDF_PRINCIPLED')
    prev=bs.inputs['Base Color'].links[0].from_socket
    position=next(node for node in tree.nodes if node.type=='NEW_GEOMETRY')
    def node(kind,x,y):
        n=tree.nodes.new(kind)
        n.location=(x,y)
        return n
    vector=node('ShaderNodeVectorMath',-1170,-635)
    vector.operation='MULTIPLY'
    vector.inputs[1].default_value=(1.,1.,.12)
    tree.links.new(position.outputs['Position'],vector.inputs[0])
    marks=node('ShaderNodeTexNoise',-932,-667)
    marks.inputs['Scale'].default_value=4.73
    marks.inputs['Detail'].default_value=3.2
    marks.inputs['Roughness'].default_value=.675
    tree.links.new(vector.outputs[0],marks.inputs['Vector'])
    tint=node('ShaderNodeValToRGB',-615,-644)
    tint.color_ramp.elements[0].position=.276
    tint.color_ramp.elements[0].color=(.425,.395,.34,1.)
    tint.color_ramp.elements[1].position=.589
    tint.color_ramp.elements[1].color=(1.,1.,1.,1.)
    tree.links.new(marks.outputs['Fac'],tint.inputs[0])
    weather=node('ShaderNodeMixRGB',-95,335)
    weather.blend_type='MULTIPLY'
    weather.inputs[0].default_value=.83
    tree.links.new(prev,weather.inputs[1])
    tree.links.new(tint.outputs['Color'],weather.inputs[2])
    tree.links.new(weather.outputs[0],bs.inputs['Base Color'])
    return mat


def lattice(rows,cols):
    a=(np.arange(rows-1)[:,None]*cols+np.arange(cols-1)).ravel()
    return np.stack((a,a+1,a+cols+1,a+cols),axis=1)


def box_vertices(boxes):
    a=np.asarray(boxes).reshape(-1,4,3)
    return a[:,:1]+CORNERS@a[:,1:]


def box_indices(count):
    return (CUBE[None]+np.arange(count)[:,None,None]*8).reshape(-1,4)


def prototype(col,extra,metal,fastener,pressure):
    boxes=[]
    def box(x,y,z,w,d,h):
        boxes.append([[x,y,z],[w,0.,0.],[0.,d,0.],[0.,0.,h]])
    box(0,-.162,-.696,.016,.153,1.382)
    for y in (-.091,-.233):box(0,y,-.696,.105,.008,1.382)
    bolts=[]
    for i in range(3):
        z=-.339*i
        box(0,-.065,z-.154,.18,.044,.14)
        bolts.append([0.,-.041,z-.154,1.])
        if extra:
            for x in (-.037,.037):
                for dz in (-.078,-.228):bolts.append([x,.033,z+dz,.78])
    p=[box_vertices(boxes).reshape(-1,3)]
    f=[box_indices(len(boxes))]
    mats=[np.zeros(len(f[0]),'i')]
    count=8
    phase=np.arange(count)*2*np.pi/count
    circle=np.stack((np.cos(phase),np.zeros(count),np.sin(phase)),axis=1)
    for x,y,z,scale in bolts:
        offset=sum(len(a) for a in p)
        rings=[(.028,-.002),(.026,.004),(.021,.011),(.017,.018),(.0002,.019)]
        p.append(np.concatenate([np.array([x,y+depth*scale,z])+circle*radius*scale for radius,depth in rings]))
        q=np.arange(count*(len(rings)-1))
        end=q+(q%count<count-1)*count+1-count
        f.append(offset+np.stack((q,q+count,end+count,end),axis=1))
        mats.append(np.where(q<count,2,1))
    name='Overlap fasteners' if extra else 'Standard fasteners'
    ob=mesh(col,name,np.vstack(p),np.vstack(f),[metal,fastener,pressure],ids=np.concatenate(mats))
    ob.hide_render=True
    ob.hide_set(True)
    return ob


def instances(col,name,source,positions,angles):
    cloud=mesh(col,name,positions,[],[])
    rotation=cloud.data.attributes.new(name='Alignment',type='FLOAT_VECTOR',domain='POINT')
    put(rotation.data,'vector',np.column_stack((np.zeros((len(angles),2)),angles)))
    graph=bpy.data.node_groups.new(name,'GeometryNodeTree')
    graph.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    graph.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(key,x,y):
        n=graph.nodes.new(key)
        n.location=(x,y)
        return n
    inp=node('NodeGroupInput',-630,320)
    out=node('NodeGroupOutput',260,270)
    make=node('GeometryNodeInstanceOnPoints',20,270)
    info=node('GeometryNodeObjectInfo',-590,80)
    info.inputs['Object'].default_value=source
    info.transform_space='ORIGINAL'
    attr=node('GeometryNodeInputNamedAttribute',-610,-190)
    attr.data_type='FLOAT_VECTOR'
    attr.inputs['Name'].default_value='Alignment'
    rot=node('FunctionNodeEulerToRotation',-310,-130)
    graph.links.new(attr.outputs['Attribute'],rot.inputs[0])
    graph.links.new(rot.outputs[0],make.inputs['Rotation'])
    graph.links.new(inp.outputs[0],make.inputs['Points'])
    graph.links.new(info.outputs['Geometry'],make.inputs['Instance'])
    graph.links.new(make.outputs['Instances'],out.inputs[0])
    cloud.modifiers.new(name,'NODES').node_group=graph
    cloud['Count']=int(len(positions))
    return cloud


def strips(col,zinc,paths):
    posts=[[],[]]
    for serial,(path,side,flags) in enumerate(paths):
        if len(path)<2:continue
        s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path[:,:2],axis=0),axis=1))]
        if s[-1]<.01:continue
        tangent=unit(np.gradient(path[:,:2],axis=0))
        normal=np.c_[tangent[:,::-1]*[side,-side],np.zeros(len(path))]
        # Split by metre length to keep the steel independently editable.
        cuts=np.r_[np.searchsorted(s,np.arange(0.,s[-1],980.)),len(s)-1]
        for a,b in zip(cuts[:-1],cuts[1:]):
            if b<=a:continue
            sl=slice(a,b+1)
            p,t,fl=path[sl],s[sl],flags[sl]
            n=len(SECTION)
            idx=lattice(len(p),n)
            if side<0:idx=idx[:,::-1]
            uv=np.stack(np.broadcast_arrays(t[:,None],1.+SECTION[None,:,1]/.314),axis=2)
            verts=[];colours=[]
            for level in range(3):
                vertices=p[:,None]+normal[sl,None]*SECTION[None,:,0,None]+UP*(SECTION[:,1,None]-.339*level)
                verts.append(vertices)
                shade=(.423-level*.018)*(.94+.075*np.sin(np.floor(t/4.)*35.77+level*1.8))
                attrs=np.column_stack((shade,.87*((fl&WHITE)>0),.96*((fl&AMBER)>0)))
                colours.append(np.repeat(attrs,n,axis=0))
            faces=np.vstack([idx+i*n*len(p) for i in range(3)])
            ob=mesh(col,'Armco / %03d · %d m'%(serial,round(s[a])),
                    np.vstack(verts),faces,[zinc],('Rolled',np.tile(uv,(3,1,1))),np.vstack(colours))
            ob['Cross section']='3 × W, 314 mm, 339 mm pitch'
        pitch=np.arange(0.,s[-1]-.005,2.)
        loc=np.column_stack([np.interp(pitch,s,a) for a in path.T])
        yaw=np.unwrap(np.arctan2(tangent[:,1],tangent[:,0]))+np.pi*(side<0)
        pose=np.column_stack((loc,np.interp(pitch,s,yaw)))
        posts[1].append(pose[::2]);posts[0].append(pose[1::2])
    return [np.vstack(items) for items in posts if items]


def fencing(col,path,side,net,metal,seq):
    n=len(path)
    if n<2:return
    direction=unit(np.gradient(path[:,:2],axis=0))
    arm=np.c_[direction[:,::-1]*[-side,side],np.zeros(n)]
    a=path-UP*.145
    b=path+UP*2.42
    c=path+UP*2.87+arm*.49
    length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    uv=np.stack(np.broadcast_arrays(length[:,None],[-.145,2.42,3.08]),axis=2)
    mesh(col,'Catch mesh / %03d'%seq,np.stack((a,b,c),axis=1),lattice(n,3),[net],('Fence',uv))
    rods=[]
    def bars(p,q,r):
        w=q-p
        t=unit(w)
        u=unit(np.cross(t,np.where(abs(t[:,2:])>.97,np.array([1.,0.,0.]),UP)))
        v=np.cross(t,u)
        rods.append(np.stack(((p+q)/2,u*r,v*r,w),axis=1))
    bars(a,b,.079)
    bars(b,c,.069)
    bars(path+UP*.038,path+UP*.214,.107)
    for line,width in [(path+UP*.135,.024),(b,.044),(c,.026),(path+UP*1.17,.018)]:
        bars(line[:-1],line[1:],width)
    bars(a[:-1:5],b[1::5],.049)
    boxes=np.concatenate(rods)
    mesh(col,'Standards and stays / %03d'%seq,box_vertices(boxes),box_indices(len(boxes)),[metal])


def mask_runs(mask):
    return np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)


def pit_wall(p,side,boxes):
    for i,(a,b) in enumerate(zip(p[:-1],p[1:])):
        w=(b-a)*1.008
        n=unit(np.cross(w,UP))*side
        c=(a+b)*.5+n*.116
        for center,width,height,color in [
                (c-UP*.573,.33,1.22,0x99978e if i%11 else 0x868680),
                (c,.392,.113,0xb4b5ae),(c-UP*.897-n*.163,.018,.268,0x605f57)]:
            boxes.append((np.stack((center,w,n*width,UP*height)),color|(3<<24)))
        if i%3==0:
            boxes.append((np.stack((c-UP*.51-n*.168,unit(w)*.028,n*.017,UP*.974)),0x595a54))


def labels(col,items):
    paints={}
    glyphs=[]
    for a,code in items:
        text=''.join(chr(int(v)) for v in a[9:])
        data=bpy.data.curves.new(text,'FONT')
        data.body=text
        data.align_x=data.align_y='CENTER'
        data.resolution_u=6
        data.fill_mode='FRONT'
        ink=code&0xffffff
        if ink not in paints:
            paints[ink]=material('Enamel lettering %06x'%ink,ink,.56,.09)
        data.materials.append(paints[ink])
        ob=link(col,text,data)
        glyphs.append((ob,a[:3],a[3:6],a[6:9]))
    bpy.context.view_layer.update()
    for ob,p,u,v in glyphs:
        w=max(ob.dimensions.x,.002)
        h=max(ob.dimensions.y,.002)
        normal=unit(np.cross(u,v))
        basis=np.column_stack((u*.94/w,v*.845/h,normal))
        m=Matrix(basis.tolist()).to_4x4()
        m.translation=Vector(p)
        ob.matrix_world=m


def buildings(col,boxes,triangles,grids):
    mats=[material('Brushed concrete and enamel',0xa29e93,.79,.07,True,12.),
          material('Cold formed steel',0x7b8385,.57,.51,True,24.),
          material('Service apron',0x74716a,.88,.01,True,66.),
          concrete_shader()]
    for obj_type,entries in [('Structure',boxes),('Survey building',triangles)]:
        if not entries:continue
        # Spatial groups keep the viewport and object selection practical.
        groups={}
        for p,code in entries:
            key=tuple(np.floor(p[0,:2]/225.).astype('i'))
            groups.setdefault(key,[]).append((p,code))
        for (x,y),parts in groups.items():
            p,code=zip(*parts)
            p=np.asarray(p)
            code=np.asarray(code)
            if obj_type=='Structure':
                verts=box_vertices(p)
                faces=box_indices(len(p))
                neg=np.linalg.det(p[:,1:])<0.
                flips=np.repeat(neg,6)
                faces[flips]=faces[flips,::-1]
                ids=np.repeat((code>>24)&3,6)
            else:
                verts=p
                faces=np.arange(len(p)*3).reshape(-1,3)
                ids=(code>>24)&3
            tint=np.repeat(srgb(code),verts.shape[1],axis=0)
            mesh(col,f'{obj_type} / {x} {y}',verts,faces,mats,tint=tint,ids=ids)
    for seq,(a,code) in enumerate(grids):
        m=int(a[0])
        verts=a[1:].reshape(-1,m,3)
        faces=lattice(len(verts),m)
        if np.cross(verts[0,1]-verts[0,0],verts[1,0]-verts[0,0])[2]<0:
            faces=faces[:,::-1]
        tint=np.broadcast_to(srgb(code),verts.shape)
        mesh(col,'Service lane / %02d'%seq,verts,faces,[mats[(code>>24)&3]],tint=tint)


def apply(scene,keep_karussell=False):
    road_path=Path(os.environ.get('RING_ROAD',WORK/'ribbon.npz'))
    rails_path=Path(os.environ.get('RING_RAILS',WORK/'rails.npz'))
    with np.load(road_path) as road:
        s=road['s'].astype('d')
    fields=dict(np.load(rails_path))
    if len(s)!=len(fields['inner']):
        raise ValueError('Road stations do not match the steel survey. Rebuild rails.npz.')
    root=collection(scene.collection,'16   /   Armco and structures')
    beams=collection(root,'Rolled steel')
    fence=collection(root,'Catch fencing')
    architecture=collection(root,'Buildings and bridges')
    enamel=collection(root,'Sector and distance signs')
    poles=collection(root,'Galvanised standards')
    base=collection(root,'Post prototypes')
    targets=[];paths=[];nets=[];boxes=[];triangles=[];grids=[]
    a=fields['structFloat']
    limits=None
    for kind,offset,size,style in fields['structIndex'].reshape(-1,4).tolist():
        if keep_karussell and style&LOCAL:continue
        p=a[offset:offset+size].astype('d')
        if kind==BOX:boxes.append((p.reshape(4,3),style))
        elif kind==TRI:triangles.append((p.reshape(3,3),style))
        elif kind==TEXT:targets.append((p,style))
        elif kind==NET:nets.append((p.reshape(-1,3),-1 if style&1 else 1))
        elif kind==RETURN:
            line=p.reshape(-1,3)
            flags=np.full(len(line),1|((style>>1)&63),'u1')
            arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line[:,:2],axis=0),axis=1))]
            flags[arc>=3.92]&=np.uint8(255-AMBER)
            paths.append((line,-1 if style&1 else 1,flags))
        elif kind==BOUNDS:limits=p
        elif kind==GRID:grids.append((p,style))
    keep=np.ones(len(s)-1,bool)
    if keep_karussell and limits is not None:
        middle=(s[1:]+s[:-1])*.5
        keep=(middle<limits[0])|(middle>limits[1])
    for name,side in [('inner',-1),('outer',1)]:
        p=fields[name].astype('d')
        flags=fields[name+'Flags']
        has=(flags[:-1]&BEAM)>0
        rigid=(flags[:-1]&CONCRETE)>0
        for i,j in mask_runs(keep&has&~rigid):
            paths.append((p[i:j+1],side,flags[i:j+1]))
        for i,j in mask_runs(keep&has&rigid):
            pit_wall(p[i:j+1],side,boxes)
    zinc,net=old_shaders()
    metal=material('Safety posts',0x7b8280,.56,.73)
    bolt=material('Galvanised bolt heads',0x9fa4a6,.405,.76)
    washer=material('Back plates',0x555e60,.64,.67)
    dark=material('Woven mesh supports',0x5f6966,.58,.57)
    buildings(architecture,boxes,triangles,grids)
    labels(enamel,targets)
    poses=strips(beams,zinc,paths)
    for i,arr in enumerate(poses):
        if len(arr):
            source=prototype(base,bool(i),metal,bolt,washer)
            instances(poles,'Post instances / '+str(i+1),source,arr[:,:3],arr[:,3])
    for i,(path,side) in enumerate(nets):
        fencing(fence,path,side,net,dark,i)
    scene['Safety hardware / steel runs']=len(paths)
    scene['Safety hardware / standards']=sum(len(a) for a in poses)
    scene['Safety hardware / signs']=len(targets)
    scene['Safety hardware / preserved Karussell']=bool(keep_karussell)
    print('[structures]',len(paths),'beam runs,',sum(len(a) for a in poses),
          'post assemblies,',len(nets),'fence runs,',len(targets),'sign faces',flush=True)
    return root
