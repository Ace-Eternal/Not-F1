"""Codex 2026-12-26 · 上海站车载的中心投影近似。源帧与射线见 interior/README.md。"""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

rays=json.loads(Path('checks/tcam-rays.json').read_text(encoding='utf8'))
pts=np.asarray([entry['point_m'] for entry in rays])
ref=np.asarray([entry['observed_px'] for entry in rays])
def orientation(parameters):
    _,pitch,yaw,roll=parameters
    return Rotation.from_euler('ZXY',[yaw,pitch,roll],degrees=True).as_matrix()

def residual(parameters,pos):
    x,y,z=((pts-pos) @orientation(parameters)).T
    f=parameters[0]*1350/36
    return (np.stack((x*f/y,z*f/y),1)+[675,379.5]-ref).ravel()

def fit(pos):
    fit=least_squares(residual,(22,21,-2,0),args=(pos,),loss='soft_l1',f_scale=13)
    transform=np.eye(4)
    transform[:3,:3]=orientation(fit.x)@np.array([[-1,0,0],[0,0,1],[0,1,0]])
    transform[:3,3]=pos
    errors=np.linalg.norm(fit.fun.reshape(-1,2),axis=1)
    return dict(lens=float(fit.x[0]),sensor_width=36,matrix_world=transform.round(8).tolist(),
                median_px=float(np.median(errors)),max_px=float(np.max(errors)),
                observed_px=ref.tolist(),projected_px=(ref+fit.fun.reshape(-1,2)).round(3).tolist())

# 一个机位贴近前视镜头，另一个贴近横杆支座，比较投影残差。
result={'Onboard':fit((.078,.315,1.17)),'Lens':fit((.10919,.329,1.1602))}
for name,r in result.items():
    print(name, r['lens'],r['median_px'],r['max_px'])
    print(np.array(r['matrix_world']))
    assert r['median_px']<25
old=(19,np.degrees(np.arctan2(.555,1.18)),0,0)
print('Before',np.median(np.linalg.norm(residual(old,(0,.16,1.095)).reshape(-1,2),axis=1)))
Path('reference/onboard.json').write_text(json.dumps(result,indent=2),encoding='utf8')
