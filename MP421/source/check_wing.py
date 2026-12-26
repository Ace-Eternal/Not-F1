"""Blender inspection of the actual closed wing profiles, slots and finishes."""
import bpy,bmesh,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector

scene=bpy.context.scene
objects=bpy.data.objects
def tree(obj):
    m=bmesh.new()
    m.from_mesh(obj.data)
    result=BVHTree.FromBMesh(m)
    if obj.name.startswith(('Front • intermediate','Front • Emirates','Front • dished','Side fence • polished face','Endplate • dive plane','Side fence • middle seal','Mainplane • seat seal','Side fence • flange seal')):
        assert all(e.is_manifold and e.is_contiguous for e in m.edges),obj.name
        assert m.calc_volume(signed=True)>0,obj.name
        vertices=[{v.index for v in face.verts} for face in m.faces]
        intersections=[(a,b) for a,b in result.overlap(result) if a<b and vertices[a].isdisjoint(vertices[b])]
        assert not intersections,(obj.name,intersections[:4])
    m.free()
    return result

def section(obj,x):
    """Intersections of a transverse station with the exported edges."""
    verts=obj.data.vertices
    points=[]
    for edge in obj.data.edges:
        a,b=[verts[i].co for i in edge.vertices]
        if min(a.x,b.x)<=x<max(a.x,b.x):
            p=a.lerp(b,(x-a.x)/(b.x-a.x))
            points.append((-p.y,p.z))
    assert len(points)>18,(obj.name,x)
    return min(points),max(points)

main=objects['Front • dished nickel mainplane']
middle=objects['Front • intermediate flap']
base=tree(main);mid=tree(middle)
assert not base.overlap(mid)
parts=lambda kind:[o for o in objects if o.name.startswith(kind)]
fences=parts('Side fence • polished face')
assert len(fences)==2
boards={obj.name[-1]:tree(obj) for obj in fences}
left,right=[objects['Side fence • polished face '+side] for side in ('L','R')]
assert len(left.data.vertices)==len(right.data.vertices)
for a,b in zip(left.data.vertices,right.data.vertices):
    assert (a.co-Vector((-b.co.x,b.co.y,b.co.z))).length<1.e-6
print('Two closed reflective fences, mirrored positions, no self-intersections')
for obj in fences:
    assert [m.name for m in obj.data.materials]==['WingMirror','Markings']
    m=obj.data.materials[0]
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    assert bs.inputs['Metallic'].default_value>.98
    assert bs.inputs['Roughness'].default_value<.09
    assert not bs.inputs['Base Color'].is_linked
    col=bs.inputs['Base Color'].default_value
    assert min(col[:3])>.8 and max(col[:3])-min(col[:3])<.08
    # The Mobil print is confined to the exterior of the lower saddle.
    sign=1 if obj.name.endswith('R') else -1
    uv=obj.data.uv_layers.active.data
    for poly in obj.data.polygons:
        if poly.material_index:
            assert poly.normal.x*sign>0 and poly.center.z<.315
        else:
            assert all(uv[i].uv.length<1.e-6 for i in poly.loop_indices)
    side=obj.name[-1]
    panel=boards[side]
    assert not panel.overlap(mid),obj.name
    assert panel.overlap(base),obj.name
    assert panel.overlap(tree(objects['Endplate • dive plane '+side]))
    seal=tree(objects['Side fence • middle seal '+side])
    assert panel.overlap(seal) and mid.overlap(seal),side
    for part in ('Mainplane • seat seal ','Side fence • flange seal '):
        assert panel.overlap(tree(objects[part+side])),(side,part)
    # Ray casts sample the saved mesh, independent of the generator.
    # X stations on a fixed fore/aft plane must not vary with height.
    thickness=[];height=[];width=[]
    for j in range(15):
        z=2.29+.01*j
        xs=[];outer=[]
        for y in (.324,.341,.358,.375,.389):
            a,n,i,_=panel.ray_cast(Vector((0,z,y)),Vector((sign,0,0)))
            b,k,l,_=panel.ray_cast(Vector((sign,z,y)),Vector((-sign,0,0)))
            assert a and b and n.x*sign<-.95 and k.x*sign>.89
            assert abs(n.z)<.0002 and abs(k.z)<.0002,(n,k)
            assert all(obj.data.polygons[f].material_index==0 for f in (i,l))
            xs.append(abs(a.x))
            outer.append(abs(b.x))
            if z<2.39:thickness.append(abs((b-a).dot(n))*1000)
        assert max(xs)-min(xs)<.000003,(side,z,xs)
        assert max(outer)-min(outer)<.000003,(side,z,outer)
        width.append((outer[0]-xs[0])*1000)
        crown=panel.ray_cast(Vector((sign*(xs[0]+outer[0])*.5,z,.55)),Vector((0,0,-1)))[0]
        assert crown and crown.z>.392
        height.append(crown.z)
    assert min(thickness)>10.90 and max(thickness)<11.02
    assert .415<height[0]<.425 and .394<height[-1]<.403
    assert 18<width[-1]<19 and all(a<b for a,b in zip(width[-5:],width[-4:]))
    a=panel.ray_cast(Vector((0,2.445,.351)),Vector((sign,0,0)))[0]
    b=panel.ray_cast(Vector((sign,2.445,.351)),Vector((-sign,0,0)))[0]
    assert .0198<abs(a.x-b.x)<.0201
    print('Upright',side,'75 plumb samples, flat normal thickness %.2f mm, shoulder width %.2f mm'%(
          min(thickness),abs(a.x-b.x)*1000))
    # Follow the curved junction under the printed flap. At each
    # station shoot through the actual side wall and then straight down
    # onto the rolled rim and the outboard end of the intermediate blade.
    exposed=[];overhang=[]
    for j in range(21):
        z=2.394+.005*j
        inner=panel.ray_cast(Vector((0,z,.324)),Vector((sign,0,0)))[0]
        outer=panel.ray_cast(Vector((sign,z,.324)),Vector((-sign,0,0)))[0]
        assert inner and outer
        rim=panel.ray_cast(Vector(((inner.x+outer.x)*.5,z,.6)),Vector((0,0,-1)))[0]
        edge=mid.ray_cast(Vector((inner.x-sign*.006,z,.6)),Vector((0,0,-1)))[0]
        assert rim and edge and .292<edge.z<.327,(side,z,rim,edge)
        exposed.append(1000*(rim.z-edge.z))
        overhang.append(1000*(abs(rim.x)-abs(edge.x)))
    span=max(v.co.x*sign for v in middle.data.vertices)
    assert .531<span<.537,span
    assert min(exposed)>36 and max(exposed)<100,(side,exposed)
    assert min(overhang)>8,(side,overhang)
    print('Middle',side,'tip %.2f mm from centre; 21 stations with %.2f..%.2f mm of exposed chrome'%(
          span*1000,min(exposed),max(exposed)))
