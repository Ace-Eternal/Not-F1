"""Build the complete, packed Vale Dourado scene around the same rigged W11.
Run Blender in background mode with the saved W11 file as the initial scene.
The directory after -- is the output of export.cjs. All distances are metres.
"""
from pathlib import Path
import sys,math,json,time,os
import bpy
import numpy as np
from mathutils import Matrix,Vector
if not bpy.app.background or 'W11' not in bpy.data.objects:
    raise RuntimeError('Start in background mode with W11/W11.blend')
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base.parent/'W11'/'source'))
from rotor import stays_on_axle
folder=Path(sys.argv[sys.argv.index('--')+1]).resolve()
dst=Path(os.environ.get('VD_BLEND',str(base/'ValeDourado.blend'))).resolve()
if dst==Path(bpy.data.filepath).resolve():raise ValueError('Refusing to replace the input W11')
raw=np.memmap(folder/'scene.dat',dtype='u1',mode='r')
meta=json.loads((folder/'scene.json').read_text())
assert meta['bytes']==raw.size and meta['stationCount']%6==0
T0=time.monotonic()
def report(*args):print('VD • %.1fs'%(time.monotonic()-T0),*args,flush=True)
def arr(spec,dim=3,dtype='<f4'):
    if spec is None:return None
    off,total=spec
    return np.ndarray((total//dim,dim),dtype=dtype,buffer=raw,offset=off)
axes=np.asarray(((1,0,0),(0,0,-1),(0,1,0)),'f')
def conv(a):return np.ascontiguousarray(a[..., [0,2,1]]*np.asarray([1,-1,1],'f'))
def xyz(p):return Vector((p[0],-p[2],p[1]))
def put(a,name,data,dt='f'):
    a.foreach_set(name,np.ascontiguousarray(data,dtype=dt).ravel())
def smooth(lo,hi,x):
    a=np.clip((x-lo)/(hi-lo),0,1)
    return a*a*(3-2*a)
scene=bpy.context.scene
master=scene.collection
def collection(name,parent=master):
    c=bpy.data.collections.new(name);parent.children.link(c);return c
def create(name,data,dest):
    obj=bpy.data.objects.new(name,data)
    dest.objects.link(obj)
    return obj
old=list(master.children)
vehicle=collection('01  •  W11  |  No. 44')
cameras=collection('02  •  Cameras, sun and circuit path')
eye=bpy.data.objects['Cockpit • eye point']
for c in old:
    if c.name.startswith('Studio'):
        for obj in list(c.objects):
            if obj==eye:cameras.objects.link(obj)
            else:bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.collections.remove(c)
    else:
        vehicle.children.link(c);master.children.unlink(c)
driver=bpy.data.objects['W11'];driver.location=xyz(meta['grid'])
scene.name='Vale Dourado  •  Silver Arrows'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
world=collection('03  •  Vale Dourado')
names=['Road & pit lane','Armco, fences & signs','Pits & control tower','Tribunes & spectators',
       'Crossings & cuttings','Vila da Serra','Safety, services & timing','Reservoir & marina',
       'Bridge & waterfront','Terrain & distant mountains','Native vegetation','Materials & prototypes']
layers=[collection('%02d  •  '%(j+1)+s,world) for j,s in enumerate(names)]
layers[-1].hide_viewport=True;layers[-1].hide_render=True
def layer(item):
    kind=item['type'];name=item['parentName'] or item['name'] if 'parentName' in item else item['name']
    if kind=='Nature':return 10
    if kind=='Earth' or name.startswith('Serra / ridge'):return 9
    if kind=='Road':return 0
    if kind=='Verge':return 1
    if name.startswith(('Parque','Oficina móvel')):return 2
    if kind=='Pits':return 3 if item['name'].startswith('Spectators') else 2
    for index,keys in [(3,('Tribuna','Spectators','Bandeiras')),(4,('Passarela','Talude','Pedra','Estrada')),
                       (5,('Capela','Casarão','Vila')),(7,('Clube','Veleiro','Represa')),
                       (8,('Ponte','Orla','Rodovia'))]:
        if name.startswith(keys) or item['name'].startswith(keys):return index
    return 6
images={}
def image(key,linear=False):
    tag=(key,linear)
    if tag not in images:
        if key=='dome':p=folder/'dome.hdr'
        elif key.startswith('signage-'):p=folder/(key+'.png')
        elif key in ('terrain','tar'):p=folder/(key+'.webp')
        else:p=base/'textures'/(key+'.webp')
        im=bpy.data.images.load(str(p))
        if not im.size[0]:raise ValueError(p)
        if linear:im.colorspace_settings.name='Non-Color'
        if key in ('tar','terrain'):im.alpha_mode='CHANNEL_PACKED'
        im.name='VD / '+p.name
        im.pack()
        im.filepath_raw='//materials/'+p.name
        images[tag]=im
    return images[tag]
def node(t,kind,x,y,label=''):
    n=t.nodes.new(kind);n.location=x,y
    if label:n.label=label
    return n
def connect(t,pin,*sockets):
    for q in sockets:t.links.new(pin,q)
def combine(t,op,a,b,x,y,factor=1):
    n=node(t,'ShaderNodeMixRGB',x,y)
    n.blend_type=op;n.inputs[0].default_value=factor
    for j,inp in enumerate((a,b)):
        if isinstance(inp,(tuple,list)):n.inputs[j+1].default_value=(*inp,1)
        else:t.links.new(inp,n.inputs[j+1])
    return n.outputs[0]
def uvnode(t,name,x,y):
    n=node(t,'ShaderNodeUVMap',x,y);n.uv_map=name;return n.outputs[0]
def picture(t,key,x,y,data=False,uv=None):
    n=node(t,'ShaderNodeTexImage',x,y,key);n.image=image(key,data)
    if uv:t.links.new(uv,n.inputs[0])
    n.width=206
    return n
def bump(t,bs,key,amount,uvname='UVMap',height=False):
    p=uvnode(t,uvname,-1030,-513)
    src=picture(t,key,-810,-514,not height,p)
    if height:
        n=node(t,'ShaderNodeBump',-259,-514)
        n.inputs['Strength'].default_value=.425;n.inputs['Distance'].default_value=amount
        t.links.new(src.outputs[0],n.inputs['Height'])
    else:
        n=node(t,'ShaderNodeNormalMap',-259,-514)
        n.inputs['Strength'].default_value=amount;n.uv_map=uvname
        t.links.new(src.outputs[0],n.inputs['Color'])
    t.links.new(n.outputs[0],bs.inputs['Normal'])
materials={}
def finish(item,use_color):
    mid=item['mat'];d=meta['mats'][mid]
    group=layer(item);road=d['name'].startswith('Race surface')
    terrain=item['type']=='Earth';far=item['name'].startswith('Serra / ridge')
    vegetation=item['type']=='Nature';water=item['name'].startswith('Represa')
    key=(mid,use_color,terrain,far,water,vegetation)
    if key in materials:return materials[key]
    name=d['name']
    if far:name='Distant geology'
    elif water:name='Represa / shallow ripples'
    elif vegetation:name=d['decal'] or item['name'].split(' ')[0]
    elif item['name'].startswith('Road '):name='Drain / metal grate'
    elif 'Barreira de pneus' in item['name']:name='Tyres / barrier'
    m=materials[key]=bpy.data.materials.new('VD / '+name)
    m.use_nodes=True;m.diffuse_color=(*[min(1,j) for j in d['tint']],1)
    t=m.node_tree
    bs=t.nodes.get('Principled BSDF');bs.location=364,278
    t.nodes.get('Material Output').location=724,278
    bs.inputs['Roughness'].default_value=d['matte']
    bs.inputs['Metallic'].default_value=d['steel']
    tex=None;pin=None
    if water:
        bs.inputs['Base Color'].default_value=(.013,.077,.084,1)
        bs.inputs['Roughness'].default_value=.106
        bs.inputs['IOR'].default_value=1.333
        bs.inputs['Metallic'].default_value=.24
        coord=node(t,'ShaderNodeTexCoord',-895,129)
        noise=node(t,'ShaderNodeTexNoise',-581,129)
        noise.inputs['Scale'].default_value=2.57
        noise.inputs['Detail'].default_value=4.32
        noise.inputs['Roughness'].default_value=.525
        t.links.new(coord.outputs['Object'],noise.inputs['Vector'])
        n=node(t,'ShaderNodeBump',-234,129)
        n.inputs['Strength'].default_value=.357;n.inputs['Distance'].default_value=.093
        t.links.new(noise.outputs[0],n.inputs['Height']);t.links.new(n.outputs[0],bs.inputs['Normal'])
        m.diffuse_color=(.04,.26,.33,1)
        return m
    if road or terrain or far or d['decal']:
        key='tar' if road else 'terrain' if terrain else 'shale' if far else d['decal']
        tex=picture(t,key,-808,271,False,uvnode(t,'UVMap',-1041,263))
        pin=tex.outputs[0]
        if road:
            t.links.new(tex.outputs[1],bs.inputs['Roughness'])
            sub=picture(t,'asphalt',-803,-99,False,uvnode(t,'Grain',-1050,-98))
            grain=combine(t,'MULTIPLY',sub.outputs[0],(38,43,46),-517,-93)
            pin=combine(t,'MULTIPLY',pin,grain,-240,206,.322)
            bump(t,bs,'asphaltNR',.472,'Grain')
            bs.inputs['IOR'].default_value=1.413
        elif terrain:
            sub=picture(t,'turf',-803,-99,False,uvnode(t,'Grain',-1050,-98))
            grain=combine(t,'MULTIPLY',sub.outputs[0],(14,24,36),-504,-82)
            pin=combine(t,'MULTIPLY',pin,grain,-240,208,.32)
            soil=node(t,'ShaderNodeMapRange',-1170,-728,'Shelter beneath tree crowns')
            soil.inputs[1].default_value=.51;soil.inputs[2].default_value=.99
            t.links.new(tex.outputs[1],soil.inputs[0])
            # Tile close-range scan detail in metres, using the coverage map
            # baked from the distribution of trees along this exact course.
            uv=uvnode(t,'Grain',-1520,-334)
            litter=picture(t,'humus',-1292,-345,False,uv)
            # Under the closed canopy the baked colour already contains the
            # horizon occlusion. Sample the reflectance of the leaf litter
            # directly here so Cycles does not darken that term a second time.
            hue=combine(t,'MULTIPLY',litter.outputs[0],(.726,.813,.802),-845,-355)
            mulch=node(t,'ShaderNodeMixRGB',-29,7,'Organic surface')
            mulch.blend_type='MIX'
            t.links.new(soil.outputs[0],mulch.inputs[0])
            t.links.new(pin,mulch.inputs[1]);t.links.new(hue,mulch.inputs[2]);pin=mulch.outputs[0]
            grass=picture(t,'turfN',-770,-719,True,uv)
            floor=picture(t,'humusN',-770,-1072,True,uv)
            mix=node(t,'ShaderNodeMixRGB',-435,-736)
            t.links.new(soil.outputs[0],mix.inputs[0]);t.links.new(grass.outputs[0],mix.inputs[1])
            t.links.new(floor.outputs[0],mix.inputs[2])
            n=node(t,'ShaderNodeNormalMap',-158,-636)
            n.inputs['Strength'].default_value=.637;n.uv_map='Grain'
            t.links.new(mix.outputs[0],n.inputs['Color'])
            t.links.new(n.outputs[0],bs.inputs['Normal'])
        elif far:
            pin=combine(t,'MULTIPLY',pin,(.843,1.12,1.64),-259,203)
            # Granite next to shadowed clusters of canopy at several scales.
            coord=node(t,'ShaderNodeTexCoord',-1545,-215)
            forest=node(t,'ShaderNodeTexNoise',-1315,-160,'Dark woodlands')
            forest.inputs['Scale'].default_value=.056
            forest.inputs['Detail'].default_value=6.25
            forest.inputs['Roughness'].default_value=.613
            forest.inputs['Distortion'].default_value=.206
            t.links.new(coord.outputs['Object'],forest.inputs['Vector'])
            var=node(t,'ShaderNodeMapRange',-1050,-219)
            var.inputs[1].default_value=.23;var.inputs[2].default_value=.786
            var.inputs[3].default_value=.163;var.inputs[4].default_value=1.61
            t.links.new(forest.outputs[0],var.inputs[0])
            pin=combine(t,'MULTIPLY',pin,var.outputs[0],-248,-27)
            n=node(t,'ShaderNodeBump',-213,-297)
            n.inputs['Strength'].default_value=.431;n.inputs['Distance'].default_value=1.09
            t.links.new(forest.outputs[0],n.inputs['Height']);t.links.new(n.outputs[0],bs.inputs['Normal'])
        elif d['name'].startswith('Stratified road cut'):
            space=node(t,'ShaderNodeTexCoord',-1425,189,'Stone in object space')
            scale=node(t,'ShaderNodeVectorMath',-1162,178)
            scale.operation='MULTIPLY'
            t.links.new(space.outputs['Object'],scale.inputs[0]);scale.inputs[1].default_value=(.159,.159,.173)
            tex.projection='BOX';tex.projection_blend=.263
            t.links.new(scale.outputs[0],tex.inputs[0])
            n=node(t,'ShaderNodeBump',-296,-195)
            n.inputs['Strength'].default_value=.527;n.inputs['Distance'].default_value=.106
            t.links.new(pin,n.inputs['Height']);t.links.new(n.outputs[0],bs.inputs['Normal'])
        elif d['normal']:bump(t,bs,d['normal'],d['amount'])
        elif name.startswith('Rolled rumble'):bump(t,bs,'cementN',.25)
        if d['alpha'] or d['opacity']<.999 or d.get('transparent',False):
            op=node(t,'ShaderNodeMath',-230,-222)
            op.operation='GREATER_THAN' if d['alpha'] else 'MULTIPLY'
            op.inputs[1].default_value=d['alpha'] or d['opacity']
            t.links.new(tex.outputs['Alpha'],op.inputs[0]);t.links.new(op.outputs[0],bs.inputs['Alpha'])
        t.nodes.active=tex
    if vegetation and (d['decal'] or '').startswith(('bark','heartwood')):
        # Vertex height is relative to each root in prototype space.
        coverage=node(t,'ShaderNodeAttribute',-1573,905,'Damp foot of trunk')
        coverage.attribute_name='rind'
        uv=uvnode(t,'UVMap',-1497,454)
        lichen=picture(t,'lichen',-1258,502,False,uv)
        wash=combine(t,'MULTIPLY',lichen.outputs[0],(.393,.591,.277),-938,756)
        patch=node(t,'ShaderNodeMixRGB',-637,771,'Lichen')
        t.links.new(coverage.outputs['Fac'],patch.inputs[0]);t.links.new(pin,patch.inputs[1])
        t.links.new(wash,patch.inputs[2]);pin=patch.outputs[0]
        moss=picture(t,'lichenN',-810,-970,True,uv)
        relief=node(t,'ShaderNodeNormalMap',-499,-939,'Lichen relief')
        relief.inputs['Strength'].default_value=.56;relief.uv_map='UVMap'
        t.links.new(moss.outputs[0],relief.inputs[1])
        old=bs.inputs['Normal'].links[0].from_socket
        blend=node(t,'ShaderNodeMixRGB',50,-451)
        t.links.new(coverage.outputs['Fac'],blend.inputs[0]);t.links.new(old,blend.inputs[1])
        t.links.new(relief.outputs[0],blend.inputs[2]);t.links.new(blend.outputs[0],bs.inputs['Normal'])
    if use_color:
        tint=node(t,'ShaderNodeVertexColor',-796,485)
        tint.layer_name='Finish'
        painted=tint.outputs[0]
        if mid=='Uniforms':
            # Interpolate the three masks over each triangle. Pigments live
            # on the editable seat locations, shared by all parts of a fan.
            tint.location=(-1480,749)
            channels=node(t,'ShaderNodeSeparateColor',-1264,749)
            t.links.new(painted,channels.inputs[0])
            swatches=[]
            for j,field in enumerate(('jersey','complexion','denim')):
                dye=node(t,'ShaderNodeAttribute',-1255,1180-j*275,field)
                dye.attribute_type='INSTANCER';dye.attribute_name=field
                swatches.append(combine(t,'MULTIPLY',dye.outputs['Color'],channels.outputs[j],-971,1135-j*237))
            combined=combine(t,'ADD',swatches[0],swatches[1],-723,1065)
            painted=combine(t,'ADD',combined,swatches[2],-598,777)
        pin=painted if pin is None else combine(t,'MULTIPLY',pin,painted,-392,402)
    if vegetation:
        flag=node(t,'ShaderNodeAttribute',-538,710,'Per-instance tint')
        flag.attribute_type='INSTANCER';flag.attribute_name='variation'
        pin=combine(t,'MULTIPLY',pin,flag.outputs['Color'],25,485,.68)
    if any(abs(k-1)>.0002 for k in d['tint']) and pin is not None:
        pin=combine(t,'MULTIPLY',pin,d['tint'],10,257)
    if pin is None:bs.inputs['Base Color'].default_value=(*d['tint'],1)
    else:t.links.new(pin,bs.inputs['Base Color'])
    if far:
        # Atmospheric perspective on the outer ridges only. Ground detail
        # stays legible in the orthographic plan and the marshal cameras.
        eye=node(t,'ShaderNodeCameraData',216,-307)
        dist=node(t,'ShaderNodeMath',454,-280);dist.operation='MULTIPLY'
        geometry=node(t,'ShaderNodeNewGeometry',-422,-735)
        axes=node(t,'ShaderNodeSeparateXYZ',-193,-735)
        height=node(t,'ShaderNodeMapRange',32,-677,'Inversion at the foothills')
        height.interpolation_type='SMOOTHERSTEP'
        height.inputs[1].default_value=-18.;height.inputs[2].default_value=169.
        height.inputs[3].default_value=-.000094;height.inputs[4].default_value=-.00061
        t.links.new(geometry.outputs['Position'],axes.inputs[0])
        t.links.new(axes.outputs['Z'],height.inputs[0])
        t.links.new(height.outputs[0],dist.inputs[1])
        t.links.new(eye.outputs['View Distance'],dist.inputs[0])
        haze=node(t,'ShaderNodeMath',664,-310);haze.operation='EXPONENT'
        t.links.new(dist.outputs[0],haze.inputs[0])
        path=node(t,'ShaderNodeLightPath',411,-505)
        ray=node(t,'ShaderNodeMath',685,-540);ray.operation='MULTIPLY_ADD'
        ray.inputs[1].default_value=-.82;ray.inputs[2].default_value=1.
        t.links.new(path.outputs['Is Camera Ray'],ray.inputs[0])
        gate=node(t,'ShaderNodeMath',910,-384);gate.operation='MAXIMUM'
        t.links.new(haze.outputs[0],gate.inputs[0]);t.links.new(ray.outputs[0],gate.inputs[1])
        hazeColor=node(t,'ShaderNodeEmission',937,-99)
        hazeColor.inputs[0].default_value=(.484,.567,.692,1.)
        mix=node(t,'ShaderNodeMixShader',1197,291)
        t.links.new(gate.outputs[0],mix.inputs[0]);t.links.new(hazeColor.outputs[0],mix.inputs[1])
        t.links.new(bs.outputs[0],mix.inputs[2])
        out=t.nodes.get('Material Output');out.location=(1538,267)
        t.links.new(mix.outputs[0],out.inputs[0])
    if vegetation and d['alpha'] and pin is not None:
        # The cards represent clusters of leaves. Transmitted light gives
        # the bottom of the crown a green bounce instead of an opaque cutout.
        t.links.new(pin,bs.inputs['Emission Color'])
        # A low diffuse floor keeps shadow detail on the underside of a frond.
        bs.inputs['Emission Strength'].default_value=.354
        thin=node(t,'ShaderNodeBsdfTranslucent',381,-153,'Light through leaves')
        t.links.new(pin,thin.inputs['Color'])
        blend=node(t,'ShaderNodeMixShader',729,247,'Thin lamina')
        blend.inputs[0].default_value=.31
        t.links.new(bs.outputs[0],blend.inputs[1])
        t.links.new(thin.outputs[0],blend.inputs[2])
        # Alpha is applied to the combined BSDF once. Translucency must never
        # reveal the rectangular carrier of the cutout.
        alpha_link=bs.inputs['Alpha'].links[0]
        mask=alpha_link.from_socket
        t.links.remove(alpha_link)
        bs.inputs['Alpha'].default_value=1.
        clear=node(t,'ShaderNodeBsdfTransparent',713,-86)
        gate=node(t,'ShaderNodeMixShader',1016,242,'Leaf cutout')
        # Transmit a small fraction of sunlight through a leaf even during
        # a shadow ray. Deep overlaps attenuate it multiplicatively.
        light_path=node(t,'ShaderNodeLightPath',388,-489,'Foliage rays')
        transmission=node(t,'ShaderNodeMath',668,-361,'Sun through leaf')
        transmission.operation='MULTIPLY_ADD'
        transmission.inputs[1].default_value=-.357
        transmission.inputs[2].default_value=1.
        t.links.new(light_path.outputs['Is Shadow Ray'],transmission.inputs[0])
        amount=node(t,'ShaderNodeMath',918,-278)
        amount.operation='MULTIPLY'
        t.links.new(transmission.outputs[0],amount.inputs[0])
        t.links.new(mask,amount.inputs[1]);t.links.new(amount.outputs[0],gate.inputs[0])
        t.links.new(clear.outputs[0],gate.inputs[1]);t.links.new(blend.outputs[0],gate.inputs[2])
        out=t.nodes.get('Material Output');out.location=(1246,242)
        t.links.new(gate.outputs[0],out.inputs['Surface'])
        bs.inputs['Roughness'].default_value=.872
        bs.inputs['Specular IOR Level'].default_value=.167
    elif vegetation and (d['decal'] or '').startswith(('bark','heartwood')) and pin is not None:
        bs.inputs['Roughness'].default_value=.927
        t.links.new(pin,bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.213
    elif vegetation and pin is not None and item['name'] in ('Meadow','Wildflowers','Forest litter','Tufts'):
        t.links.new(pin,bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.156
    elif terrain and pin is not None:
        # The low-frequency sky term follows mapped shelter. Keep sunlit
        # grass unchanged, including on the orthographic track map.
        bounce=node(t,'ShaderNodeMath',-2,-241,'Canopy skylight')
        bounce.operation='MULTIPLY';bounce.inputs[1].default_value=.192
        t.links.new(soil.outputs[0],bounce.inputs[0])
        t.links.new(pin,bs.inputs['Emission Color'])
        t.links.new(bounce.outputs[0],bs.inputs['Emission Strength'])
    elif d['lit'] and pin is not None:
        t.links.new(pin,bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=2.5 if 'Dot' in name else 1.4
    elif d.get('litDecal') and pin is not None:
        t.links.new(pin,bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=max(d['emission'])
    elif d.get('emission') and max(d['emission'])>0:
        bs.inputs['Emission Color'].default_value=(*d['emission'],1)
        bs.inputs['Emission Strength'].default_value=1.7
    return m
def polydata(name,pts,index,normal,color,uv,extra=None):
    mesh=bpy.data.meshes.new(name)
    mesh.vertices.add(len(pts))
    put(mesh.vertices,'co',pts)
    mesh.loops.add(index.size)
    put(mesh.loops,'vertex_index',index,'i')
    mesh.polygons.add(len(index))
    put(mesh.polygons,'loop_start',np.arange(len(index),dtype='i')*3,'i')
    mesh.update(calc_edges=True)
    if uv is not None:
        def layer(label,pairs):
            arr=mesh.uv_layers.new(name=label,do_init=False)
            put(arr.uv,'vector',pairs)
        layer('UVMap',uv)
        if extra is not None:layer('Grain',extra)
        mesh.uv_layers.active_index=0
        mesh.uv_layers[0].active_render=True
    if color is not None:
        attr=mesh.color_attributes.new('Finish','FLOAT_COLOR','POINT')
        rgba=np.ones((len(color),4),'f');rgba[:,:3]=color
        put(attr.data,'color',rgba)
    if normal is not None:
        put(mesh.polygons,'use_smooth',np.ones(len(index),dtype=bool),'?')
        mesh.normals_split_custom_set_from_vertices(np.asarray(normal,dtype='f'))
    return mesh
def distribute(item,prototype,mats=None,paints=None,layer_id=10):
    """One editable vertex per plant or spectator with rotation, size and dyes."""
    if mats is None:mats=arr(item['items'],16).reshape(-1,4,4)
    if paints is None:paints=[('variation',arr(item['tint']))]
    pts=conv(mats[:,3,:3]);n=len(pts)
    rs=axes@mats[:,:3,:3].transpose(0,2,1)@axes.T
    dims=np.linalg.norm(rs,axis=1)
    frames=rs/np.maximum(1e-7,dims[:,None,:])
    euler=np.array([Matrix(m).to_euler() for m in frames],dtype='f')
    cloud=bpy.data.meshes.new(item['name']+' • stations')
    cloud.vertices.add(n);put(cloud.vertices,'co',pts)
    for key,vectors in [('orientation',euler),('size',dims),*paints]:
        a=cloud.attributes.new(key,'FLOAT_VECTOR','POINT')
        put(a.data,'vector',vectors)
    cloud.update()
    holder=create(item['name']+' / '+str(n),cloud,layers[layer_id])
    holder['instances']=n
    holder['population']='spectators' if layer_id==3 else 'vegetation'
    graph=bpy.data.node_groups.new('Distribute / '+item['name'],'GeometryNodeTree')
    graph.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    graph.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    first=node(graph,'NodeGroupInput',-575,340)
    last=node(graph,'NodeGroupOutput',418,346)
    source=node(graph,'GeometryNodeObjectInfo',-563,132)
    source.inputs['Object'].default_value=prototype
    inst=node(graph,'GeometryNodeInstanceOnPoints',129,346)
    graph.links.new(first.outputs[0],inst.inputs['Points'])
    graph.links.new(source.outputs['Geometry'],inst.inputs['Instance'])
    for j,field in enumerate(['orientation','size']):
        data=node(graph,'GeometryNodeInputNamedAttribute',-548,-175-177*j)
        data.data_type='FLOAT_VECTOR'
        data.inputs['Name'].default_value=field
        if j:graph.links.new(data.outputs[0],inst.inputs['Scale'])
        else:
            rot=node(graph,'FunctionNodeEulerToRotation',-249,-175)
            graph.links.new(data.outputs[0],rot.inputs['Euler'])
            graph.links.new(rot.outputs[0],inst.inputs['Rotation'])
    graph.links.new(inst.outputs['Instances'],last.inputs['Geometry'])
    holder.modifiers.new('Distribution','NODES').node_group=graph
    return holder
groups={};total=[0,0]
uniforms={}
def audience():
    for j,batch in enumerate(uniforms.values()):
        label=batch[0]['name']+' / '+str(j+1)
        g=meta['geometry'][str(batch[0]['geom'])]
        pos=arr(g['position'])
        idx=arr(g['tri'],3,'<u4')
        mask=arr(g['color'])*(.48+.52*smooth(0,1.28,pos[:,1]))[:,None]
        mesh=polydata(label,conv(pos),idx,conv(arr(g['normal'])),mask,arr(g['uv'],2)[idx])
        mesh.materials.append(finish(batch[0],True))
        proto=create('Source / '+label,mesh,layers[-1])
        fields=[]
        for name,role in [('jersey','shirts'),('complexion','skin'),('denim','jeans')]:
            fields.append((name,np.concatenate([arr(meta['geometry'][str(q['geom'])][role]) for q in batch])))
        transforms=[]
        for q in batch:
            xform=arr(q['items'],16).reshape(-1,4,4)
            xform=xform@np.array(q['transform'],'f').reshape((4,4))
            transforms.append(xform)
        distribute({'name':label},proto,np.concatenate(transforms),fields,3)
        total[0]+=len(pos);total[1]+=len(idx)

def build(item):
    g=meta['geometry'][str(item['geom'])]
    verts=arr(g['position']);norm=arr(g['normal']);colors=arr(g['color']);tc=arr(g['uv'],2)
    idx=arr(g['tri'],3,'<u4')
    if idx is None:idx=np.arange(len(verts),dtype='i').reshape(-1,3)
    name=item['name'];n=item['n']
    veg=item['type']=='Nature'
    model=np.eye(4,dtype='f') if veg else np.asarray(item['transform'],'f').reshape(4,4).T
    N=len(verts)
    if n and not veg:
        # All parts in a batch keep their local transforms relative to the
        # site pivot. Spectators have independent skin, denim and jersey dye.
        mats=arr(item['items'],16).reshape(n,4,4)
        if item['mat']=='Uniforms':
            uniforms.setdefault((name,verts.tobytes()),[]).append(item)
            return
        elif item['tint']:
            dye=arr(item['tint'])[:,None,:]
            if colors is None:colors=np.broadcast_to(dye,(n,N,3)).reshape(-1,3)
            else:colors=(dye*colors[None,:,:]).reshape(-1,3)
        elif colors is not None:colors=np.tile(colors,(n,1))
        rs=mats[:,:3,:3]
        if norm is not None:
            projected=norm[None,:,:]@np.linalg.inv(rs).transpose(0,2,1)
            normalSize=np.linalg.norm(projected,axis=2)
            norm=(projected/np.maximum(1e-7,normalSize[:,:,None])).reshape(-1,3)
        vertices=verts[None,:,:]@rs+mats[:,None,3,:3]
        if 'Bandeiras' in name or (n==14 and N==102):
            # Mid-gust flag shapes, matching the pole-fixed edge of the shader.
            u=tc[:,0]
            waves=-8.5*u[None,:]+mats[:,3,2,None]*1.28
            flutter=u[None,:]*(.22*np.sin(waves)+.07*np.sin(waves*1.85+tc[None,:,1]*4))
            sag=u[None,:]*(.13*np.cos(waves*.91)-.1)
            vertices+=flutter[:,:,None]*rs[:,None,2]+sag[:,:,None]*rs[:,None,1]
        verts=vertices.reshape(-1,3)
        idx=(idx[None,:,:]+(np.arange(n,dtype='i')*N)[:,None,None]).reshape(-1,3)
        if tc is not None:tc=np.tile(tc,(n,1))
    if item['type']=='Earth':
        bounds=np.asarray(meta['terrainBounds'],'f')
        tc=(verts[:,[0,2]]-bounds[:2])/bounds[2:]
        colors=None
    if name.startswith('Serra / ridge'):
        tc=np.stack((.023*verts[:,0]+.019*verts[:,2],verts[:,1]*.041+.0076*verts[:,0]),axis=1)
        # In-game the escarpment shader mixes bare stone with forest
        # according to slope, altitude and drainage. Bake this low frequency
        # variation per vertex and keep the rock grain at texture resolution.
        x,y,z=verts.T
        u=np.cos(.0081*x+.067*y)+np.sin(.0139*z-.021*x)
        v=np.sin(.056*x+.027*z+.67*u)*np.cos(.025*y-.014*x+u)
        abrasion=(1.-np.abs(norm[:,1])) if norm is not None else .21
        mix=np.clip((abrasion-.15)*1.86+.08*u+.0021*y+.32*v,0.,1.)
        mix=(mix*mix*(3.-2.*mix))[:,None]
        shade=np.clip(.91+.12*u+.25*v+.13*np.cos(.037*z+.022*x-.024*y),.48,1.16)
        colors=np.asarray(((1.-mix)*np.array([.33,.558,.45])+mix*np.array([.84,.657,.818]))*shade[:,None],dtype='f')
        norm=None
    uv=tc[idx] if tc is not None else None
    grain=None
    if name.startswith('Race surface'):
        d,s=uv[:,:,0],uv[:,:,1]
        row=np.floor(s.mean(1)/meta['trackLength']*6)[:,None]
        uv=np.stack(((row+(d+6.6)/23)/6,s*(6/meta['trackLength'])-row),axis=2)
        grain=np.stack((d*.237+.47,-s*.238+.828),axis=2)
    if item['type']=='Earth':grain=verts[:,[0,2]][idx]*.448
    if name.startswith('Capela') and norm is None:report('Generated normals for',name)
    if name.startswith('Veleiro') and 'Sunlit' in name:norm=None
    # The vertex attribute contains procedural colour in linear space.
    if not (np.all(np.isfinite(verts)) and idx.max()<len(verts)):raise ValueError(name)
    pts=conv(verts)
    mesh=polydata(name,pts,idx,conv(norm) if norm is not None else None,colors,uv,grain)
    mesh.materials.append(finish(item,colors is not None))
    if veg and (meta['mats'][item['mat']]['decal'] or '').startswith(('bark','heartwood')):
        p=pts
        spots=.501+.162*np.sin(p[:,0]*154.+p[:,1]*92.)+.197*np.cos(p[:,2]*103.-p[:,0]*72.)
        intensity=(1.-smooth(.021,.168,p[:,2]))*spots
        mask=mesh.attributes.new('rind','FLOAT','POINT')
        put(mask.data,'value',intensity)
    if veg and 'crown' in item:
        # One prototype and one distribution point per tree. Bark and foliage
        # remain independent materials on the same editable mesh.
        mesh.materials.append(finish(dict(item,mat=item['crown']),True))
        split=item['split']
        assert 0<split<len(idx)
        put(mesh.polygons,'material_index',np.arange(len(idx))>=split,'i')
        mesh['bark_triangles']=split
        mesh['foliage_triangles']=len(idx)-split
    total[0]+=len(verts)
    total[1]+=len(idx)
    if veg:
        prototype=create('Source / '+name,mesh,layers[-1])
        return distribute(item,prototype)
    tier=layer(item)
    obj=create(name,mesh,layers[tier])
    dest=np.eye(4,dtype='f')
    dest[:3,:3]=axes@model[:3,:3]@axes.T
    dest[:3,3]=conv(model[:3,3])
    if item['type']=='Districts' and item['parentName'] and item['parentName']!='Vale Dourado / roadside':
        tag=item['parentName']
        if tag not in groups:
            pivot=groups[tag]=create(tag,None,layers[tier])
            pivot.empty_display_type='PLAIN_AXES';pivot.empty_display_size=.56
            pivot.matrix_world=Matrix(dest)
        parent=groups[tag]
        obj.parent=parent
        obj.matrix_basis=parent.matrix_world.inverted()@Matrix(dest)
    else:obj.matrix_world=Matrix(dest)
    return obj
report('Preparing',len(meta['objects']),'batches')
for j,item in enumerate(meta['objects']):
    if j%100==0:report(j,item['name'],*total)
    build(item)
audience()
# Share actual W11 mesh datablocks and packed rubber maps with the spares.
# Each stand has an editable transform. Brake components stay with the car.
stands=collection('Box 12  •  Spare wheels',layers[2])
for q in meta['staged']:
    spin=bpy.data.objects['Spin'+q['tag']]
    stand=create('Box 12 / '+q['tag']+' spare',None,stands)
    stand.location=xyz((q['x'],q['y'],q['z']))
    stand.empty_display_type='PLAIN_AXES';stand.empty_display_size=.12
    for part in spin.children:
        if part.type!='MESH' or stays_on_axle(part.name):continue
        copy=create('Spare '+q['tag']+' / '+part.name,part.data,stands)
        copy.parent=stand
        copy.matrix_basis=part.matrix_local.copy()
report('Built editable course meshes',*total)
# Closed path from the exact same banked centreline used by the game.
curve=bpy.data.curves.new('Lap / centreline','CURVE')
curve.dimensions='3D'
guide=create('Circuit  •  %.3f m'%meta['trackLength'],curve,cameras)
guide.hide_render=True;guide.show_in_front=True
spline=curve.splines.new('POLY')
spline.points.add(meta['stationCount']-1)
knots=np.ones((meta['stationCount'],4),'f')
knots[:,:3]=conv(np.array(meta['path'],'f'))
put(spline.points,'co',knots)
spline.use_cyclic_u=True
curve.path_duration=3600
guide['distance_m']=meta['trackLength']
guide['direction']='From grid in +Y towards the mountain'
service=bpy.data.curves.new('Box 12 / service line','CURVE')
service.dimensions='3D'
route=create('Pit lane • Box 12',service,cameras)
route.hide_render=True;route.show_in_front=True
stops=service.splines.new('POLY')
stops.points.add(len(meta['servicePath'])-1)
route_data=np.ones((len(stops.points),4),'f')
route_data[:,:3]=conv(np.array(meta['servicePath'],'f'))
put(stops.points,'co',route_data)
route['box']=12;route['limit_kmh']=round(3.6*meta['box']['limit'])
route['station_m']=meta['box']['stop']
route['service_seconds']=meta['box']['seconds']
scene['course_length_m']=meta['trackLength']
scene['tree_count']=meta['wood']
scene['verge_groups']=meta['plants']
scene['rock_groups']=meta['rocks']
for tag in ['ferns','stumps','tufts','litter']:scene[tag]=meta[tag]
scene['spectators']=sum(q['n'] for q in meta['objects'] if q['mat']=='Uniforms')
scene['triangles_without_instances_or_car']=total[1]
# Late afternoon light, sky and a water surface shaded entirely in world coordinates.
scene.world=bpy.data.worlds.new('Vale / low afternoon sky')
w=scene.world;w.use_nodes=True;t=w.node_tree
sky=node(t,'ShaderNodeTexEnvironment',-586,245,'Baked log-radiance sky')
sky.image=image('dome');sky.interpolation='Linear'
bg=t.nodes.get('Background');bg.inputs['Strength'].default_value=.901
t.links.new(sky.outputs[0],bg.inputs[0])
light=bpy.data.lights.new('Sun • late afternoon','SUN')
light.color=(1,.795,.548);light.energy=5.57;light.angle=math.radians(1.69)
sun=create(light.name,light,cameras)
sun.location=xyz((255,310,-160))
sun.rotation_euler=(-xyz(meta['sun'])).to_track_quat('-Z','Y').to_euler()
def lens(name,position,focus,mm):
    data=bpy.data.cameras.new(name)
    data.lens=mm;data.clip_end=6200;data.clip_start=.058
    cam=create(name,data,cameras)
    cam.location=xyz(position);aim=xyz(focus)-cam.location
    data.dof.focus_distance=aim.length
    cam.rotation_euler=aim.to_track_quat('-Z','Y').to_euler()
    return cam
aerial=lens('A • Vale Dourado',(486,1033,753),(346,0,28),32.1)
eye.name='B • W11 driver'
start=lens('C • Starting grid',(-5.03,1.29,15.24),(0,.533,21.95),46)
pit=lens('D • Pit straight',(-5.38,7.13,45.72),(2,2,-13),37)
vila=lens('E • Mountain village',(462,67,-378),(537,39,-488),26)
bridge=lens('F • Lago & Ponte',(350,93,219),(590,52,470),24.6)
tunnel=lens('G • Pedra Branca',(586,16.5,-171),(570,10,-111),43)
# A vertical plan camera covers the actual circuit without horizon distortion.
plan=lens('H • Plan view',(356,1135,-60),(356,0,-60),42)
plan.data.type='ORTHO';plan.data.ortho_scale=1840
plan.rotation_euler=(0,0,0);plan.data.clip_start=1
logistics=lens('I • Parque dos Boxes',(30,17,-97),(42,3,-32),28)
service_view=lens('J • Box 12',(13.99,1.65,-21.62),(18.655,1.23,-33.52),24)
entry_view=lens('K • Entrada dos Boxes',(10.14,1.49,107.81),(10.65,1.66,73.92),35)
for item,caption,exposure in zip(meta['forestCameras'],[
        'L • Bosque da Serra','M • Under the canopy','N • Ferns and roots',
        'O • Fern bank','P • Mossy stump'],(.29,.48,.86,.69,.76),strict=True):
    lens(caption,*item)['meter_ev']=exposure
scene.camera=aerial
scene.render.engine='CYCLES'
scene.cycles.samples=48;scene.cycles.use_denoising=True;scene.cycles.adaptive_threshold=.026
scene.cycles.max_bounces=5;scene.cycles.transparent_max_bounces=48
scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3;scene.cycles.sample_clamp_indirect=7
scene.render.resolution_x=2560;scene.render.resolution_y=1440;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.render.filepath='//previews/ValeDourado.png';scene.render.fps=30
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.052
# Soft aerial perspective in the compositor, with depth available for grading.
scene.view_layers[0].use_pass_z=True
scene.render.use_compositing=True
tree=bpy.data.node_groups.new('Vale / atmospheric perspective','CompositorNodeTree')
tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
scene.compositing_node_group=tree
source=node(tree,'CompositorNodeRLayers',-716,221)
fog=node(tree,'ShaderNodeMapRange',-432,-146)
fog.inputs[1].default_value=43;fog.inputs[2].default_value=3219
fog.inputs[3].default_value=0;fog.inputs[4].default_value=.48;fog.clamp=True
tree.links.new(source.outputs['Depth'],fog.inputs[0])
mix=node(tree,'ShaderNodeMix',-88,215)
mix.data_type='RGBA';mix.blend_type='MIX'
curve=node(tree,'ShaderNodeMath',-255,-138)
curve.operation='POWER';curve.inputs[1].default_value=1.315
tree.links.new(fog.outputs[0],curve.inputs[0])
tree.links.new(curve.outputs[0],mix.inputs[0]);tree.links.new(source.outputs['Image'],mix.inputs[6])
mix.inputs[7].default_value=(.364,.483,.611,1)
last=node(tree,'NodeGroupOutput',259,216)
tree.links.new(mix.outputs[2],last.inputs[0])
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_end=6500;space.clip_start=.06
            space.shading.type='SOLID';space.shading.color_type='TEXTURE'
            space.shading.show_cavity=False
            space.overlay.show_overlays=False
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=10
            space.region_3d.view_distance=1100
            space.region_3d.view_location=xyz((347,0,-34))
            space.region_3d.view_rotation=aerial.rotation_euler.to_quaternion()
            space.camera=aerial
bpy.context.view_layer.update()
guide.hide_set(True);route.hide_set(True)
for c in cameras.objects:
    if c.type in ('CAMERA','LIGHT'):c.hide_set(True)
for obj in bpy.context.selected_objects:obj.select_set(False)
driver.select_set(True);bpy.context.view_layer.objects.active=driver
report('Scene',len(scene.objects),'objects,',len(images),'additional images')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
report('Saved',dst,dst.stat().st_size)
