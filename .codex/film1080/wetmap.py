# 2026-12-26 Codex，读取原赛道粗糙度，依照 build_scene.py 的六栏 UV 还原积水位置。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from road import *
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;env(s)
im=b.data.images['VD / tar.webp']
w,h=im.size
px=np.empty(w*h*4,np.float32)
im.pixels.foreach_get(px)
a=px.reshape(h,w,4)[:,:,3].copy()
print('alpha',a.shape,np.percentile(a,[0,1,2,5,10,25,50,90,99,100]),flush=True)
a=np.concatenate(np.split(a,6,axis=1))
np.save(D/'wet.npy',a)

