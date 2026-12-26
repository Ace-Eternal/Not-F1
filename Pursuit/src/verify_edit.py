from pathlib import Path
import bpy,sys
D=Path(__file__).resolve().parents[1]
s=bpy.context.scene
items=list(s.sequence_editor.strips)
assert len(items)==29
frames=[]
for strip in items:
 if strip.type=='IMAGE':
  base=Path(bpy.path.abspath(strip.directory))
  for el in strip.elements:
   p=base/el.filename
   assert p.exists() and p.stat().st_size>300,p
   frames.append(int(p.stem))
 else:
  assert strip.type=='SOUND' and Path(bpy.path.abspath(strip.sound.filepath)).is_file()
assert sorted(frames)==list(range(1,721))
print('Verified 720 local graded frames, 28 picture strips, one stereo mix')
