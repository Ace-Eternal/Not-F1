"""Codex 2026-12-26 · 通过首轮车载图像的像素射线标定电视机位，眼位另设。"""
import bpy, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
cam=bpy.data.objects['Onboard']
# 以第一版相机和 GOnboard 的 1088×612 栅格为固定基准。
eye=Vector((0,.16,1.095))
q=(Vector((0,-1.02,.54))-eye).to_track_quat('-Z','Y')
samples=[
    (543,205,736,332),(389,231,584,346),(692,227,915,350),
    (543,239,738,369),(543,389,716,554),
    (467,320,628,454),(607,321,794,455),
    (239,521,451,672),(841,521,1022,674),
    (48,305,99,432),(1038,305,1291,429),
    (270,187,318,260),(818,187,1083,258),
    (798,316,981,471),(545,135,707,242)]
results=[]
for x,y,u,v in samples:
    ray=q@Vector(((x-544)*36/1088,(306-y)*36/1088,-19)).normalized()
    hit,pt,n,index,ob,mat=s.ray_cast(dg,eye,ray)
    if not hit:continue
    print(x,y,ob.name,pt[:])
    results.append(dict(point_m=list(pt),observed_px=[u,v],name=ob.name))
(root/'checks/tcam-rays.json').write_text(json.dumps(results,indent=2),encoding='utf8')
