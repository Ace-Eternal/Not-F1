"""Check the unpacked, self-contained native project. Never modify it."""
from pathlib import Path
import json,math,bpy as b
asset=Path(b.data.filepath)
owner=asset.parent
reference=json.loads((owner/'checks/blend.json').read_text())
sc=b.context.scene;r=sc.objects['SF26']
assert not b.data.libraries and sc.camera.name=='Hero'
assert sc.render.engine=='CYCLES'
images=[i for i in b.data.images if i.type=='IMAGE' and i.source=='FILE' and i.users]
assert len(images)==reference['packed']==41
for im in images:
    assert im.packed_file and im.packed_file.size>0,im.name
    assert len(im.pixels)>0 and math.isfinite(im.pixels[0]) and im.has_data,im.name
    assert [*im.size,im.colorspace_settings.name]==reference['images'][im.name]
assert set(reference['controllers'])<=set(r.keys())
for name in reference['controllers']:
    r[name]=.65
r['Steer']=-10;r['Roll']=73
r.update_tag();b.context.view_layer.update()
o=sc.objects
assert abs(o['Rack'].rotation_euler.y-1.4*math.atan(6.57*math.radians(-10)))<1.e-5
assert abs(o['RearFlap'].rotation_euler.x-math.radians(20*.65))<1.e-5
assert abs(o['CarrierFL'].location.x+.67*.65)<1.e-6
assert abs(o['SpinFR'].rotation_euler.x+math.radians(73))<1.e-5
d=[f.driver for t in [*o,*b.data.shape_keys]+[m.node_tree for m in b.data.materials if m.node_tree] if t.animation_data for f in t.animation_data.drivers]
assert len(d)==reference['drivers']==535 and all(a.is_valid for a in d)
print('Unpacked Blender OK',len(images),'textures and',len(d),'drivers')
