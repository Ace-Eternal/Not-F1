"""Metric pavement masks for continuous laps, stored in 21 overlapping strips.

Only the survey's local paint and wear signatures are projected. Surface colour,
gravel, roughness, highlights and the vehicle still respond to scene lighting.
"""
import os
from pathlib import Path
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d
from route import work, root, kar, track_length, unit
from strips import dop
from ribbon import ease, band

cv2.setNumThreads(3)
out=work/'surface'
out.mkdir(exist_ok=True)
width,gate=8192,192
def load(name):
    return cv2.imread(str(kar/'work'/name),cv2.IMREAD_COLOR)[:,:,::-1].copy()

def encode(v):
    return np.uint8(np.clip(v*255.+.5,0,255))

def save(name,image):
    # All channels are independent linear data, no display transfer.
    cv2.imwrite(str(out/f'{name}.png'),np.ascontiguousarray(image[::-1,:,::-1]),[cv2.IMWRITE_PNG_COMPRESSION,4])

def source_xy(photo,u,d):
    # Decompose the long image, to avoid OpenCV's 32767-row remap limit.
    pos=u*4.-.5
    i=np.floor(pos).astype('i')
    w=np.float32(pos-i)[None,:,None]
    orig=(photo[i%len(photo)]*(1.-w[0,:,None])+photo[(i+1)%len(photo)]*w[0,:,None]).transpose(1,0,2)
    dist=(d*10+179.5).astype('f')
    return cv2.remap(np.ascontiguousarray(orig),np.float32(np.broadcast_to(np.arange(width),(gate,width))),np.broadcast_to(dist,(gate,width)),cv2.INTER_LINEAR)

def act(road):
    s,q=road['s'],road['q']
    x=np.arange(0,track_length,.5)
    xy=np.stack([np.interp(x,s,axis) for axis in road['center'][:,:2].T],axis=1)
    xy=gaussian_filter1d(xy,17,axis=0,mode='wrap')
    direction=unit(np.roll(xy,-2,0)-np.roll(xy,2,0))
    angle=(np.roll(direction,-7,0)-np.roll(direction,7,0))/7
    k=(direction[:,::-1]*[1,-1]*angle).sum(axis=1)
    l,r,ci,co=[np.interp(x,s,road[t]) for t in ['left','right','ci','co']]
    apex=np.clip(k*79-np.roll(k,-87)*33-np.roll(k,74)*22,-2.25,2.25)
    center=(l+r)*.5
    path=center+apex
    for key in ['joints','littleJoints']:
        joints=road[key]
        bowl=band(joints[0]+4,joints[-1]-7,x,38)
        path=path*(1-bowl)+bowl*(ci+co)*.5
    path=np.clip(path,l+1.57,r-1.57)
    line=gaussian_filter1d(path,10,mode='wrap')
    return x,line,k

