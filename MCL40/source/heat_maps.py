"""2026-12-26 · Codex。尾管的热氧化层、焊道和内壁积碳，按实际轴向距离生成同一张 UV 图。"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
root=Path(__file__).resolve().parents[1]
tex=root/'textures'
# 横向首尾接合。上半图由外壁走向卷边，下半图沿内壁返回接管。
h,w=1152,1024
rng=np.random.default_rng(4013)
y,x=np.mgrid[0:h,0:w]
a=(x+.5)*(np.pi*2/w)
v=(h-y-.5)/h
d=(v-.025)*360.
def field(axial,circ):
    s=gaussian_filter(rng.standard_normal((h,w)),(axial,circ),mode=('reflect','wrap'))
    return s/max(s.std(),1.e-5)
shade=field(25.,27.)
streak=field(12.,2.)
wobble=2.21*np.sin(a*2.0+.13)+.68*np.sin(a*5.0+d*.046)+shade*.54
profile=np.array([
 [-12,54,50,50],[10,91,82,77],[49,141,122,98],[69,136,111,105],[93,108,85,97],
 [105,83,78,107],[129,77,86,115],[149,96,101,120],[163,97,95,108],
 [182,126,105,92],[193,120,99,86],[197,101,83,77],[202,83,76,80],[203.5,147,134,122],
 [204.4,165,152,140],[205.6,80,72,69],[207.6,42,37,35],[214,36,34,34],
 [236,32,30,32],[278,20,19,21],[360,16,16,18]])
q=d+wobble*np.clip((203.-d)/8.,0,1)+np.clip((d-208.)/8.,0.,1.)*2.*streak
rgb=np.stack([np.interp(q,profile[:,0],col) for col in profile.T[1:]],axis=-1)
outside=np.clip((207-d)*.5,0.,1.)
fine=field(.26,3.)
broad=field(2.,14.)
texture=(shade*4.+fine*2.1+2.3*broad+1.8*streak)
brush=.48*fine+.35*broad+.04*field(.2,.8)
rough=.339+.025*broad+.03*fine+.015*streak
for z in (93.,175.8):
    width=.82+.12*np.sin(a*61.)
    t=d-z-.08*np.sin(a*3.)+.10*np.sin(a*56)
    bead=np.exp(-(t/width)**2)
    edge=np.exp(-((abs(t)-1.28)/.44)**2)
    outer=np.exp(-(t/3.5)**2)
    hot=np.sin(a*59.-t*3.72+streak*.41)
    rgb=rgb*(1.-.62*outer[:,:,None])+.62*outer[:,:,None]*[81,72,86]
    rgb+=bead[:,:,None]*[64,57,41]
    texture+=bead*hot*17.-19.*edge
    brush+=bead*hot*3.-edge*2.
    rough-=.052*bead
rgb+=texture[:,:,None]*(.46+.54*outside[:,:,None])
rough=rough*outside+(1.-outside)*(.625+fine*.039)
metal=.812*outside+(1.-outside)*.31
nx=-.032*(np.roll(brush,-1,1)-np.roll(brush,1,1))
ny=.091*np.gradient(brush,axis=0)
norm=np.stack((nx,ny,np.ones_like(nx)),axis=-1)
norm/=np.linalg.norm(norm,axis=2,keepdims=True)
def save(key,buf):
    Image.fromarray(np.clip(np.rint(buf),0.,255.).astype('uint8')).save(tex/(key+'.png'),optimize=True)
save('Tailpipe',rgb)
save('Tailpipe_N',(norm+.9999)*127.5)
save('Tailpipe_MR',np.stack((np.ones_like(rough),rough,metal),axis=2)*255.)
print('Tailpipe',w,h,'cylindrical colour, normal and metallic roughness')
