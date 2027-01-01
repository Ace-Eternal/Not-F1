"""2026-12-26 · Codex。仅在轮组小样进程中布置轴向对照、胎面和制动近摄，不保存场景。"""
import bpy
from math import cos, sin, pi, radians
from mathutils import Vector


def lens(name, copy, target, offset, size, ratio=1.):
    scene=bpy.context.scene
    src=scene.objects[copy]
    cam=src.copy()
    cam.data=src.data.copy()
    cam.name=name
    scene.collection.objects.link(cam)
    cam['ratio']=ratio
    cam.location=Vector(target)+Vector(offset)
    cam.rotation_euler=Vector(offset).to_track_quat('Z','Y').to_euler()
    cam.data.lens=cam.data.sensor_width*Vector(offset).length/size
    cam.data.dof.use_dof=False


bpy.context.view_layer.update()
for tag,sign in [('FL',-1),('RL',-1),('FR',1),('RR',1)]:
    c=bpy.context.scene.objects['King'+tag].matrix_world.translation
    lens('Axial'+tag,'Rim',c+Vector((sign*.127,0,0)),(sign*4,0,.018),.774)
lens('Tread','Rim',(-.77,1.918,.537),(-.306,1.07,.588),.512,1.418)
fl=bpy.context.scene.objects['CamberFL']
a=-1.81+pi+radians(161.1)
p=fl.matrix_world @ Vector((-.165,-.281*sin(a),.281*cos(a)))
lens('SidewallFL','Rim',p,(-.591,.070,.149),.292,1.43)
lens('WearFL','Rim',(-.771,2.002,.376),(-.191,.677,.17),.391,1.5)
