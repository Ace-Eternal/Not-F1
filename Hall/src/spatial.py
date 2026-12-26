"""Export architecture without bevel modifiers, and the exact camera rays used by Cycles."""
from bpy_extras.object_utils import world_to_camera_view
import base64,gzip
import numpy as np
def web(p):
    return [round(x,6) for x in (p.x,p.z,-p.y)]
def spatial():
    header=[]
    stream=bytearray()
    for o in shell.objects:
        m=o.data;mat=m.materials[0].name
        m.calc_loop_triangles()
        coord=np.empty(len(m.vertices)*3,'f')
        m.vertices.foreach_get('co',coord)
        p=coord.reshape(-1,3)[:,[0,2,1]].copy()
        p[:,2]*=-1
        # Remove weldable micro-facets from bevelled type and quantise the shell at 0.1 mm resolution.
        ind=np.empty(len(m.loop_triangles)*3,'i')
        m.loop_triangles.foreach_get('vertices',ind)
        pts=p[ind].reshape((-1,3,3))
        tri=pts[np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)>2e-7]
        q=np.round(tri*10000).astype('<i4')
        header.append([o.name,mat,len(stream),len(q)])
        stream.extend(q.tobytes())
    data=base64.b64encode(gzip.compress(stream,compresslevel=5,mtime=0)).decode('ascii')
    (H/'assets/room.js').write_text('window.__vdExhibit("room","'+data+'");')
    (H/'src/shell.json').write_text(json.dumps(dict(materials=spec,meshes=header),indent=1))
    print('WEB triangles',sum(e[3] for e in header),len(stream),'base64',len(data),flush=True)
    shots={}
    for o in cameras.objects:
        key=o.data.name
        eye=o.matrix_world.translation
        quat=o.matrix_world.to_quaternion()
        view=quat@Vector((0,0,-1))
        up=quat@Vector((0,1,0))
        if key.endswith('_plan'):
            # Long axis across the page, nose to the left.
            c=next(c for c in cars if key.startswith(c['key']+'_'))
            o.rotation_euler=(0,0,radians(c['turn']-c['angle']+90))
            b.context.view_layer.update()
            quat=o.matrix_world.to_quaternion()
            up=quat@Vector((0,1,0));view=quat@Vector((0,0,-1))
        hot=[]
        if '_' not in key:
            for c in cars:
                w,h,d=bounds[c['key']]['span']
                samples=[local(c,x,y,z) for x in (-w/2,w/2) for y in (-d/2,d/2) for z in (0,h*.88)]
                points=[world_to_camera_view(s,o,Vector(pt)) for pt in samples]
                if min(p.z for p in points)<0:continue
                u=[p.x for p in points];v=[1-p.y for p in points]
                if min(u)>1 or max(u)<0 or min(v)>1 or max(v)<0:continue
                hot.append([c['key'],*[round(t,6) for t in (min(u),min(v),max(u),max(v),min(p.z for p in points))]])
            hot.sort(key=lambda entry:-entry[-1])
        shots[key]=dict(eye=web(eye),direction=web(view),up=web(up),lens=round(o.data.lens,4),hot=hot)
    (H/'src/cameras.json').write_text(json.dumps(shots,indent=1))
spatial()
