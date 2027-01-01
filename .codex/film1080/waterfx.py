# 2026-12-26 Codex。按赛道横坡、纵坡把水网格和折射水珠铺回赛道，不移动原赛道顶点。
from road import *
from spray import *

def clearwater(label,rough,white=0.):
    mat=b.data.materials.new(label)
    mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    create=tree.nodes.new;link=tree.links.new
    plate=create('ShaderNodeBsdfGlass')
    plate.inputs['Color'].default_value=(.974,.995,1,1)
    plate.inputs['Roughness'].default_value=rough
    plate.inputs['IOR'].default_value=1.333
    output=plate.outputs[0]
    if white:
        foam=create('ShaderNodeBsdfDiffuse');foam.inputs['Color'].default_value=(.87,.943,1,1)
        milk=create('ShaderNodeMixShader');milk.inputs[0].default_value=white
        link(output,milk.inputs[1]);link(foam.outputs[0],milk.inputs[2]);output=milk.outputs[0]
    # 阴影光线以浅水透射近似，防止重叠的微滴在有限反弹数下变成黑点。
    empty=create('ShaderNodeBsdfTransparent')
    empty.inputs[0].default_value=(.981,.995,1,1)
    path=create('ShaderNodeLightPath')
    shadow=create('ShaderNodeMixShader')
    link(path.outputs['Is Shadow Ray'],shadow.inputs[0]);link(output,shadow.inputs[1]);link(empty.outputs[0],shadow.inputs[2])
    link(shadow.outputs[0],create('ShaderNodeOutputMaterial').inputs[0])
    return mat
def bead_model(level):
    # 用 Blender 的球面细分生成一次，所有水珠复用同一份单位网格。
    import bmesh
    mesh=bmesh.new()
    try:
        bmesh.ops.create_icosphere(mesh,subdivisions=level,radius=1.0,calc_uvs=False)
        mesh.verts.index_update()
        unit=np.array([tuple(v.co) for v in mesh.verts],dtype='f4')
        faces=np.array([[v.index for v in f.verts] for f in mesh.faces],dtype='i4')
        return unit,faces
    finally:
        mesh.free()

def mesh_obj(name,mat):
    me=b.data.meshes.new(name)
    me.materials.append(mat)
    o=b.data.objects.new(name,me)
    b.context.scene.collection.objects.link(o)
    o.cycles.use_deform_motion=False
    return o
def geom(o,pair):
    me=o.data
    me.clear_geometry()
    if pair is None:
        o.hide_render=True;return
    v,tri=pair
    if not len(tri):
        o.hide_render=True;return
    o.hide_render=False
    me.vertices.add(len(v))
    me.vertices.foreach_set('co',np.ascontiguousarray(v,'f4').ravel())
    me.loops.add(tri.size)
    me.loops.foreach_set('vertex_index',np.ascontiguousarray(tri,'i4').ravel())
    me.polygons.add(len(tri))
    me.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(len(tri),np.bool_))
    me.update(calc_edges=True)
class Ground:
    def __init__(self,base,x,lo=-5,hi=50):
        self.offset=np.array(at(base,x),dtype=np.float64)
        self.lo=lo
        # 逐 20 厘米取当地切平面，沿长向插值。保持水珠在世界中固定，避免跟着轮胎平移。
        self.grid=np.array([[np.array(at(base+y,x))-self.offset,
            road(base+y)[1]@V((1,0,0)),road(base+y)[1]@V((0,0,1))] for y in np.arange(lo,hi+.2,.2)],np.float32)
    def transform(self,a):
        x,y,z=a.T
        t=np.clip((y-self.lo)*5,0,len(self.grid)-1.001);i=np.floor(t).astype(np.int32)
        u=(t-i).astype('f4')[:,None,None]
        g=self.grid[i]*(1-u)+self.grid[i+1]*u
        return g[:,0]+x[:,None]*g[:,1]+z[:,None]*g[:,2]
    def place(self,o,pair):
        o.location=self.offset
        geom(o,(self.transform(pair[0]),pair[1]) if pair is not None else None)

