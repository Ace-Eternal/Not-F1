"""Headless studio inspection of the steering wheel, gear and cockpit.
Examples (in project root):
  SHOTS=Wheel,Reverse /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P RB14/source/crew/survey.py
  CAR=RB14D SHOTS=Eye,Crown,Portrait WIDTH=2000 SAMPLES=48 ...
"""
from pathlib import Path
import os,sys,numpy as np

crew_src=Path(__file__).resolve().parent
__file__=str(crew_src.parent/"build.py")
s=Path(__file__).read_text()
exec(compile(s.split("for key in ['Sidewall'")[0],__file__,"exec"),globals())
from crew.build_crew import build as build_crew
mods=os.getenv("PARTS","").split(",") if os.getenv("PARTS") else None
if os.getenv("BODY"):
    group("RearFlap",(0,.957,2.239),"Chassis")
    material("Beacon","dbf423",.075,.415)
    part("shell.py")
build_crew(globals(),variant=variant,wheel=(0,.590,-.634),rig=os.getenv("RIG","0")=="1",parts=mods)
root["Steer"]=float(os.getenv("STEER","0"))
root["Aero"]=float(os.getenv("DRS","0"))
root["Upshift"]=float(os.getenv("SHIFT","0"))
root["RPM"]=float(os.getenv("RPM","3800"))
root.update_tag()
bpy.context.view_layer.update()
if os.getenv("CHECK"):
    f=crew_src/"clearance.py"
    exec(compile(f.read_text(),str(f),"exec"),globals())
print("CREW",variant,len(scene.objects),sum(len(obj.data.loop_triangles) for obj in scene.objects if obj.type=="MESH"),flush=True)
if not os.getenv("SHOTS"):raise SystemExit(0)
s=(SRC/"stage.py").read_text()
exec(compile(s.split("mat='Basalt")[0],str(SRC/"stage.py"),"exec"),globals())
s=bpy.context.scene
if os.getenv("GPU"):
    p=bpy.context.preferences.addons["cycles"].preferences
    try:
        p.compute_device_type="METAL";p.refresh_devices()
        for device in p.devices:device.use=device.type=="METAL"
        if any(d.use for d in p.devices):s.cycles.device="GPU"
    except Exception as exc:print("Cycles CPU fallback",exc)
s.cycles.samples=int(os.getenv("SAMPLES","8"))
s.cycles.use_denoising=True
s.cycles.max_bounces=5
s.render.resolution_x=int(os.getenv("WIDTH","1100"))
if os.getenv('STUDY_LIGHT','1')=='1':
    area("Brow • softbox",(-.55,1.42,-.17),(0,.614,-.622),(.44,.8),13,(.91,.955,1))
    area("Visor • reflection",(.26,.97,-1.45),(0,.801,-.315),(.96,.032),2,(1,.929,.85),(1,0,0))
    area("Cockpit • bounce",(.143,.882,-.289),(0,.612,-.634),(.37,.18),1.28,(.89,.923,1))
bounce=area("Inspection • inner tub",(-.032,.611,-.508),(-.207,.512,-.669),(.172,.125),.41,(.9,.95,1),(0,1,0))
def lens(name,eye,aim,mm,ratio=1.57,ortho=None):
    b=bpy.data.cameras.new(name)
    camera=bpy.data.objects.new(name,b)
    s.collection.objects.link(camera)
    b.lens=mm;b.clip_start=.003;b.clip_end=90
    camera.location=conv(eye);camera.rotation_euler=(conv(aim)-camera.location).to_track_quat("-Z","Y").to_euler()
    if ortho:b.type="ORTHO";b.ortho_scale=ortho
    s.render.resolution_y=round(s.render.resolution_x/ratio);s.camera=camera
    s.render.filepath=str(ROOT/"crew"/"checks"/(variant+"-"+os.getenv("LABEL","")+name+".png"))
