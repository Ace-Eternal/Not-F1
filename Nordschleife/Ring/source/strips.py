"""Orthorectified survey ribbons, with positive d to the driver's right."""
from pathlib import Path
import os,sys,csv,time
import numpy as np,cv2,rasterio
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from route import guide_fn,q0,root,raw,origin,track_length,unit,work,step,guide
from rasterio.windows import Window

strip=work/'strips'
strip.mkdir(exist_ok=True)
rows=int(track_length*4)
columns=360
sd_u=np.arange(rows)*.25+.125
sd_d=(np.arange(columns)+.5)*.1-18.
xy=guide_fn(sd_u)
norm=unit(guide_fn(sd_u,1))[:,::-1]*[1,-1]
def make_samples(path,out):
    with rasterio.Env(GDAL_NUM_THREADS='3',OPJ_NUM_THREADS='2',GDAL_CACHEMAX=160_000_000):
        with rasterio.open(path) as src:
            t=src.transform
            a,b,c,d=src.bounds
            x,y=xy.T+origin[:2,None]
            sel=np.where((x>=a-19)&(x<c+19)&(y>=b-19)&(y<d+19))[0]
            if not len(sel):
                np.savez(out,s=np.array([],int),rgb=np.zeros((0,columns,3),'u1'));return
            pixels=np.zeros((len(sel),columns,3),'u1')
            # Decode a source only once rather than opening it for each normal.
            color=src.read([1,2,3]).transpose(1,2,0).copy()
            for i in range(0,len(sel),2500):
                at=sel[i:i+2500]
                u=xy[at,None,:]+norm[at,None,:]*sd_d[None,:,None]+origin[:2]
                px=(u[:,:,0]-a)/t.a
                py=(u[:,:,1]-d)/t.e
                ok=(px>=0)&(py>=0)&(px<src.width)&(py<src.height)
                vals=cv2.remap(color,np.float32(px-.5),np.float32(py-.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                vals[~ok]=0
                pixels[i:i+len(at)]=vals
            del color
    tmp=out.with_suffix('.part.npz')
    np.savez(tmp,s=sel,rgb=pixels)
    tmp.replace(out)
    print('DOP samples',path.name,len(sel),flush=True)

def dop():
    output=np.zeros((rows,columns,3),'u1')
    for f in sorted(strip.glob('dop*.npz')):
        with np.load(f) as data:
            s,rgb=data['s'],data['rgb']
            output[s]=np.maximum(output[s],rgb)
    return output

def project(pts):
    # Seed each projection with the closest half-metre chord, then solve for
    # station in its tangent frame. Keep unquantized offsets for height fits.
    if not hasattr(project,'tree'):project.tree=cKDTree(guide)
    _,idx=project.tree.query(pts,workers=3)
    s=q0[idx]
    for _ in range(2):
        p=guide_fn(s);a=guide_fn(s,1);v=pts-p
        distance=np.sum(a*v,axis=1)
        inv=np.sum(a*a-v*guide_fn(s,2),axis=1)
        s=(s+np.clip(distance/np.maximum(.25,inv),-.8,.8))%track_length
    right=unit(guide_fn(s,1))[:,::-1]*[1,-1]
    return s,np.sum((pts-guide_fn(s))*right,axis=1)
def project_file(path,dst):
    f=np.load(path)
    xyz=f['xyz']
    data=[]
    for i in range(0,len(xyz),300000):
        q,d=project(xyz[i:i+300000,:2])
        data.append(np.column_stack((q,d)).astype('f'))
    coord=np.vstack(data)
    np.savez(dst.with_suffix('.part.npz'),q=coord[:,0],d=coord[:,1],z=xyz[:,2],intensity=f['intensity'],source=f['source'],cls=f['cls'])
    dst.with_suffix('.part.npz').replace(dst)
    print('LiDAR samples',dst.name,len(coord),flush=True)

def build():
    items=list(csv.DictReader((root/'source/manifests/rlp.csv').open()))
    stop=time.monotonic()
    while True:
        pending=False
        for row in items:
            name=row['name']
            if name.endswith('.jp2'):
                file=raw/name
                dest=strip/Path(name).with_suffix('.npz')
                func=make_samples
            elif name.endswith('.laz'):
                file=work/'corridor'/Path(name).with_suffix('.npz')
                dest=strip/file.name
                func=project_file
            else:continue
            if dest.is_file():continue
            if not file.exists():pending=True;continue
            func(file,dest);stop=time.monotonic()
        if not pending or '--await-input' not in sys.argv:break
        if time.monotonic()-stop>3900:raise TimeoutError('Missing source tiles')
        time.sleep(6)

def display(a,b,image,path,scale=1,extra=0):
    # QA diagram. The reference marks at top are station labels in metres.
    cut=image[int(a*4):int(b*4),extra:columns-extra].transpose(1,0,2)[:,:,::-1].copy()
    cut=cv2.resize(cut,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    spacer=36
    out=cv2.copyMakeBorder(cut,spacer,0,0,0,cv2.BORDER_CONSTANT,value=(35,28,17))
    for s in np.arange(a,b,20):
        x=round((s-a)*4*scale)
        cv2.putText(out,str(int(s)),(x,17),cv2.FONT_HERSHEY_SIMPLEX,.45,(244,247,213),1,cv2.LINE_AA)
        cv2.line(out,(x,23),(x,35),(207,238,147),1)
    for n in range(-15,16,5):
        v=spacer+round((180-extra+10*n)*scale)
        if v>spacer: cv2.putText(out,str(n),(2,v),cv2.FONT_HERSHEY_SIMPLEX,.42,(72,242,240),1,cv2.LINE_AA)
    cv2.imwrite(str(path),out)
if __name__=='__main__':build()
