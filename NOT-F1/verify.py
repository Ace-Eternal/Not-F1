import bpy as b,os
s=b.context.scene
strips=list(s.sequence_editor.strips)
assert len(strips)==40
n=0
for strip in strips:
 if strip.type=='SOUND':
  print(strip.sound.filepath)
  assert strip.sound.filepath.startswith('//') and os.path.exists(b.path.abspath(strip.sound.filepath))
 else:
  assert strip.directory.startswith('//'),strip.directory
  for elem in strip.elements:
   assert os.path.exists(os.path.join(b.path.abspath(strip.directory),elem.filename));n+=1
print(n);assert n==2520
s.frame_set(1297);s.render.filepath='/tmp/nf1297.png';b.ops.render.render(write_still=True)
