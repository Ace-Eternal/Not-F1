from pathlib import Path
import json,math
from mathutils import Vector as V
D=Path(__file__).resolve().parent
exec((D/'config.py').read_text())
def vec(a):return V((a[0],-a[2],a[1]))
cams=json.load(open(D.parent/'Hall/src/cameras.json'))
keys=[x['key'] for x in json.load(open(D.parent/'Hall/src/collection.json'))]
cuts=[(0,'Arrival'),(4,'Timeline'),(7,'Hall'),(11,'mp421_wing'),(14,'Twins'),*zip([18,21,23,25,27,29,31,34,37,39,41],[k+'_portrait' if k!='r26' else 'Twins' for k in keys[1:9]+keys[10:]+keys[:1]]),(43,'x01_cockpit'),(45,'x01_front'),(47,'end')]
cam=s.camera
cam.data.dof.use_dof=False
cam.constraints.clear()
for (a,name),(end,_) in zip(cuts,cuts[1:]):
 c=cams[name];eye=vec(c['eye']);v=vec(c['direction']);target=eye+v*(1.6 if a in [11,43] else 6.4)
 for i in range(a*8,end*8):
  u=(i-a*8)/((end-a)*8-1);w=u-.5
  p=eye+V((w*1.8,0,w*.48));lens=c['lens']*.94
  if a==0:p=V((0,.1+u*1.8,1.2+u*.7));target=V((0,10,1.65));lens=20
  if a==7:p=V((0,.2,2.5+u*1.8));target=V((0,11,1.84));lens=19
  if a in [11,43,45]:p=eye+v*w*.36+V((.22*w,0,0));target=eye+v*2
  if a==34:p=eye+V((0,u*1.1,3.3*(1-u)));target=V((0,32,3.8));lens=20
  if a==14:p=V((-1.6+u*2,1+u*2,1.0));target=V((0,8.75,.92));lens=31
  if a==41:p=eye+V((w*3.5,u,0))
  cam.location=p;cam.rotation_euler=(target-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
  for o,k in [(cam,'location'),(cam,'rotation_euler'),(cam.data,'lens')]:o.keyframe_insert(data_path=k,frame=i+1)
s.frame_start=1;s.frame_end=376;r.filepath=str(D/'rough/h');r.use_overwrite=False
b.ops.render.render(animation=True)
