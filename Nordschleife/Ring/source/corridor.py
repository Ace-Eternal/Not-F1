"""Read the verified original LAZ files and retain a 54 m band straddling the centreline."""
import argparse,os,sys,time,collections,csv
from pathlib import Path
import numpy as np, cv2, laspy
from scipy.ndimage import distance_transform_edt
from route import root,work,raw,origin,trace

out=work/'corridor'
out.mkdir(exist_ok=True)

def extract(path,dst):
    t=time.monotonic()
    keep=[]
    with laspy.open(path) as f:
        corner=f.header.mins[:2]//1000*1000
        dx,dy=corner-origin[:2]
        # Coordinates are local metres; the extra rim includes geometry on
        # the far side of a kilometre tile and unbroken adjacent strips.
        mask=np.zeros((1100,1100),'u1')
        poly=np.rint(trace-[dx,dy]+49.5).astype('i')
        cv2.polylines(mask,[poly],True,1,1,lineType=cv2.LINE_8)
        mask=distance_transform_edt(1-mask)<=27.5
        for p in f.chunk_iterator(950000):
            a=f.header.scales;b=f.header.offsets-origin
            x=(np.asarray(p.X)*a[0]+b[0]).astype('f')
            y=(np.asarray(p.Y)*a[1]+b[1]).astype('f')
            m=mask[np.int32(y-dy+50).clip(0,1099),np.int32(x-dx+50).clip(0,1099)]
            if not np.any(m):continue
            z=(p.Z[m]*a[2]+b[2]).astype('f')
            keep.append((np.stack([x[m],y[m],z],axis=1),np.uint8(p.classification[m]),np.uint16(p.intensity[m]),np.uint16(p.point_source_id[m])))
    xyz,cls,intensity,source=map(np.concatenate,zip(*keep))
    tmp=dst.with_suffix('.tmp.npz')
    np.savez(tmp,xyz=xyz,cls=cls,intensity=intensity,source=source)
    tmp.replace(dst)
    print(path.stem,len(xyz),dict(zip(*[x.tolist() for x in np.unique(cls,return_counts=True)])),np.percentile(intensity,[5,50,95]),round(time.monotonic()-t,1),'s',flush=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--await-input',action='store_true')
    args=parser.parse_args()
    names=[r['name'] for r in csv.DictReader((root/'source/manifests/rlp.csv').open()) if r['kind']=='las']
    last=time.monotonic()
    while True:
        pending=False
        for name in names:
            dst=out/Path(name).with_suffix('.npz')
            if dst.exists():continue
            if not (raw/name).exists():
                pending=True;continue
            extract(raw/name,dst)
            last=time.monotonic()
        if not pending or not args.await_input:break
        if time.monotonic()-last>3600:raise TimeoutError('no new input for one hour')
        time.sleep(5)
    print('Extracted',len(list(out.glob('*rp.npz'))),'of',len(names))
if __name__=='__main__':main()
