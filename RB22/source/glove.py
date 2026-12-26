"""Sculpt two closed glove shells in grip coordinates, in millimetres.
X increases outwards from the centre of the rim. Y is up, Z towards the
helmet. The interior is relieved against the actual changing grip section.
"""
import numpy as np
from functools import lru_cache

def smooth_min(x,y,k):
    t=np.maximum(k-np.abs(x-y),0)
    return np.minimum(x,y)-.25*t*t/k

def smooth_max(x,y,k):
    return -smooth_min(-x,-y,k)

def sections(field,start,step):
    # Surface nets. Each boundary cell gets one shared vertex at the
    # mean of its signed edge crossings. Faces span the original grid edges.
    shape=np.array(field.shape)-1
    loc=np.zeros((*shape,3),'f')
    count=np.zeros(shape,'i')
    faces=[]
    for k in range(3):
        di=np.eye(3,dtype=int)[k]
        a,b=np.roll(np.eye(3,dtype=int),-k,axis=0)[1:]
        x=field[tuple(slice(0,None if j==0 else -1) for j in di)]
        y=field[tuple(slice(j,None) for j in di)]
        key=np.nonzero((x<0)!=(y<0))
        edges=np.array(key).T
        t=x[key]/(x[key]-y[key])
        where=edges+di[None,:]*t[:,None]
        q=np.stack([edges,edges-a,edges-a-b,edges-b],axis=1)
        assert q.min()>=0 and (q<shape).all()
        flip=x[key]>0
        q[flip]=q[flip,::-1,:]
        faces.append(q)
        for offset in (0,a,a+b,b):
            ix=tuple((edges-offset).T)
            loc[ix]+=where
            count[ix]+=1
    cells=np.nonzero(count)
    p=loc[cells]/count[cells][:,None]
    numbers=np.full(shape,-1,'i')
    numbers[cells]=np.arange(len(p))
    f=numbers[tuple(np.concatenate(faces).transpose(2,0,1))]
    assert f.min()>=0
    # Gentle tangential relaxation removes grid bias from folded seams.
    edges=np.concatenate([f[:,[i,(i+1)%4]] for i in range(4)])
    degree=np.bincount(edges[:,0])
    for amount in [.41,-.188,.28]:
        avg=np.column_stack([np.bincount(edges[:,0],weights=col[edges[:,1]]) for col in p.T])/degree[:,None]
        p+=amount*(avg-p)
    return p*step+start,f

# Order matches the multicentre spline of the suede rim in cockpit.py.
RAIL=np.asarray([(102,67,0),(136,53,2),(147,18,10),(142,-45,11),(120,-66,4),(92,-61,2)],'f')
def sample_rail():
    p=np.vstack((RAIL[0],RAIL,RAIL[-1]))
    for i in range(5):
        a,b,c,d=p[i:i+4]
        for t in np.arange(0,1,.25):
            yield .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3)
    yield RAIL[-1]

