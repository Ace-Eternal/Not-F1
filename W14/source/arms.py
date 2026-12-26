"""Codex · 2026-12-26。依据 158 号网格的握持点和 162 号转向柱，求解双连杆手臂与前臂旋转。"""
import math
import numpy as np

SHOULDER = np.array([.122, .557, -.409])
ELBOW = np.array([.145, .352, -.585])
WRIST = np.array([.125, .518316535, -.782493854])
RACK = np.array([0., .536816535, -.856493854])
STEP = 5
COUNT = 21
STOPS = np.array([-.7, -.32, .213, .413, .611, .779, .932, 1.037])
norm = np.linalg.norm

def unit(v):
    return v/norm(v)

upper, fore = ELBOW-SHOULDER, WRIST-ELBOW
L, M = norm(upper), norm(fore)
axis = fore / (M*M)

def solve(angle):
    sa, ca = math.sin(angle), math.cos(angle)
    wheel = np.array([[ca, sa, 0.], [-sa, ca, 0.], [0., 0., 1.]])
    wrist = RACK + wheel @ (WRIST-RACK)
    ray = wrist - SHOULDER
    d = norm(ray)
    n = ray/d
    a = (L*L-M*M+d*d)/(2*d)
    radius = math.sqrt(L*L-a*a)
    centre = SHOULDER+n*a
    outward = unit(np.array([1., 0., 0.])-n*n[0])
    down = np.cross(n, outward)
    f = (ELBOW[0]+.012*(1-ca)-centre[0])/(radius*outward[0])
    if f > .46:
        f = .46+.393*math.tanh((f-.46)/.393)
    elbow = centre + radius*(f*outward+math.sqrt(1-f*f)*down)
    assert abs(norm(elbow-SHOULDER)-L)<1e-9 and abs(norm(wrist-elbow)-M)<1e-9
    return wheel, wrist, elbow

def skew(v):
    x,y,z=v
    return np.array([[0.,-z,y],[z,0.,-x],[-y,x,0.]])

def shortest(a,b):
    a,b=unit(a),unit(b)
    cross=skew(np.cross(a,b))
    return np.eye(3)+cross+cross@cross/(1+np.dot(a,b))

def rotate(v, angle):
    cross=skew(v)
    return np.eye(3)+math.sin(angle)*cross+(1-math.cos(angle))*(cross@cross)

def pose(angle):
    wheel, wrist, elbow = solve(angle)
    bicep=shortest(upper, elbow-SHOULDER)
    swing=shortest(fore, wrist-elbow)
    r=swing.T@wheel
    imag=np.array([r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1]])
    twist=2*math.atan2(np.dot(unit(fore),imag),1+np.trace(r))
    def bone(rot,p,q):
        return np.column_stack((rot, q-rot@p))
    rig=[bone(np.eye(3),SHOULDER,SHOULDER),bone(bicep,ELBOW,elbow)]
    for fraction in [.072,.325,.605,.841,.981]:
        joint=swing@rotate(unit(fore),twist*fraction)
        rig.append(bone(joint,ELBOW,elbow))
    rig.append(bone(wheel,WRIST,wrist))
    return np.array(rig)

def poses():
    return np.array([pose(math.radians(STEP*i)) for i in range(-COUNT,COUNT+1)])

def binding(points):
    # 沿肘到腕的纵向插值，同一参数表会被 WebGL 读取。
    t=np.clip((-points[:,2]-.585)/.058,0.,1.)
    u=(points-ELBOW)@axis
    edge=(-points[:,2]-.585)/.255
    value=edge+(u-edge)*t*t*(3.-2.*t)
    i=np.clip(np.searchsorted(STOPS,value,side='right')-1,0,len(STOPS)-2)
    a=np.clip((value-STOPS[i])/(STOPS[i+1]-STOPS[i]),0.,1.)
    a=a+.73*(a*a*(3.-2.*a)-a)
    return i,a

def payload():
    return dict(step=STEP, count=COUNT, bones=STOPS.tolist(), axis=axis.tolist(),
                poses=np.round(poses().reshape(COUNT*2+1,-1),8).tolist())

def install(objects,side,drive):
    table=poses()
    step=math.radians(STEP)
    for obj in objects:
        count=len(obj.data.vertices)
        raw=np.empty((count,3),'f')
        obj.data.vertices.foreach_get('co',raw.ravel())
        points=raw[:,[0,2,1]]*[side,1,-1]
        i,w=binding(points)
        coord=np.column_stack((points,np.ones(count)))
        obj.shape_key_add(name='Rest')
        for j in range(-COUNT,COUNT+1):
            if j==0:continue
            mats=table[j+COUNT]
            a=mats[i]
            mix=a+(mats[i+1]-a)*w[:,None,None]
            posed=np.einsum('vij,vj->vi',mix,coord)
            blender=(posed[:,[0,2,1]]*[side,-1,1]).astype('f')
            shape=obj.shape_key_add(name=f'Elbow {j*STEP:+04d}°',from_mix=False)
            shape.data.foreach_set('co',np.ascontiguousarray(blender).ravel())
            phase=f'({side}*1.4*atan(6.57*a*pi/180)/{step:.12f})'
            expr=f'max(0,1-abs({phase}-({j})))'
            drive(shape,'value',-1,expr,a='Steer')
