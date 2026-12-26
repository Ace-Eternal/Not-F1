from pathlib import Path
import bpy,re
D=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='NOT F1  /  ROUGH CUT'
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.fps=24;s.render.fps_base=1
s.render.use_sequencer=True;s.render.use_compositing=False;s.frame_start=1;s.frame_end=2520
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
s.render.image_settings.file_format='PNG';s.render.filepath='//exports/'
seq=s.sequence_editor_create()
rows=re.findall(r'^\|([A-Z]\d\d)\|\d+–\d+\|(\d+)–(\d+)\|([^|]+)',(D/'拍摄脚本.md').read_text(),re.M)
assert len(rows)==39
for j,(k,start,end,desc) in enumerate(rows):
 a=int(start);z=int(end);label=k+'  '+desc[:18]
 s.timeline_markers.new(label,frame=a)
 strip=seq.strips.new_image(label,str(D/'edit'/f'{a:04}.jpg'),channel=2+(j%2),frame_start=a,fit_method='ORIGINAL')
 for n in range(a+1,z+1):strip.elements.append(f'{n:04}.jpg')
 strip.frame_final_duration=z-a+1
 strip.color_tag='COLOR_0'+str('HTAGRE'.index(k[0])+1)
 strip.select=False
 assert strip.frame_final_start==a and strip.frame_final_end==z+1
sound=seq.strips.new_sound('NOT F1 • Temp mix',str(D/'rough.wav'),channel=1,frame_start=1)
sound.frame_final_duration=2520;sound.select=False
s.frame_set(1297)
area=max(bpy.context.screen.areas,key=lambda a:a.width*a.height)
area.type='SEQUENCE_EDITOR';area.spaces.active.view_type='SEQUENCER_PREVIEW'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'NOT-F1-Edit.blend'),compress=True,relative_remap=True)
print('Edit',len(seq.strips),s.frame_start,s.frame_end)
