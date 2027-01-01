# 2026-12-26 Codex。将同步发车信号固定在原桥架背面，车辆通过时不移动灯与支架。
from cine import *
def paint(name,c,r=.42,metal=.15):
    m=b.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal
    return m
def mesh(name,vertices,faces,mat,bevel=0):
    d=b.data.meshes.new(name);d.from_pydata(vertices,[],faces);d.update();d.materials.append(mat)
    o=b.data.objects.new(name,d);b.context.scene.collection.objects.link(o)
    if bevel:
        m=o.modifiers.new('Rounded','BEVEL');m.width=bevel;m.segments=3
    return o
def box(pos,dims,mat,r=0):
    x,y,z=pos;w,d,h=[a/2 for a in dims]
    vv=[(x+i*w,y+j*d,z+k*h) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    ff=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
    return mesh('Signal • bracket',vv,ff,mat,r)
def disks(poses,r,dep,mat,n=48,bevel=0):
    verts=[];faces=[]
    for x,y,z in poses:
        start=len(verts)
        for d in (-1,1):
            for j in range(n):
                a=2*pi*j/n;verts.append((x+r*cos(a),y+d*dep/2,z+r*sin(a)))
        faces.extend([tuple(range(start,start+n)),tuple(reversed(range(start+n,start+2*n)))])
        faces.extend([(start+j,start+n+j,start+n+(j+1)%n,start+(j+1)%n) for j in range(n)])
    return mesh('Signal • optic',verts,faces,mat,bevel)
def tower():
    # 局部复制点阵材质，不改动 Vale Dourado 原件。两个方向的显示面都驱动到同一块表。
    from blocking import tower_reading
    old=b.data.materials['VD / Dot matrix lamps']
    new=old.copy()
    tree=new.node_tree
    tx=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
    src=tx.inputs[0].links[0].from_socket
    mp=tree.nodes.new('ShaderNodeMapping')
    tree.links.new(src,mp.inputs[0]);tree.links.new(mp.outputs[0],tx.inputs[0])
    tx.image=b.data.images.load(str(D/'models/tower.png'))
    tx.image.name='VD / signage-LED.png'
    mp.inputs['Scale'].default_value=(512/6760,832/6720,1.)
    keys=sorted({tower_reading(f) for f in range(-2,1106)})
    offset=mp.inputs['Location']
    for f in range(-2,1106):
        j=keys.index(tower_reading(f))
        offset.default_value=((j%13*520+4)/6760,1-(j//13*840+836)/6720,0.)
        k(offset,'default_value',f)
    panels=[ob for ob in b.context.scene.objects if ob.name.startswith('Cronometragem / display')]
    for ob in panels:
        ob.data.materials[0]=new
    assert len(panels)==2 and all(ob.active_material==new for ob in panels)
    print('TOWER',len(panels),len(keys),tx.image.size[:],flush=True)
    return offset
def gantry():
    iron=paint('Black enamel',(.015,.018,.021),.31,.71)
    trim=paint('Alloy bezel',(.055,.057,.054),.31,.81)
    shield=paint('Clear cover',(.021,.002,.0025),.215,.32)
    box((0,-.257,4.34),(3.385,.25,.864),iron,.031)
    for j in range(5):
        x=(2-j)*.656
        box((x,-.131,4.34),(.557,.17,.814),trim,.018)
        box((x,-.042,4.34),(.532,.017,.784),iron,.009)
        led=paint('LED / '+str(j),(.115,.0016,.0007),.23,.11)
        bs=led.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=(1,.0025,.00074,1)
        level=bs.inputs['Emission Strength'];j0=round((14+j*.75)*fps);end=18*fps
        for fr,w in [(0,0),(j0-1,0),(j0,6.0),(j0+2,4.25),(end-1,4.25),(end,0),(1200,0)]:
            level.default_value=w;k(level,'default_value',fr)
        centers=[(x,0,4.34+k*.193) for k in (-1,1)]
        disks(centers,.181,.087,iron,64,.004)
        disks([(x,.045,z) for x,y,z in centers],.149,.012,trim,56,.003)
        disks([(x,.052,z) for x,y,z in centers],.137,.011,shield,56,.004)
        dots=[]
        for _,_,z in centers:
            box((x,.059,z+.162),(.297,.177,.014),iron,.005)
            for rr,count in [(0,1),(.0325,6),(.065,12),(.0966,18),(.123,24)]:
                for j2 in range(count):
                    a=math.tau*j2/count
                    dots.append((x+rr*cos(a),.059,z+rr*sin(a)))
        disks(dots,.0128,.008,led,10)

