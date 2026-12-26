"""按源车 15 号胎侧的原始标识计算压纹法线和粗糙度，原色贴图不变。"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

root=Path(__file__).resolve().parents[1]/'textures'
rng=np.random.default_rng(2611)
size=2048
source=Image.open(root/'sidewall_14.png').convert('RGB')
rgb=np.asarray(source.resize((size,size),Image.Resampling.LANCZOS),dtype='f')/255.
ink=gaussian_filter(np.clip((rgb[:,:,0]-.21)*2.5,0,1),.61)
v=1-(np.arange(size,dtype='f')[:,None]+.5)/size
u=(np.arange(size,dtype='f')[None,:]+.5)/size
radius=np.where(v<.30,v,.7-v)
grain=rng.standard_normal(ink.shape,dtype='f')
flow=gaussian_filter(grain,(.88,4.5))
rib=np.sin(2*np.pi*radius*344)+.42*np.sin(2*np.pi*radius*143)
relief=.034*grain+.34*flow+.018*rib+.39*ink
for r in (.027,.033,.042,.109,.114,.126):
    relief+=.16*np.exp(-((radius-r)/.00089)**2)
relief+=.036*np.sin(2*np.pi*u*607)*np.exp(-((radius-.122)/.008)**2)
dv,du=np.gradient(relief)
normals=np.stack([-du,dv,np.ones_like(dv)],axis=2)
normals/=np.linalg.norm(normals,axis=2,keepdims=True)
rough=.61+.011*grain+.096*flow+.009*rib-.125*ink
for name,values in [('TyreStamp_N',normals*.5+.5),('TyreStamp_R',rough)]:
    Image.fromarray(np.rint(255*np.clip(values,0,1)).astype('uint8')).save(root/(name+'.png'))
    print(name,size)
