from mathutils import Matrix, Vector
import json,bpy
from pathlib import Path
def install_matches(collection):
    cameras=json.loads((Path(__file__).resolve().parent/'cameras.json').read_text())
    for name,c in cameras.items():
        if name in bpy.data.objects:continue
        lens=bpy.data.cameras.new(name)
        lens.lens=c['lens'];lens.sensor_width=36;lens.sensor_fit='HORIZONTAL'
        lens.shift_x=c['sx'];lens.shift_y=c['sy'];lens.clip_end=900;lens.clip_start=.08
        camera=bpy.data.objects.new(name,lens);collection.objects.link(camera)
        def xyz(a):return (a[0],-a[2],a[1])
        camera.rotation_euler=Matrix([xyz(t) for t in c['rotation']]).transposed().to_euler()
        camera.location=xyz(c['eye']);camera['ratio']=c['ratio'];camera.hide_set(True)
if __name__=='__main__':install_matches(bpy.context.scene.collection)