@lru_cache(maxsize=3)
def sculpt(detail,road=False):
    step=(3.7225,2.29,1.5)[detail] if not road else 2.09
    lower=np.array([74.,-85.,-72.])
    shape=np.ceil(([207,69,125]-lower)/step).astype(int)
    points=np.stack(np.meshgrid(*[np.arange(n,dtype='f')*step+v for v,n in zip(lower,shape)],indexing='ij'))
    x,y,z=points
    def ellipsoid(center,radii,turn=0.):
        xx=x-center[0];yy=y-center[1];zz=z-center[2]
        ca,sa=np.cos(turn),np.sin(turn)
        return (np.sqrt((xx/radii[0])**2+((ca*yy+sa*zz)/radii[1])**2+((ca*zz-sa*yy)/radii[2])**2)-1)*min(radii)
    def sweep(nodes,blend=2.5):
        # Tapered capsules from the metacarpal, through both interphalangeal
        # joints to the head of the fingertip. Only visit their neighbourhood.
        dist=np.full(shape,100.,'f')
        for a,b in zip(nodes,nodes[1:]):
            A=np.array(a[:3],'f');B=np.array(b[:3],'f')
            r=a[3];dr=b[3]-r
            extent=max(a[3],b[3])+12.
            lo=((np.minimum(A,B)-extent-lower)/step).astype(int)
            hi=((np.maximum(A,B)+extent-lower)/step+1).astype(int)
            cut=tuple(slice(max(0,i),min(n,j)) for i,j,n in zip(lo,hi,shape))
            d=B-A
            u,v,w=points[(slice(None),*cut)]-A[:,None,None,None]
            m=np.clip((d[0]*u+d[1]*v+d[2]*w)/np.dot(d,d),0,1)
            gap=np.sqrt((u-d[0]*m)**2+(v-d[1]*m)**2+(w-d[2]*m)**2)-(r+dr*m)
            dist[cut]=np.minimum(dist[cut],gap) if not blend else smooth_min(dist[cut],gap,blend)
        return dist
    wrist=ellipsoid((143,-25,57),(34.7,32,29.6),-1.04)
    palm=ellipsoid((145.75,-4.68,40),(34.7,35.4,21.7),-.338)
    cloth=smooth_min(wrist,palm,10)
    # Dorsal ridges meet the knuckles in a shallow diagonal fan. Place the
    # fingertips behind their respective blades with the index on the shifter.
    digits=[];paths=[]
    for j in range(4):
        center=[32.05,8.72,-13.84,-34.25][j]
        y0=[19.65,2,-16,-27][j]
        h=[1.,.98,.914,.79][j]
        k=[0.,1.84,1.2,-1.74][j]
        profile=[(139,y0,42.9,12.6*h),(154+k,center-2.26,39.34,12.15*h),
                 (168+k,center,32.3,11.31*h),(176+k,center,20,10.79*h),
                 (177.1+k,center-.5,6.6,10.71*h),(172.3+k,center-.9,-6.,10.96*h),
                 (164.5+k,center-1.2,-14.4,9.63*h)]
        if j==0 and not road:
            profile.extend([(158,29.4,-22,9.64),(153.5,26.5,-36.1,9.5),
                            (143.9,24.8,-51.14,9.19),(127.81,22.5,-54.6,8.65)])
        else:
            profile.extend([(151+k,center-1.5,-18.2,10.06*h),
                            (134+2.42*j,center-.96,-17.7,9.32*h),
                            (119+3.93*j,center-.62,-12.18,8.896*h)])
        paths.append(np.asarray(profile)[:,:3]);digit=sweep(profile,1.84)
        # Glove darts taper into the webbing, a thin air channel between
        # adjacent fingers separates their proximal and distal joints.
        channel=np.minimum(0.82,np.maximum((31-z)*.275,-7.2))
        for n,sign in ((j-1,1),(j,-1)):
            if 0<=n<3:
                mid=[20.33,-2.65,-24.07][n]-.86*np.clip((10-z)/20,0,1)
                digit=smooth_max(digit,sign*(y-mid)+channel,2.45)
        digits.append(digit)
    knuckles=np.minimum.reduce(digits)
    cloth=smooth_min(cloth,knuckles,6.4)
    # Thenar pad, webbing and a thumb opposed to the axis of the fingers.
    # A short free tip rests on the inboard thumb shelf, below OT / DRS.
    root=sweep([(130,-15,50,15.62),(122,-2,50,14.72),(116,7,48.82,12.63)],3.72)
    arch_nodes=[(116,7,48.82,12.63),(110,13,46,12.63),(105.3,20.6,42,12.1),
                (105.75,26,37,11.56),(108.5,28,32.48,10.83)]
    if road:
        arch_nodes=[(116,7,48.82,12.63),(110,13,44,12.63),(107.1,20.7,34,12.1),
                    (108.3,27,22,11.56),(114.87,31.8,11.67,10.86)]
    arch=sweep(arch_nodes,2.41)
    # Clear the first web space under the arch of the thumb.
    cleft=118.32+.35*(y-19)+.016*(z-43)**2
    cloth=smooth_max(cloth,np.minimum(np.minimum(cleft-x,129-x),np.minimum(y-13,z-19)),4.26)
    cloth=smooth_min(cloth,root,6.87)
    cloth=smooth_min(cloth,arch,3.2)
    # Transfer the actual curved Alcantara handle into the inside of the
    # glove, and leave clearance for the front of the switch carrier.
    if road:
        # A round steering rim in the classic cars, without thumb wheels.
        rim=np.hypot(np.hypot(x-146+164,y)-164,z-10)-17.37
        cloth=smooth_max(cloth,-rim,2.29)
    else:
        rim=sweep([(*p,17.39) for p in sample_rail()],0)
        cloth=smooth_max(cloth,-rim,2.29)
        # Finger pad conforms to the radiused edge of the shift lever.
        c=np.cos(.127);sn=np.sin(.127)
        a=np.abs((x-106)*c-(z+40)*sn)-33.56
        b=np.abs(y-23)-8.06
        d=np.abs((x-106)*sn+(z+40)*c)-1.06
        blade=(np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2+np.maximum(d,0)**2)
               +np.minimum(np.maximum.reduce([a,b,d]),0)-3.27)
        cloth=smooth_max(cloth,-blade,1.16)
        # Clearance for the three small ribbed thumb adjusters.
        for j in (17,0,-17):
            barrel=np.maximum(np.sqrt((z-17)**2+(y-j)**2)-7.84,np.maximum(x-126.58,110.77-x))
            cloth=smooth_max(cloth,-barrel,2.65)
        cloth=smooth_max(cloth,np.minimum(117-x,np.minimum(43-y,17-z)),1.71)
    # A raised wrist welt meets the recessed part of the hand in the cuff.
    plane=.538*(y+31)-.843*(z-64)
    cloth=smooth_max(cloth,-plane-7.8,3.41)
    paths.append(np.asarray([(130,-15,50),(122,-2,50)]+[q[:3] for q in arch_nodes]))
    points,faces=sections(cloth,lower,step)
    assert len(points)-len(faces)==2
    return folds(points,detail),faces,paths

