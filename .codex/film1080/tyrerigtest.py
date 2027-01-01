# 2026-12-26 Codex，检查胎面受压时的滚动边界。旋转、车身和转向的坐标采用同一父级。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from waterfx import *
b.ops.wm.read_factory_settings(use_empty=True)
car=Vehicle(7)
contact(car)
for f in [5,40,76,122,161,221]:
    car.animate(f,f/48,water,True)
s=b.context.scene
for f in [5,40,76,122,161,221]:
    s.frame_set(f)
    dep=b.context.evaluated_depsgraph_get()
    for tyre in car.wheels:
        ob=tyre.evaluated_get(dep)
        matrix=ob.parent.matrix_world.inverted()@ob.matrix_world
        vv=np.zeros((len(ob.data.vertices),3),'f4');ob.data.vertices.foreach_get('co',vv.ravel())
        pts=vv@np.array(matrix)[:3,:3].T+np.array(matrix)[:3,3]
        low=pts[:,2].min()
        patch=pts[pts[:,2]<low+.0017]
        if tyre==car.wheels[1] or tyre==car.wheels[3]:
            print(f,tyre.name,'base %.6f'%low,'length %.3f'%np.ptp(patch[:,1]),'width %.3f'%np.ptp(patch[:,0]),'max %.4f'%pts[:,2].max(),flush=True)
        assert abs(low-.0066)<.0013
        assert np.ptp(patch[:,1])>.095 and np.ptp(patch[:,1])<.21
        assert abs(pts[:,2].max()-.72)<.004
print('TYRES OK',flush=True)