def contact(vehicle):
    # 车轮在固定于簧下坐标系的笼形上滚过。压扁的是眼下着地的胎面，字样与轮毂仍绕各自的轴转动。
    vehicle.compression=.0066
    for tyre in vehicle.wheels:
        lat=b.data.lattices.new('Deflection')
        lat.points_u=3;lat.points_v=3;lat.points_w=33
        lat.interpolation_type_u='KEY_LINEAR';lat.interpolation_type_v='KEY_LINEAR';lat.interpolation_type_w='KEY_LINEAR'
        obj=b.data.objects.new('Contact patch • '+tyre.name,lat)
        b.context.scene.collection.objects.link(obj);obj.parent=vehicle.base
        coords=np.array([tuple(p.co) for p in lat.points])
        extent=np.ptp(coords,axis=0)
        center=vehicle.compression+.06
        obj.location=(tyre.location.x,tyre.location.y,center)
        obj.scale=tuple(np.array([.49,.83,.192])/extent)
        obj.hide_render=True
        for pt in lat.points:
            loc=pt.co.copy()
            height=center+obj.scale.z*loc.z
            d=vehicle.compression-height
            if height<.155:
                loc.z+=.5*(d+math.sqrt(d*d+.00135**2))/obj.scale.z
                bulge=math.exp(-((height-.036)/.027)**2)
                loc.x*=1.+.033*bulge;loc.y*=1.+.008*bulge
            pt.co_deform=loc
        modifier=tyre.modifiers.new('Tyre flex','LATTICE');modifier.object=obj
        tyre.cycles.use_deform_motion=True

