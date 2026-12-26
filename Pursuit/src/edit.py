"""Assemble an editable preview timeline in Blender 5.2, with the same timing as the MP4."""
from pathlib import Path
import bpy,sys
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
from timeline import cuts
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='The Pursuit  /  EDIT   •   24 fps'
s.render.resolution_x=768;s.render.resolution_y=432;s.render.resolution_percentage=100;s.render.fps=24;s.render.fps_base=1
s.render.use_sequencer=True;s.render.use_compositing=False;s.frame_start=1;s.frame_end=720
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
s.render.image_settings.file_format='PNG';s.render.filepath='//exports/'
bpy.context.preferences.filepaths.save_version=0
seq=s.sequence_editor_create()
for index,(name,(model,a,b)) in enumerate(cuts.items()):
 label=f'{index+1:02}   {model}   /   {name.upper()}'
 s.timeline_markers.new(label,frame=a)
 # ORIGINAL fits the camera gate at 1:1, preserving the letterbox.
 first=D/'edit'/f'{a:04}.png'
 strip=seq.strips.new_image(label,str(first),channel=2+(index%2),frame_start=a,fit_method='ORIGINAL')
 for n in range(a+1,b+1):strip.elements.append(f'{n:04}.png')
 strip.frame_final_duration=b-a+1;strip.color_tag={'W11':'COLOR_05','RB20':'COLOR_06','MP421':'COLOR_01','X01':'COLOR_03','title':'COLOR_04'}[model]
 strip['source']='//shots/'+name+'.blend'
 strip.select=False
 assert strip.frame_final_start==a and strip.frame_final_end==b+1
sound=seq.strips.new_sound('Stereo   /   The Pursuit',str(D/'audio/Mix.wav'),channel=1,frame_start=1)
sound.frame_final_duration=720;sound.select=False
s.frame_set(541)
area=max(bpy.context.screen.areas,key=lambda a:a.width*a.height)
area.type='SEQUENCE_EDITOR';area.spaces.active.view_type='SEQUENCER_PREVIEW'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'The-Pursuit-Edit.blend'),compress=True,relative_remap=True)
print('Edit',len(seq.strips),s.frame_start,s.frame_end)