both=[]
for sign,side in [(-1,'L'),(1,'R')]:
    upper=objects['Front • Emirates cascade '+side]
    top=tree(upper)
    assert not mid.overlap(top) and not base.overlap(top)
    assert not boards[side].overlap(top)
    # The wall must rise past the trailing tip, exposing a solid silver rim.
    tip=max(v.co.z for v in upper.data.vertices if abs(v.co.x)>.485)
    crown=max(v.co.z for v in objects['Side fence • polished face '+side].data.vertices)
    assert .013<crown-tip<.026,(side,tip,crown)
    print('Plate',side,'above flap tip, %.2f mm'%((crown-tip)*1000))
    assert upper.data.uv_layers.active and upper.data.materials[0].name=='Markings'
    assert 'WingMirror' not in [m.name for m in upper.data.materials]
    supports=[tree(tab) for tab in parts('Flap • gap adjuster')]
    assert sum(bool(t.overlap(top)) and bool(t.overlap(mid)) for t in supports)==1
    # Every station has a fore/aft overlap and two separate optical surfaces.
    slope=[];opening=[];overlap=[];height=[]
    for j in range(43):
        # All 43 stations must span the full chord. At the swept
        # outboard tip the trailing corner ends at |X| = 0.490 m.
        x=sign*(.086+j*.0095)
        (a,h),(b,k)=section(upper,x)
        (z0,y0),(z1,y1)=section(middle,x)
        theta=math.degrees(math.atan2(k-h,b-a))
        assert 19<theta<40,(x,theta)
        assert z0<a<z1<b,(x,z0,a,z1,b)
        for fraction in (.1,.36,.69,.93):
            z=a+(z1-a)*fraction
            p=Vector((x,-z,.8));q=Vector((x,-z,-.1))
            high=top.ray_cast(q,Vector((0,0,1)))[0]
            low=mid.ray_cast(p,Vector((0,0,-1)))[0]
            assert high and low and high.z-low.z>.006,(x,z,high,low)
            opening.append((high.z-low.z)*1000)
        overlap.append((z1-a)*1000)
        slope.append(theta);height.append(k)
    assert height[-1]>height[0]+.12
    closest=min(mid.find_nearest(v.co)[3] for v in upper.data.vertices)
    assert closest>.005
    print('Wing %s, 43 sections: %.2f..%.2f deg down to leading edge, %.2f..%.2f mm fore/aft overlap, %.2f..%.2f mm vertical slot, nearest sample %.2f mm'%(
        side,min(slope),max(slope),min(overlap),max(overlap),min(opening),max(opening),1000*closest),flush=True)
    both.append(slope+opening+overlap)
assert max(abs(a-b) for a,b in zip(*both))<.25
print('Three levels sealed, 344 slot samples clear, silver mirror faces left and right')
