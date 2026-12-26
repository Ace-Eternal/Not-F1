"""Codex · 2026-12-26。每个镜头恢复独立姿态，拆下左前轮和制动鼓罩查看内部。"""
from pathlib import Path
import bpy as b,sys,os
root=Path(__file__).resolve().parents[1]
s=b.context.scene
exec((root/'source/device.py').read_text(encoding='utf-8'))
s.cycles.samples=int(os.getenv('SPP','80'))
s.render.resolution_percentage=100
folder=root/os.getenv('DEST','previews')
folder.mkdir(exist_ok=True,parents=True)
obj=s.objects['W14']
drum=b.data.collections['11B •  Brake drum    /    FL']
for entry in sys.argv[sys.argv.index('--')+1:]:
    name,w=entry.split(':')
    cam=s.camera=s.objects[name]
    lifted=name in ('Service','Rotor','Axle')
    for o in s.objects['CarrierFL'].children_recursive:o.hide_render=lifted
    drum.hide_render=lifted or name=='Brake'
    for key in ('Steer','DRS','Roll','Throttle','Brake','Upshift','Downshift','Service'):
        default=int((key=='Service' and name=='Brake') or (key=='DRS' and name in ('DRS','Shift')) or (key=='Upshift' and name=='Shift'))
        obj[key]=float(os.getenv(key.upper(),str(default)))
    obj.update_tag()
    b.context.view_layer.update()
    s.render.resolution_x=int(w)
    s.render.resolution_y=round(int(w)/cam['ratio'])
    s.render.filepath=str(folder/(name+'.png'))
    b.ops.render.render(write_still=True)