def soak(tyre,rear,detail=False):
    # 胎面随旋转带水。只让过水的右侧两只轮胎逐渐有湿亮反射，绝不改变侧壁字样的颜色。
    for i,mat in enumerate(tyre.data.materials):
        if not mat or mat.name.split('.')[0] not in ['Slick','Sidewall']:continue
        copy=mat.copy();tyre.data.materials[i]=copy
        nt=copy.node_tree;link=nt.links.new
        bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bs:continue
        wet=bs.inputs.get('Coat Weight')
        if not wet:continue
        bs.inputs['Coat Roughness'].default_value=.11 if 'Slick' in mat.name else .152
        bs.inputs['Coat IOR'].default_value=1.333
        coord=nt.nodes.new('ShaderNodeTexCoord')
        tx=nt.nodes.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=76.
        tx.inputs['Detail'].default_value=4.1;tx.inputs['Roughness'].default_value=.675
        link(coord.outputs['Object'],tx.inputs['Vector'])
        bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value=.00043;bump.inputs['Strength'].default_value=.325
        link(tx.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Coat Normal'])
        base=nt.nodes.new('ShaderNodeMapRange')
        base.inputs[1].default_value=.312;base.inputs[2].default_value=.643
        base.inputs[3].default_value=.14;base.inputs[4].default_value=.925 if 'Slick' in mat.name else .427
        link(tx.outputs[0],base.inputs[0])
        fac=nt.nodes.new('ShaderNodeMath');fac.operation='MULTIPLY'
        link(base.outputs[0],fac.inputs[0]);link(fac.outputs[0],wet)
        first=125 if rear else 90
        for fr,value in [(0,.016),(first,.026),(first+7,.37),(first+25,.98),(193,.83),(239,.21)]:
            fr=round(splash_frame(fr)) if detail else fr
            fac.inputs[1].default_value=value;k(fac.inputs[1],'default_value',fr)

class Puddle:
    def __init__(self,quality,detail=False,dense=False):
        self.quality=quality
        self.detail=detail;self.dense=dense
        self.beads=(bead_model(2),bead_model(3)) if dense else None
        self.full=quality not in ('light','draft','pulse')
        self.src=init_spray(self.full)
        self.track=Ground(pool,tire_x)
        self.plates=[mesh_obj('FLIP • '+s,clearwater('Skin • '+s,.028,.043)) for s in ('Front','Rear')]
        self.pearl=mesh_obj('Spray',clearwater('Lenslets',.025,.098))
        self.pool=mesh_obj('Film',clearwater('Surface coat',.063))
        self.skin,indices=puddle()
        self.track.place(self.pool,(self.skin,indices))
    def update(self,render_frame):
        clock=splash_clock if self.detail else float
        frame=clock(render_frame)
        age,k,yy=state(frame)
        surface=self.track.transform(wake(self.skin,yy))
        self.pool.data.vertices.foreach_set('co',np.ascontiguousarray(surface,'f4').ravel())
        self.pool.data.update()
        for i,ob in enumerate(self.plates):
            n=round(k-3.60*i/velocity*960)
            path=D/'fluid/poolC/cache/mesh'/f'fluid_mesh_{min(n,126):04d}.bobj.gz'
            if self.quality=='light' and not path.exists():
                geom(ob,None);continue
            pair=liquid_mesh(frame,bool(i),dense=self.dense)
            self.track.place(ob,pair)
        c,r,v=droplets(age,self.src)
        # 后方离开视锥的水滴无需继续建立折射几何。
        ok=(c[:,1]>min(yy-15,waterside(frame/fps)[0][0]-pool-2.8))
        c=c[ok];r=r[ok];v=v[ok]
        dt=film_time(clock(render_frame+.5)/fps)-film_time(clock(render_frame-.5)/fps)
        if self.dense:
            # 速度与水滴中心均为积水局部坐标，先构造水珠再旋转到真实赛道。
            self.track.place(self.pearl,shapes(c,r,v,dt*spray_shutter(frame),self.beads))
        else:
            self.pearl.location=self.track.offset
            geom(self.pearl,shapes(self.track.transform(c),r,v,dt*spray_shutter(frame)))
        # 在贴地转向期间保留水膜的折射与两道轮辙。
        self.pool.hide_render=False
        print('WATER',frame,'sim',round(k,2),'front',round(yy,3),'rear',round(yy-3.6,3),'drops',len(c),flush=True)

class RainPass:
    def __init__(self,quality):
        # 出弯的第二片积水在赛道左侧。X01 的轴距更短，后胎在前轮之后约三帧到达。
        self.track=Ground(2864.21,-4.1755)
        self.quality=quality
        self.src=np.concatenate([emission(30801+i,i,1,.72,19.) for i in range(2)])
        self.src[self.src[:,0]-self.src[:,2]>2.,0]-=.56
        self.plates=[mesh_obj('Wheel wave '+s,clearwater('Crest '+s,.048,.12)) for s in ('FL','RL','FR','RR')]
        self.pearl=mesh_obj('Backwash',clearwater('Shower',.05,.14))
        self.pool=mesh_obj('Waterline',clearwater('Asphalt film',.078))
        v,tri=puddle()
        v[:,0]=.71-1.48*v[:,0]
        v[:,1]*=1.14-.42*fade(v[:,0],.87,2.09)
        self.track.place(self.pool,(v,tri[:,::-1]))
    def update(self,frame):
        front=mirror(0,frame/fps)[0]+1.55-2864.21
        for i in range(2):
            pair=None if self.quality=='light' else liquid_mesh(frame,bool(i),front+.56*i)
            if pair is None:
                geom(self.plates[i],None);geom(self.plates[i+2],None);continue
            v,tri=pair
            # 胎面间距 1.711 米。右侧积水浅，沿实际湿区边缘衰减。
            rgt=v.copy();rgt[:,0]=1.711+1.07*rgt[:,0]
            rgt[:,2]=-.004+(rgt[:,2]+.004)*fade(rgt[:,1],4.11,2.85)
            self.track.place(self.plates[i+2],(rgt,tri))
            v[:,0]*=-1.18;v[:,2]*=1.33
            self.track.place(self.plates[i],(v,tri[:,::-1]))
        c,r,v=droplets((front+.493)/velocity,self.src)
        near=(c[:,1]<3.92)&(r>.0008)
        other=c[near].copy()
        other[:,0]=1.711+other[:,0]*1.047;other[:,2]*=1.18
        sizes=r[near]*1.23*fade(other[:,1],4.01,2.98)
        speed=v[near].copy()
        c[:,0]*=-1.15;c[:,2]*=1.36;v[:,0]*=-1.15
        self.pearl.location=self.track.offset
        points=self.track.transform(np.concatenate((c,other)))
        geom(self.pearl,shapes(points,np.r_[r*1.24,sizes],np.concatenate((v,speed)),.0069))

