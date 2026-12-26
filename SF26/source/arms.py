"""Kinematic model of one arm, mirrored across the tub for the opposite arm.
All coordinates in metres, Y up as in the game. Poses are indexed by steering
wheel angle and column travel. No runtime IK add-on or executable .blend scripts.
"""
import math
import numpy as np

SHOULDER = np.array([.118, .618, .014])
ELBOW = np.array([.138, .436, -.179])
WRIST = np.array([.121, .6228, -.3855])
RACK = np.array([0., .6668, -.452])
TRAVEL = np.array([0., 0., 0.])
STEP = 8
COUNT = 15
# Progress along the upper arm/forearm at which the twisting bones take over.
STOPS = np.array([-.7, -.32, .213, .413, .611, .779, .932, 1.037])
norm = np.linalg.norm

def unit(v):
    return v/norm(v)

upper, fore = ELBOW-SHOULDER, WRIST-ELBOW
L, M = norm(upper), norm(fore)
axis = fore / (M*M)

def solve(angle, pull):
    sa, ca = math.sin(angle), math.cos(angle)
    wheel = np.array([[ca, sa, 0.], [-sa, ca, 0.], [0., 0., 1.]])
    wrist = RACK + wheel @ (WRIST-RACK) + TRAVEL*pull
    ray = wrist - SHOULDER
    d = norm(ray)
    n = ray/d
    a = (L*L-M*M+d*d)/(2*d)
    radius = math.sqrt(L*L-a*a)
    centre = SHOULDER+n*a
    outward = unit(np.array([1., 0., 0.])-n*n[0])
    down = np.cross(n, outward)
    # The elbow is on a circle about the shoulder-wrist axis. Bias towards
    # the tub side and roll under smoothly as the wrist crosses the midline.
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

def pose(angle, pull):
    wheel, wrist, elbow = solve(angle,pull)
    bicep=shortest(upper, elbow-SHOULDER)
    swing=shortest(fore, wrist-elbow)
    # Project the residual quaternion onto the long axis of the forearm.
    # The pronation starts at the elbow. The wrist absorbs the final swing.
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
    return np.array([[pose(math.radians(STEP*i),p) for i in range(-COUNT,COUNT+1)] for p in (0,)])

def binding(points):
    # Projection along the neutral forearm is reliable distal to the elbow.
    # Higher up use the longitudinal coordinate so folded cloth stays on the
    # correct side of the elbow. The browser uses the same binding rule.
    t=np.clip((-points[:,2]-.179)/.058,0.,1.)
    u=(points-ELBOW)@axis
    edge=(-points[:,2]-.179)/.255
    value=edge+(u-edge)*t*t*(3.-2.*t)
    i=np.clip(np.searchsorted(STOPS,value,side='right')-1,0,len(STOPS)-2)
    a=np.clip((value-STOPS[i])/(STOPS[i+1]-STOPS[i]),0.,1.)
    # A linear centre avoids plateaus when interpolating the twist.
    a=a+.73*(a*a*(3.-2.*a)-a)
    return i,a

def payload():
    return dict(step=STEP, count=COUNT, bones=STOPS.tolist(), axis=axis.tolist(),
                poses=np.round(poses().reshape(1,COUNT*2+1,len(STOPS)*12),8).tolist())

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
        for p in range(1):
            for j in range(-COUNT,COUNT+1):
                if j==0 and p==0:continue
                mats=table[p,j+COUNT]
                a=mats[i]
                mix=a+(mats[i+1]-a)*w[:,None,None]
                posed=np.einsum('vij,vj->vi',mix,coord)
                blender=(posed[:,[0,2,1]]*[side,-1,1]).astype('f')
                shape=obj.shape_key_add(name=f'Elbow {j*STEP:+04d}°'+(' • DAS' if p else ''),from_mix=False)
                shape.data.foreach_set('co',np.ascontiguousarray(blender).ravel())
                phase=f'({side}*1.4*atan(6.57*a*pi/180)/{step:.12f})'
                expr=f'max(0,1-abs({phase}-({j})))*'+('p' if p else '(1-p)')
                drive(shape,'value',-1,expr,a='Steer',p='Rack pull')
