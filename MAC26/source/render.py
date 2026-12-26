"""从打包工程渲染棚拍。保留可拆轮罩和车轮的独立显隐。"""
from pathlib import Path
import bpy as b,sys,os
root=Path(__file__).resolve().parents[1]
s=b.context.scene
exec(compile((root/'source/device.py').read_text(encoding='utf8'),'device.py','exec'))
s.cycles.samples=int(os.getenv('SPP','64'))
s.render.resolution_percentage=100
parts=[o for o in s.objects['MAC26'].children_recursive if o.type=='MESH']
def visible(o,name):
    # 拆解示意只在当前拍摄帧隐藏遮挡物，不写回工程。
    if name in ('Service','Disc'):return o.parent.name not in ('CarrierFL','FairingFL')
    if name=='Paddle':return o.parent.name in ('Rack','Gloves','HandL','HandR','PaddleL','PaddleR','AeroButton')
    if name=='Belt':
        return (o.parent.name in ('SuitTorso','SleeveL','SleeveR') or
                o.get('source_index') in (16,17,27) or o.name.startswith(('Harness','Shoulder')))
    return True
for entry in sys.argv[sys.argv.index('--')+1:]:
    name,w=entry.split(':');cam=s.camera=s.objects[name]
    for o in parts:o.hide_render=not visible(o,name)
    obj=s.objects['MAC26'];obj['Service']=1.0 if name=='Brake' else 0.
    for key in ('Steer','Aero','Roll','Throttle','Brake','Upshift','Downshift'):
        obj[key]=float(os.getenv(key.upper(),'0'))
    obj.update_tag();b.context.view_layer.update()
    s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)/cam['ratio'])
    s.render.filepath=str(root/os.getenv('DEST','previews')/(os.getenv('PREFIX','')+name+'.png'))
    b.ops.render.render(write_still=True)
