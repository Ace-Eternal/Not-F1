"""Encode verified survey layers for offline use. Browser axes are east,up,south."""
import os,sys,io,math,json,base64,gzip,hashlib,argparse
from pathlib import Path
import numpy as np
from PIL import Image
from route import root,kar,work,ko
from sectors import sections
sys.path.append(str(kar/'game/source'))
from share import write

def packed(arrays,key,out):
    chunks=bytearray()
    table={}
    for name,v in arrays.items():
        a=np.ascontiguousarray(v)
        if a.dtype.name not in ['float32','uint16','int16','uint32','int32','uint8','int8']:
            raise ValueError((name,a.dtype.name))
        if a.dtype.kind=='f' and not np.isfinite(a).all():raise ValueError(name)
        chunks.extend(b'\0'*(-len(chunks)%4))
        table[name]=[a.dtype.name,len(chunks),a.size]
        chunks.extend(a.tobytes())
    payload=base64.b64encode(gzip.compress(chunks,compresslevel=4,mtime=0))
    dest=f'window.krRuntime[{json.dumps(key)}]=['.encode()+json.dumps(table).encode()+b',"'+payload+b'"];'
    write(out/(key+'.js'),dest)
    print(key,len(arrays),'arrays',round(len(chunks)/2**20,2),'MiB in memory',round(len(dest)/2**20,2),'MiB on disk',flush=True)

def existing(key):
    data=(kar/'game/assets'/(key+'.js')).read_bytes()
    a,enc=json.loads(data[data.index(b'=')+1:-1])
    b=gzip.decompress(base64.b64decode(enc))
    return {k:np.frombuffer(b,dtype=kind,count=n,offset=start) for k,(kind,start,n) in a.items()}

def physical(out):
    road=dict(np.load(os.getenv('RING_ROAD',work/'ribbon.npz')))
    rail=dict(np.load(os.getenv('RING_RAILS',work/'rails.npz')))
    assert len(road['s'])==len(rail['inner'])
    data={k:np.float32(road[k]) for k in ['s','d','left','right','ci','co','joints','littleJoints','ks']}
    data['style']=road['style']
    def swap(a):
        return (a[...,[0,2,1]]*[1.,1.,-1.]).astype('f')
    data['road']=swap(road['v'])
    for k,v in rail.items():
        data[k]=swap(v) if k in ('inner','outer') else v
    # Copy only the infield and edge relief. All of the section's original
    # coordinates are already present inside the full road.
    old=existing('kar-terrain')
    for k in ['blocks','blockFaces','blockTint','blockUV','gravel','gravelTint','gravelFaces']:
        if k in old:data[k]=old[k]
    for key in ['gravel','blocks']:
        data[key]=(data[key].reshape(-1,3)+swap(ko)).astype('f')
    names=sections(road)
    write(out/'sectors.js','window.krRuntime.names='+json.dumps(names,ensure_ascii=False,separators=(',',':'))+';')
    packed(data,'ring-road',out)

def texture(file):
    image=Image.open(file).convert('RGB')
    buf=io.BytesIO()
    image.save(buf,format='WEBP',lossless=True,method=4)
    print(file.stem,image.size,len(buf.getvalue())//1024,'KiB',flush=True)
    return 'data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
def masks(out):
    images={name:texture(work/'surface'/fname) for name,fname in [('paint','marks.png'),('patina','patina.png'),('traffic','traffic.png')]}
    images['sunlight']=texture(work/'landscape/sunlight.png')
    write(out/'ring-maps.js','window.krRuntime.ringMaps='+json.dumps(images,separators=(',',':'))+';')

def land(out,stage=False):
    import landscape
    if stage:
        with np.load(work/'landscape/terrain.npz') as t,np.load(work/'landscape/vegetation.npz') as v:
            arrays=landscape.payload(t,v)
    else:arrays=landscape.data()
    packed(arrays,'ring-land',out)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--stage',action='store_true')
    cli.add_argument('--only',choices=['road','land','maps','all'],default='all')
    options=cli.parse_args()
    out=work/'stage' if options.stage else root/'assets'
    out.mkdir(exist_ok=True,parents=True)
    if options.only in ('road','all'):physical(out)
    if options.only in ('land','all'):land(out,options.stage)
    if options.only in ('maps','all'):masks(out)