def generate(road):
    s,q=road['s'],road['q']
    u=(q-q[0])%track_length
    u[-1]=track_length
    photo=dop()
    distance,path,k=act(road)
    surfaces=(load('paint.png'),load('patina.png'),load('photographic/surface/traffic.png'))
    marks=np.zeros((gate*21,width,3),'u1')
    patina=np.zeros((gate*21//2,width//2,3),'u1')
    traffic=np.zeros_like(patina)
    cell=(np.arange(width)+.5)*.125-12.
    d=(np.arange(gate,dtype='f')[:,None]+.5)*.125-12
    def grid(i):
        t=(cell+1000.*i)%track_length
        qw=(np.interp(t,s,u)+q[0])%track_length
        road_left,road_right,ci,co=[np.float32(np.interp(t,s,road[a]))[None] for a in ('left','right','ci','co')]
        p=np.interp(t,distance,path,period=track_length).astype('f')[None]
        bend=np.interp(t,distance,k,period=track_length).astype('f')[None]
        hue=source_xy(photo,qw,d)
        y=cv2.cvtColor(hue,cv2.COLOR_RGB2GRAY)
        # Recover bright lettering even under tree shadows without baking
        # direct sun into the albedo. Keep the white edge lines in the mesh.
        surround=cv2.morphologyEx(y,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
        local=cv2.GaussianBlur(surround,(0,0),3.5)
        up=y-local
        dist=np.minimum(d-road_left,road_right-d)
        valid=ease(.17,.52,dist)
        ratio=(y+4)/(local+4)
        pale=ease(11,48,up)*ease(1.09,1.32,ratio)
        warm=ease(9,31,hue[:,:,0]-hue[:,:,2])*ease(4,25,hue[:,:,1]-hue[:,:,2])
        # A 20-cm aerial cannot resolve narrow deployment markings across
        # bridges. Suppress isolated canopy patches and the T13 gantry.
        neutral=1.-ease(7,32,hue[:,:,1]-hue[:,:,0])
        real=valid*neutral*ease(61,144,y)*pale
        real*=1.-band(20727.,20746.,qw[None],3.)
        marker=np.zeros((gate,width,3),dtype='f')
        marker[:,:,0]=real*(1.-warm)*.68
        marker[:,:,1]=real*warm*.62
        # The transverse line is defined metrically at s=0 in the shader.
        tape=np.minimum(t,track_length-t)
        marker[:,:,[0,1]]*=ease(.14,.53,tape)[None,:,None]
        markmask=np.zeros_like(valid)
        slab=np.zeros_like(valid)
        for key in ['joints','littleJoints']:
            j=road[key]
            slab+=band(j[0],j[-1],t[None],.32)*ease(-.08,.15,d-ci)*ease(-.08,.15,co-d)
        # Contrasting resurfacing, rubbered edges and patched sections from
        # the orthophoto. Use local differences, not absolute exposure.
        luminance=cv2.GaussianBlur(y,(0,0),1.24)
        soft=cv2.GaussianBlur(y,(0,0),12.)
        anomaly=(luminance-soft)/np.maximum(soft,78)
        fall=ease(.12,1.25,dist)*(1.-slab)*ease(48,94,soft)
        defects=np.zeros_like(marker)
        defects[:,:,1]=np.clip(-anomaly*.97,0,.4)*fall
        defects[:,:,0]=ease(.11,.51,(luminance-y)/np.maximum(52,luminance))*.28*fall
        defects[:,:,2]=np.clip(np.abs(anomaly-.03)*.19,.0,.18)*fall
        # Build long, gently wandering tyre tracks in real metres. Their
        # polish is independent of transmission over the road joints.
        tt=np.float32(t[None])
        offset=.1*np.sin(tt*.295)+.05*np.sin(tt*.671)-.06*np.cos(tt*.133)
        rel=d-p-offset
        curve=np.minimum(1.,np.abs(bend)*48)
        speed=.48+.19*curve+.05*np.sin(.088*tt)
        impact=np.exp(-.5*((np.abs(rel)-.815)/(.385+.116*curve))**2)
        wear=impact*speed
        # Brake applications end before apexes, with small local interruptions.
        old=np.clip(-anomaly*2.,0.,.55)*fall
        marker[:,:,2]=(.048*wear+old*.27)*valid
        grain=np.zeros_like(marker)
        grain[:,:,0]=wear*valid
        grain[:,:,1]=np.clip(.515+.021*np.sin(.097*tt+.43*d)+.028*np.cos(.063*tt-.29*d)+np.clip(anomaly,-.16,.16)*.69*fall,.27,.73)
        grain[:,:,2]=np.clip(.17+.10*np.sin(.183*tt-2.24*d)+.06*np.cos(.388*tt-.57*d)+.34*(1.-valid)+.23*old,0,1.)
        # Restore old measured cast/paint UVs verbatim for the Karussell
        # sector. Geometric resolution and survey axes are unchanged.
        ks=np.interp(t,s,road['ks'])
        active=(ks>10.5)&(ks<515.5)
        if np.any(active):
            for number,(target,source) in enumerate(zip([marker,defects,grain],surfaces)):
                sx=(ks-10)/506 if number==2 else (ks-154)/242
                px=np.broadcast_to(np.float32(sx[active]*source.shape[1]-.5)[None],(gate,int(active.sum())))
                py=np.broadcast_to(np.float32((1.-(d+8.)/20.)*source.shape[0]-.5),px.shape)
                sampled=cv2.remap(source,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if number==2 else cv2.BORDER_CONSTANT)
                weight=band(67,437,ks[active],55)[None,:,None]
                target[:,active]=weight*sampled/255+(1.-weight)*target[:,active]
        return marker,defects,grain
    for i in range(21):
        paint,aged,worn=grid(i)
        marks[i*gate:(i+1)*gate]=encode(paint)
        for img,src in [(patina,aged),(traffic,worn)]:
            img[i*gate//2:(i+1)*gate//2]=cv2.resize(encode(src),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        print('surface',i,'paint',round(float(np.mean(paint[:,:,0]>.12)),4),flush=True)
    save("marks",marks);save("patina",patina);save("traffic",traffic)
    print('Paint masks',marks.shape,patina.shape,traffic.shape)
if __name__=='__main__':
    generate(dict(np.load(os.getenv('RING_ROAD',work/'ribbon.npz'))))
