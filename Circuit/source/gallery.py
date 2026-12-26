"""Render the saved cameras of ValeDourado.blend. No scene edits saved.
VD_DEVICE=METAL or OPTIX selects a local Cycles compute device. The default
uses CPU. VD_VIEWS=AB records only the valley and the driver's camera.
"""
from pathlib import Path
import bpy
import os
import time

DEST=Path(os.getenv('VD_OUTPUT',str(Path(__file__).resolve().parents[1]/'previews')))
DEST.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
device=os.getenv('VD_DEVICE','CPU').upper()
scene.cycles.device='CPU'
if device!='CPU':
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type=device
    available=prefs.get_devices_for_type(device)
    for d in available:
        d.use=d.type==device
    if not any(d.use for d in available):
        raise RuntimeError('No Cycles device of type '+device)
    scene.cycles.device='GPU'
files={
    'A':'ValeDourado','B':'W11-driver','C':'W11-grid','D':'Pit-lane',
    'E':'Vila-da-Serra','F':'Lago','G':'Pedra-Branca','H':'Track-plan','I':'Paddock',
    'J':'Box-12','K':'Pit-entry','L':'Bosque','M':'Canopy','N':'Forest-floor',
    'O':'Fern-bank','P':'Mossy-stump'
}
scene.render.engine='CYCLES'
scene.cycles.samples=int(os.getenv('VD_SAMPLES','48'))
scene.cycles.use_denoising=True
scene.render.resolution_x=int(os.getenv('VD_WIDTH','2560'))
scene.render.resolution_y=round(scene.render.resolution_x*9/16)
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.use_persistent_data=True
scene.render.film_transparent=False
start=time.monotonic()
neutral=scene.view_settings.exposure
for key in os.getenv('VD_VIEWS','ABCDEFGHIJKLMNOP').replace(',',''):
    scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(key+' • '))
    scene.view_settings.exposure=neutral+scene.camera.get('meter_ev',0.)
    scene.render.filepath=str(DEST/(files[key]+'.png'))
    bpy.ops.render.render(write_still=True)
    print(scene.camera.name,'%.2f s'%(time.monotonic()-start),scene.render.filepath,flush=True)
