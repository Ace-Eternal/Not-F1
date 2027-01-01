"""2026-12-26 · Codex。统一曲面贴花、底模区域复用、活动总成和薄壁件。"""
ATLAS=json.loads((TEX/'layout.json').read_text(encoding='utf8'))
MODEL=dict(hinges={},parts=[],wheels={},wheelbase=RZ-FZ,axis="X right, Y up, -Z forward")
def tile(key,u,v):
    x,y,w,h=ATLAS[key]
    return (x+.5+(w-1)*u)/4096,1-(y+.5+(h-1)*(1-v))/4096

def stamp(key,fn,aim,nu=24,nv=10,label='',flip_x=False,flip_y=False):
    o=grid(('Ink  /  '+key+'    '+label).strip(),'Transfer',nu,nv,fn,
           lambda p,u,v:tile(key,1-u if flip_x else u,1-v if flip_y else v),aim=aim)
    o.visible_shadow=False
    o['Transfer']=key
    return o

def plate(key,center,width,height,across=(1,0,0),up=(0,1,0),label=''):
    x=V(across);y=V(up)
    return stamp(key,lambda u,v:V(center)+x*((u-.5)*width)+y*((v-.5)*height),x.cross(y),1,1,label)

def bolt(p,axis=(0,1,0),r=.0037,mat='Steel',label='Flush fastener'):
    a=V(axis).normalized()
    rod(label+' • seat','Black',V(p)-a*r*.29,V(p)+a*r*.091,r*1.14,steps(18,12,8))
    rod(label+' • cap',mat,V(p)+a*r*.09,V(p)+a*r*.174,r,steps(18,12,8))
    rod(label+' • recess','Duct',V(p)+a*r*.17,V(p)+a*r*.19,r*.49,6)

def original(i,title,mat,idx=None,fn=None,uv=None,keep=False,select=None):
    with np.load(ROOT/f'work/parts/{i:03d}.npz') as data:
        mask=np.isin(data['index'],idx) if idx is not None else slice(None)
        f=data['faces'][mask]
        if select is not None:f=f[select(data['xyz'][f])]
        ids,faces=np.unique(f,return_inverse=True)
        pts=data['xyz'][ids]
        if fn:pts=fn(pts.copy())
        coords=data['uv'][ids].tolist()
        if uv:coords=[uv(p,0,0) for p in pts]
        obj=mesh(title,mat,pts.tolist(),faces.reshape(-1,3).tolist(),coords)
        if keep and i in (0,5):
            # 原件腰带和钢扣的个别窄边跨越了折角。只在背离面的三角形重建分裂法线，
            # 其他面沿用原有高模方向，肩部内收区按局部剪切的逆转置校正。
            pos=pts.astype(np.float64)
            norm=data['norm'][ids].astype(np.float64)
            t=np.clip((pos[:,2]+.159)/.101,0,1)
            norm[:,2]+=norm[:,0]*np.sign(pos[:,0])*(.120/.101)*t*(1-t)
            norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-15)
            corners=faces.reshape(-1,3)
            a,b,c=pos[corners].transpose(1,0,2)
            normal=np.cross(b-a,c-a)
            normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-15)
            split=norm[corners]
            bad=np.sum(split.mean(axis=1)*normal,axis=1)<.015
            split[bad]=normal[bad,None,:]
            obj.data.normals_split_custom_set([convert(p) for p in split.reshape(-1,3)])
        elif keep or fn is None:
            obj.data.normals_split_custom_set_from_vertices([convert(p) for p in data['norm'][ids]])
        obj['FW48 mesh']=i
        MODEL['parts'].append(dict(name=obj.name,source=i,islands=idx,faces=len(f)))
        return obj

def hinge(key,center,axis,degrees,under='Chassis'):
    group(key,center,under)
    MODEL['hinges'][key]=dict(axis=list(V(axis).normalized()),degrees=degrees,pivot=list(center))

for s in sides:
    for ft in (True,False):
        tag=('F' if ft else 'R')+side(s)
        center=(s*(FX if ft else RX),RAD+.00029,FZ if ft else RZ)
        group('King'+tag,center,'Chassis')
        group('Incline'+tag,center,'King'+tag)
        group('Spin'+tag,center,'Incline'+tag)
        group('Carrier'+tag,center,'Spin'+tag)
        MODEL['wheels'][tag]=list(center)

def point(x,y,z):return V((x,y,z))
def sine01(t):return .5-.5*cos(pi*t)
def edge(name,mat,fn,d,n=24,r=8):
    return pipe(name,mat,[fn(i/n) for i in range(n+1)],d,r)
def crease(fn,n=36,r=.00121):
    return edge('Panel split','Shadow',fn,r,n,7)
def surf(name,mat,nu,nv,fn,aim,axis=0,scale=8.22,smooth=True):
    uv=planeUV(axis,scale) if mat in ('Carbon','Dry carbon','Twill','Microfibre') else None
    return grid(name,mat,nu,nv,fn,uv,aim=aim,smooth=smooth)
def air_thickness(t,r):
    t=sat(t)
    return max(.00052,(.2969*sqrt(t)-.126*t-.3516*t*t+.2843*t**3-.1036*t**4)*8.32*r)

def aero_arm(name,p0,p1,chord,thick,mat='Carbon',skew=.0,up=(0,1,0)):
    a,b=V(p0),V(p1)
    t=(b-a).normalized()
    h=t.cross(V(up)).normalized()
    if h.z<0:h=-h
    y=h.cross(t).normalized()
    if y.y<0:y=-y
    def arm(u,v):
        theta=tau*v
        f=.5-.5*cos(theta)
        r=lerp(1,.77,u)
        return a.lerp(b,u)+h*(r*(f-.43)*chord)+y*(r*(copysign(air_thickness(f,thick),sin(theta))+skew*(f-.43)))
    obj=grid(name,mat,steps(12,8,4),steps(28,18,12),arm,lambda p,u,v:((a-b).length*u*8.22,v*chord*16.44),aim=h)
    return obj
def stitched(name,mat,fn,n,r):
    for j in range(n):
        rod(name,mat,fn((j+.08)/n),fn((j+.68)/n),r,5)