def folds(points,detail):
    """Bias folds under the index and a compressed saddle at the thumb.
    All offsets taper to zero on the grip, switch and lever contact patches.
    """
    x,y,z=points.T
    def bell(v):
        return np.exp(-np.minimum(np.abs(v),10.)**2)
    dorsal=ease((z-38)/11.)
    outer=ease((x-104)/16.)
    v=.815*y-.579*(z-55)
    roll=v-(20.2+.0067*(x-145)**2-.032*(x-145))
    base=.84*bell((roll-2.7)/2.03)-.96*bell(roll/1.34)+.59*bell((roll+3.14)/2.15)
    width=bell((x-149)/21.7)
    # Changing tension over the metacarpals and the trapezium.
    tendons=.74*bell((x-151-.23*v)/5.2)+.68*bell((x-137-.45*v)/4.32)
    tendon=(tendons-.44)*bell((v-3)/14)
    thumb=x-126.8+.085*y+.025*(y-10)**2
    curve=bell((y-6)/13.1)
    web=curve*(1.18*bell((thumb+3)/2.7)-1.62*bell(thumb/1.7)+.86*bell((thumb-3.2)/2.04))
    lower=v+16.+.263*(x-142)+.0039*(x-144)**2
    hem=(.62*np.sin(.76*lower)+.36*np.sin(.49*lower+.63))*bell(lower/11.)
    tension=.52*np.sin(.842*y-.25*x+np.sin(.22*x+.183*y))*bell((x-167)/8.)*bell((y-2)/19)
    lift=(base*width+tendon+web+hem+tension)*outer*dorsal
    pull=bell((x-108)/9)*bell((y-14.1)/7.35)*ease((z-41)/7)*.48*np.cos(.962*y-.541*x)
    knuckle=bell((x-169)/10.8)*bell((z-38)/5.1)*ease((y-24)/10)*1.47
    h=(lift+pull+knuckle)*(.6,.88,1.)[detail]
    # Compress the heel of the palm under the black gauntlet binding.
    cuff=ease((z-61)/14)*ease((y+35)/19)*2.96
    return points+np.column_stack((.23*h,-.092*h-.864*cuff,h-.506*cuff))


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-8)

