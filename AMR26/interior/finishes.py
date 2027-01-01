"""2026-12-26 Codex。制作重复 2×2 斜纹织物与微纤维握把的贴图。"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

path = Path(__file__).resolve().parent
rng = np.random.default_rng(14)
size = 512
def put(name, arr):
    Image.fromarray(np.uint8(arr.clip(0,255))).save(path / (name+".png"),optimize=True)
def tangent(name,height):
    x,y=[np.roll(height,1,a)-np.roll(height,-1,a) for a in (1,0)]
    normals=np.stack([x,-y,np.ones_like(x)],axis=-1)
    normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
    put(name,127.5+127.5*normals)
y,x=np.mgrid[:size,:size]/32
u=x+y
v=y-x
warp=((np.floor(u)-np.floor(v))%4)<2
s=np.where(warp,u,v)
p=np.sin(np.pi*(s%1))
k=np.cos(np.pi*2*5*s)*.05
grain=rng.normal(size=p.shape)
albedo=(np.where(warp,32,20)+p*12+k*48+grain*1.4)
put("cfrp",albedo[:,:,None]*np.array([.94,1,1.065]))
tangent("cfrp_n",gaussian_filter(.35*p+.2*k+.009*grain,.56,mode="wrap"))
noise=gaussian_filter(grain,(1,.6),mode="wrap")
cloud=gaussian_filter(grain,8,mode="wrap")
put("grip",(29+22*noise+62*cloud)[:,:,None]*np.array([.93,.98,1.0]))
tangent("grip_n",noise*.22)

