# 2026-12-26 Codex。读取 Blender 流体网格缓存。BOBJECT 使用最长边归一化坐标。
import sys,struct,gzip
from pathlib import Path
import numpy as np
from data import *
def flip(name,frame,res):
    path=D/'fluid'/name/'cache/mesh'/f'fluid_mesh_{frame:04d}.bobj.gz'
    with gzip.open(path,'rb') as f:
        count=lambda:struct.unpack('<i',f.read(4))[0]
        a=np.frombuffer(f.read(12*count()),dtype='<f4').reshape(-1,3)
        n=np.frombuffer(f.read(12*count()),dtype='<f4').reshape(-1,3)
        tri=np.frombuffer(f.read(12*count()),dtype='<i4').reshape(-1,3)
    xyz=a*5.35+np.array([.452,1.885,(.91-3*5.35/res)*.5],np.float32)
    return xyz,n.copy(),tri.copy()
def measure(name,frame,res,frate=480,v=41):
    verts,n,tri=flip(name,frame,res)
    high=verts[verts[:,2]>.067]
    yy=-.493+(frame-1)*v/frate
    outer=high[high[:,0]>.15]
    print(frame,'轮位',round(yy,2),'最高液面',round(float(verts[:,2].max()),3),'外侧水面',len(outer),('范围',outer.min(0).round(2),outer.max(0).round(2)) if len(outer) else '')
if __name__=='__main__':
    name,res,*frames=sys.argv[1:]
    for frame in frames:measure(name,int(frame),int(res))