def rolled(p,path,guide):
    """Arc length and polar angle in a transported frame on a curled digit."""
    d=np.diff(path,axis=0)
    length=np.linalg.norm(d,axis=1)
    arc=np.r_[0,length.cumsum()]
    basis=unit(d)
    tang=unit(np.vstack((basis[0],basis[:-1]+basis[1:],basis[-1])))
    offset=p[:,None,:]-path[None,:-1,:]
    t=np.clip((offset*basis[None,:,:]).sum(axis=2)/length,0,1)
    deviation=offset-d[None,:,:]*t[:,:,None]
    seg=(deviation**2).sum(axis=2).argmin(1)
    pos=np.arange(len(p)),seg
    # Use bisecting planes across joints so that a row of stitches does
    # not double back at the inside of a bend.
    s0=((p-path[seg])*tang[seg]).sum(1)
    s1=((p-path[seg+1])*tang[seg+1]).sum(1)
    u=np.clip(s0/np.maximum(.01,s0-s1),0,1)
    tangent=unit(tang[seg]*(1-u[:,None])+tang[seg+1]*u[:,None])
    dorsal=unit(np.cross(tangent,guide))
    lateral=np.cross(dorsal,tangent)
    delta=p-(path[seg]+d[seg]*u[:,None])
    a=(lateral*delta).sum(1)
    b=(dorsal*delta).sum(1)
    over=np.where(seg==len(d)-1,np.maximum(0,s1),0)
    return arc[seg]+length[seg]*u+over,np.arctan2(a,b),np.linalg.norm(deviation[pos],axis=1)

@lru_cache(maxsize=3)
def pattern(detail,road=False):
    p,f,paths=sculpt(detail,road)
    x,y,z=p.T
    xx,yy,zz=p[f].mean(axis=1).T
    uv=np.zeros((*f.shape,2))
    fingers=(zz<29.5+8.*np.clip((xx-156)/19,0,1))&((xx>123)|(zz<=3))
    # The continuous dorsal panel wraps both the knuckle and first web
    # space. Only the inside and tip of the thumb use a rolled pattern.
    thumb=(xx<=123)&(zz>3)&(zz<29.5-.163*(yy-18))
    fingers&=~thumb
    underside=(~fingers)&(~thumb)&(zz<38)&(xx<160)&(yy<12)
    back=~(fingers|thumb|underside)
    # Each section of a fabric finger has the same cut, at different
    # scales. Its longitudinal seam stays underneath, facing the grip.
    digit=((yy<20.).astype(int)+(yy<-3.)+(yy<-24.45))
    for k,path in enumerate(paths):
        which=thumb if k==4 else fingers&(digit==k)
        ix=f[which]
        dist,theta,_=rolled(p,path,[-1,0,0] if k==4 else [0,1,0])
        theta=theta[ix]
        cut=(np.ptp(theta,axis=1)>np.pi)[:,None]
        theta=np.minimum(3.47,np.where(cut&(theta<0),theta+2*np.pi,theta))
        if k==4:
            uv[which,:,0]=1276+dist[ix]*(7.4 if road else 9.1)
            uv[which,:,1]=1422-theta*101
        else:
            uv[which,:,0]=46+dist[ix]*7.5*(147/np.linalg.norm(np.diff(path,axis=0),axis=1).sum())
            uv[which,:,1]=1422-theta*101
    uv[underside,:,0]=900+(x[f[underside]]-143)*7.9
    uv[underside,:,1]=1908-y[f[underside]]*2.26
    return uv,back

def unwrap(detail,side,road=False):
    p,f,_=sculpt(detail,road)
    layout,back=pattern(detail,road)
    uv=layout.copy()
    x,y,z=p[f[back]].transpose((2,0,1))
    u=x-143.
    v=.815*y-.579*(z-55)
    depth=.579*y+.815*(z-55)
    # Develop the two sides beyond the plane of the number panel.
    radial=np.clip((np.abs(u)-10)/28,0,1)
    u-=np.sign(u)*radial*.26*depth
    uv[back,:,0]=512+1024*(side>0)+side*u*8.9
    uv[back,:,1]=509-8.9*v
    uv[:,:,0]/=2048
    uv[:,:,1]=1-uv[:,:,1]/2048
    return np.ascontiguousarray(uv[:,::-1] if side<0 else uv,dtype=np.float32)