def photograph(name):
    bounce.hide_render=name not in ("Cutoff","Empty")
    bounce.data.energy=.43 if name=="Cutoff" else .94
    root["Steer"]=float({"LeftLock":-18,"RightLock":18}.get(name,os.getenv("STEER","0")))
    root["Aero"]=1. if name=="Reach" else float(os.getenv("DRS","0"))
    root["Upshift"]=1. if name=="Pull" else float(os.getenv("SHIFT","0"))
    root["Clutch"]=1. if name=="Clutch" else 0.
    root.update_tag()
    bpy.context.view_layer.update()
    for obj in scene.objects:
        if obj.type!="MESH":continue
        owner=obj.parent
        under=set()
        while owner:
            under.add(owner.name)
            owner=owner.parent
        if name in ("Wheel","Reverse","Macro","Oblique"):show="Rack" in under and "Gloves" not in under
        elif name in ("Crown","Portrait","Helmet","HelmetL","HelmetR","HelmetRear"):show="Helmet" in under
        elif name in ("Eye","Lock","Card","Grip","Hands","LeftLock","RightLock"):show="Helmet" not in under and "SuitTorso" not in under
        elif name=="Empty":show=not bool({"Pilot","Gloves"}.intersection(under))
        elif name=="Cutoff":show=not bool({"Pilot","Rack"}.intersection(under))
        elif name in ("Release","Reach","Pull","Clutch"):show="Rack" in under
        elif name=="Harness":show="SuitTorso" in under
        elif name=="Gauntlet":show=bool({"Rack","SleeveL","SleeveR"}.intersection(under))
        else:show=True
        obj.hide_render=not show
    setups={
        "Wheel":((0,.643,-.032),(0,.588,-.634),66,1.43),
        "Reverse":((.172,.808,-1.088),(0,.595,-.655),51,1.43),
        "Macro":((.18,.683,-.465),(.034,.589,-.62),49,1.63),
        "Oblique":((.104,.761,-.004),(0,.588,-.634),70,1.43),
        "Eye":((0,.779,-.286),(0,.592,-.634),31,1.78),
        "Lock":((0,.8,-.245),(0,.592,-.634),30,1.78),
        "Grip":((.058,.737,-.402),(.101,.584,-.588),42,1.33),
        "Hands":((.02,.888,-.289),(0,.579,-.607),38,1.4),
        "Card":((.041,.707,-.493),(-.196,.546,-.7),36,1.53),
        "Crown":((.0001,1.77,-.293),(0,.778,-.288),93,1.04),
        "Portrait":((.441,1.135,-.908),(0,.771,-.289),59,1.24),
        "Helmet":((0,.762,-1.15),(0,.76,-.289),84,1.14),
        "HelmetL":((-.98,.777,-.3),(0,.758,-.3),96,1.12),
        "HelmetR":((.98,.777,-.3),(0,.758,-.3),96,1.12),
        "HelmetRear":((0,.781,.61),(0,.767,-.3),93,1.12),
        "Seat":((-.49,1.3,-.646),(0,.482,-.393),33,1.46),
        "Empty":((.087,1.711,-.257),(0,.5,-.408),37,1.36),
        "Top":((.005,1.922,-.42),(0,.512,-.432),41,1.35),
        "Halo":((-.84,1.11,-1.297),(0,.75,-.311),69,1.62),
        "Frame":((-.013,.843,-1.387),(0,.753,-.318),68,1.45),
        "Elevation":((-2.984,.74,-.42),(0,.72,-.385),92,2.1),
        "LeftLock":((0,.788,-.235),(0,.59,-.634),25,1.55),
        "RightLock":((0,.788,-.235),(0,.59,-.634),25,1.55),
        "Cutoff":((.011,.554,-.544),(-.205,.520,-.636),28,1.56),
        "Harness":((-.37,.694,-.996),(0,.445,-.338),46,1.26),
        "Gauntlet":((.142,.958,-.163),(0,.566,-.562),44,1.51),
        **{k:((.281,.688,-.917),(.092,.598,-.65),54,1.51) for k in ("Release","Reach","Pull","Clutch")}
    }
    lens(name,*setups[name])
    bpy.ops.render.render(write_still=True)
    print("EXPOSED",name,flush=True)
for shot in os.environ["SHOTS"].split(","):photograph(shot)

