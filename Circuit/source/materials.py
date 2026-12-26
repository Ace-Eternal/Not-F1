"""Compile the track material set from raw CC0 scans for offline WebGL.
   python materials.py /path/to/cache   (requires Pillow, numpy)
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import io,sys,math,json,subprocess
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parents[1]/'textures'
raw=Path(sys.argv[1])
out.mkdir(exist_ok=True);raw.mkdir(parents=True,exist_ok=True)
def asset(name,layer,size):
    ext='hdr' if layer=='hdri' else 'jpg'
    dest=raw/f'{name}_{layer}_{size}.{ext}'
    def get(url,dst):
        subprocess.run(['curl','--fail','--silent','--show-error','--location','--retry','3',
                         '-A','ValeDourado-offline-art/1.0',url,'-o',str(dst)],check=True)
    if not dest.exists():
        j=raw/(name+'.json')
        if not j.exists():get('https://api.polyhaven.com/files/'+name,j)
        get(json.loads(j.read_text())[layer][size][ext]['url'],dest)
    return dest

def radiance(path):
    """Read the upper hemisphere of an RGBE panorama, linear scene units."""
    with path.open('rb') as f:
        while f.readline().strip():pass
        flag,h,f2,w=f.readline().split()
        assert (flag,f2)==(b'-Y',b'+X')
        h=int(h)//2;w=int(w)
        px=np.empty((h,4,w),np.uint8)
        for y in range(h):
            assert f.read(4)==bytes([2,2,w//256,w%256])
            for c in range(4):
                x=0;row=px[y,c]
                while x<w:
                    n=f.read(1)[0]
                    if n>128:
                        n-=128
                        row[x:x+n]=f.read(1)[0]
                    else:
                        row[x:x+n]=np.frombuffer(f.read(n),np.uint8)
                    x+=n
                assert x==w
    px=px.transpose(0,2,1)
    return np.ldexp(px[...,:3].astype(np.float32),px[...,3:4].astype(np.int16)-136)
def sky(name,size):
    rgb=radiance(asset(name,'hdri',size));h,w,_=rgb.shape
    lg=rgb.mean(axis=2)
    y,x=np.unravel_index(lg.argmax(),lg.shape)
    # Logarithmic half-dome. The analytic solar disc is added in linear space.
    rgb/=np.median(lg)
    val=np.log2(np.maximum(rgb,1./64))
    print(name, np.percentile(lg,[1,30,50,90,98,99,99.999]),x/w,90*(1-y/h),np.mean(rgb.clip(0,4),axis=(0,1)),flush=True)
    data=np.uint8(np.clip((val+6.)*(255/10.),0,255).round())
    return Image.fromarray(data)
scans=[
 ('asphalt','asphalt_track','Diffuse','2k',90),
 ('asphaltNR','asphalt_track','nor_gl','2k',93),
 ('ballast','gravel_floor_03','Diffuse','1k',87),
 ('ballastN','gravel_floor_03','nor_gl','1k',89),
 ('cement','concrete_wall_004','Diffuse','1k',84),
 ('cementN','concrete_wall_004','nor_gl','1k',86),
 ('turf','sparse_grass','Diffuse','1k',87),
 ('turfN','sparse_grass','nor_gl','1k',89),
 ('meadow','aerial_grass_rock','Diffuse','2k',85),
 ('cliff','rock_face_03','Diffuse','1k',89),
 ('cliffN','rock_face_03','nor_gl','1k',90),
 ('litter','brown_mud_leaves_01','Diffuse','1k',84),
 ('shale','rocky_terrain_02','Diffuse','2k',82),
]
def encode(spec):
    tag,name,slot,size,q=spec
    t=Image.open(asset(name,slot,size)).convert('RGB')
    if tag=='asphaltNR':
        t=Image.merge('RGB',(*t.split()[:2],Image.open(asset(name,'Rough','1k')).convert('L').resize(t.size,Image.Resampling.BILINEAR)))
    if tag=='shale':t=t.resize((1024,1024),Image.Resampling.LANCZOS)
    dest=out/(tag+'.webp')
    t.save(dest,'WEBP',quality=q,method=5)
    m=np.array(t.resize((1,1)))[0,0]
    print(tag,m,dest.stat().st_size,flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as exec:
        jobs=[exec.submit(encode,spec) for spec in scans]
        sky('evening_road_01_puresky','4k').save(out/'horizon.webp','WEBP',quality=94,method=6)
        for job in jobs:job.result()