def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3.-2*t)

def displacements(p,side):
    """Independent finger sets of deltas in positive-outward grip millimetres."""
    x,y,z=p.T
    # The distal phalanx follows the rigid blade. The movement fades out
    # over the middle joint, leaving the other three fingers clamped.
    w=ease((y-18.75)/1.4)*ease((-z-8)/29.7)
    dx=x-81;dz=z+31
    def curl(angle):
        c=np.cos(angle);a=np.sin(angle)
        return np.column_stack(((c-1)*dx-a*dz,np.zeros_like(y),a*dx+(c-1)*dz))*w[:,None]
    lever=curl(.23)
    arc=curl(.115)-.5*lever
    # Left hand braces with the column. The right rolls upwards to press
    # the thumb switch. The ball of the thumb stays against the rim.
    b=ease((134-x)/20)*ease((y+8.5)/34.6)*ease((z-16)/12.3)
    thumb=b[:,None]*(np.array([-2.45,11.2,4.86]) if side>0 else np.array([.94,-2.73,.71]))
    # Lift the flexed pad before it rolls across the edge of the cap.
    lift=np.zeros_like(thumb)
    if side>0:lift[:,2]=2.26*b
    return lever,arc,thumb,lift

def install(objects,side,drive):
    for obj in objects:
        raw=np.empty((len(obj.data.vertices),3),'f')
        obj.data.vertices.foreach_get('co',raw.ravel())
        p=raw[:,[0,2,1]]*[side,1,-1]*1000.
        obj.shape_key_add(name='Grip')
        shift='Upshift' if side>0 else 'Downshift'
        channels=[shift,shift,'Flap' if side>0 else 'Rack pull','Flap']
        for label,channel,delta in zip(('Index • lever','Index • arc','Thumb • switch' if side>0 else 'Thumb • brace','Thumb • arc'),
                                       channels,displacements(p,side)):
            if not np.any(delta):continue
            shape=obj.shape_key_add(name=label,from_mix=False)
            posed=(p+delta)[:,[0,2,1]]*[side,-1,1]*.001
            shape.data.foreach_set('co',np.ascontiguousarray(posed,dtype='f').ravel())
            drive(shape,'value',-1,'4*v*(1-v)' if label.endswith('arc') else 'v',v=channel)

def targets(points,normals,side):
    """Bake the same blend shapes for WebGL, including changes in shading.
    Infer the normal from how each pose transports two local tangent axes.
    Encode only vertices on the moving digits, with one-micron resolution.
    """
    mirror=np.array([side,1,1])
    p=points*mirror*1000
    n=unit(normals*mirror)
    u=unit(np.cross(n,np.where((np.abs(n[:,0])>.85)[:,None],[0,1,0],[1,0,0])))
    v=np.cross(n,u)
    eps=.19
    def along(axis):
        a=displacements(p+axis*eps,side)
        b=displacements(p-axis*eps,side)
        return [(i-j)/(.38) for i,j in zip(a,b)]
    du,dv=along(u),along(v)
    deltas=displacements(p,side)
    assert len(p)<65536
    for pose in range(2):
        i=2*pose
        end=unit(np.cross(u+du[i],v+dv[i]))
        mid=unit(np.cross(u+.5*du[i]+du[i+1],v+.5*dv[i]+dv[i+1]))
        for j,dn in enumerate((end-n,mid-.5*(end+n))):
            change=np.column_stack((1000*deltas[i+j]*mirror,15000*dn*mirror))
            compact=np.rint(change).astype('<i2')
            active=np.nonzero(compact.any(axis=1))[0]
            table=np.column_stack((active.astype('<u2'),compact[active].view('<u2')))
            yield np.ascontiguousarray(table,dtype='<u2').tobytes()
