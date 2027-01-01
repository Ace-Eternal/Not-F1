"""Codex 2026-12-26 · 局部碰撞扫描，三角形对计数包含铰链和固定点。"""
import bpy, math
import sys
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter
car=bpy.data.objects['AMR26']
def geometry(objects,clip=lambda p:True):
    v=[];t=[];tag=[]
    for o in objects:
        if o.type!='MESH':continue
        a=[o.matrix_world@p.co for p in o.data.vertices]
        inside=[clip(x) for x in a]
        for f in o.data.polygons:
            if any(inside[i] for i in f.vertices):
                t.append(tuple(i+len(v) for i in f.vertices))
                tag.append(o.name)
        v.extend(a)
    return v,t,tag
for name in ['front_flap','drs_flap']:
    front=name=='front_flap'
    axis=bpy.data.objects[name].location
    clip=(lambda p:p.y<-1.93 and p.z<.34 and abs(p.x)<.57) if front else (lambda p:p.y>2.24 and p.z>.78)
    v,t,tags=geometry([o for o in bpy.data.objects['body'].children_recursive if o.get('source_index') in (1,2,3,7,8)],clip)
    static=BVHTree.FromPolygons(v,t)
    a,b,c=geometry([o for o in bpy.data.objects[name].children_recursive if o.get('source_index') in (1,2,3,7,8)])
    if 'search' in sys.argv:
        if front:
            for dy in [0,.02,.035,.045,.05,.055,.06,.065,.07,.075,.08]:
                hits=[]
                p=axis+Vector((0,dy,0))
                for angle in [.04,.07,.09,.11,.13,.15,.17,.18]:
                    rot=Matrix.Rotation(-angle,3,'X')
                    x=[p+rot@(e-p) for e in a]
                    hits.append(sum(tags[i].endswith('carbon1') for i,j in static.overlap(BVHTree.FromPolygons(x,b))))
                print('front',dy,hits)
        else:
            for edge in [.572,.566,.56,.55,.545,.539,.533]:
                hits=[]
                for angle in [0,.06,.12,.18,.25]:
                    rot=Matrix.Rotation(-angle,3,'X')
                    x=[axis+rot@(Vector((math.copysign(min(abs(e.x),.525+max(0,abs(e.x)-.525)*(edge-.525)/.047),e.x),e.y,e.z))-axis) for e in a]
                    hits.append(sum(tags[i].endswith('carbon2') for i,j in static.overlap(BVHTree.FromPolygons(x,b))))
                print('rear',edge,hits)
        continue
    for dy in ([-.055,0,.04,.08,.12,.16,.205] if front else [-.08,-.04,0,.02,.04]):
        p=axis+Vector((0,dy,0))
        for factor in ([0,.25,.5,.75,1] if dy==0 else [.5,1]):
            rot=Matrix.Rotation((-.15 if front else -.25)*factor,3,'X')
            x=[p+rot@(e-p) for e in a]
            pairs=static.overlap(BVHTree.FromPolygons(x,b))
            if factor==1:
                for material in ('carbon1','carbon2','detail'):
                    points=[x[k] for i,j in pairs if tags[i].endswith(material) for k in b[j]]
                    if not points:continue
                    print('zone',dy,material,len(points)//3,[(round(min(abs(p[u]) for p in points),3),round(max(abs(p[u]) for p in points),3)) for u in range(3)])
            summary=Counter((tags[i].split('_')[-1],c[j].split('_')[-1]) for i,j in pairs)
            print(name,dy,factor,len(pairs),summary.most_common(4) if dy==0 else '')
left=bpy.data.objects['wheel_fl']
v,t,tags=geometry(bpy.data.objects['body'].children_recursive,lambda p:p.y<-.87 and p.x>.25)
fixed=BVHTree.FromPolygons(v,t)
for deg in [-17.,-8.,0.,8.,17.]:
    car['Steer']=deg
    car.update_tag()
    bpy.context.view_layer.update()
    a,b,c=geometry([o for o in left.children_recursive if o.get('source_index') in (12,13,14)])
    pairs=fixed.overlap(BVHTree.FromPolygons(a,b))
    print('FL',deg,len(pairs),Counter(tags[i] for i,j in pairs).most_common(5))
    a,b,c=geometry(bpy.data.objects['steering_wheel'].children_recursive)
    if deg==-17.:
        v,t,tags=geometry(bpy.data.objects['body'].children_recursive,lambda p:-.56<p.y<-.3 and .42<p.z<.85 and abs(p.x)<.21)
        cockpit=BVHTree.FromPolygons(v,t)
    pairs=cockpit.overlap(BVHTree.FromPolygons(a,b))
    print('SW',deg,len(pairs),Counter(tags[i] for i,j in pairs).most_common(6),flush=True)
