"""Codex 2026-12-26 · 机位、漆面条光与车号可读性筛选。"""
import bpy,math
from mathutils import Vector,Matrix
from pathlib import Path
s=bpy.context.scene
root=Path(__file__).resolve().parents[1]
s.cycles.samples=5
s.render.resolution_x=840
s.render.resolution_y=472
s.camera=bpy.data.objects['Hero']
edge=bpy.data.objects['02   Edge']
silk=bpy.data.objects['01   Silk']
for i,(pos,target,lens,height,offset,strength) in enumerate([
    ((6.45,-7.75,3.4),(0,-.185,.47),66,1.44,.1,235),
    ((6.45,-7.75,3.4),(0,-.185,.47),66,3.7,.1,325),
    ((6.20,-7.55,4.16),(0,-.25,.45),65,1.64,.0,251),
    ((5.82,-7.94,3.93),(0,-.28,.44),66,1.8,1.9,235),
    ((5.59,-6.7,5.3),(0,-.205,.47),56,1.93,.3,268),
    ((6.71,-6.9,2.91),(0,-.20,.47),60,1.2,1.45,265),
    ((6.6,-6.9,3.69),(0,-.19,.46),62,1.55,.75,260)]):
    s.camera.location=pos
    s.camera.data.lens=lens
    s.camera.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    edge.location=(-2.8,offset,height)
    edge.data.energy=strength*.58
    z=(edge.location-Vector((0,0,.54))).normalized()
    y=z.cross(Vector((0,1,0))).normalized()
    edge.rotation_euler=Matrix((y.cross(z).normalized(),y,z)).transposed().to_euler()
    s.render.filepath=str(root/'checks'/('Light%d.png'%i))
    bpy.ops.render.render(write_still=True)
