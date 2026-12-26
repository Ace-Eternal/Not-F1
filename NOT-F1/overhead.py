from pathlib import Path
D=Path(__file__).resolve().parent
code=(D/'race.py').read_text().split('for i in range(47*8')[0]
exec(code)
s.collection.children.unlink(world)
frame(54)
cam.data.type='ORTHO';cam.data.ortho_scale=43
def material(name,color):
 mat=b.data.materials.new(name);mat.use_nodes=True
 bs=next(x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=.71
 return mat
roadmat=material('track',(.072,.076,.083));white=material('ivory',(.76,.74,.69));black=material('rubber',(.012,.014,.017));edge=material('edge',(.15,.16,.18));red=material('red',(.61,.046,.01))
tree=roadmat.node_tree
tex=tree.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=3
co=tree.nodes.new('ShaderNodeTexCoord');tree.links.new(co.outputs['Object'],tex.inputs[0])
ramp=tree.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.027,.03,.036,1);ramp.color_ramp.elements[1].color=(.135,.14,.15,1)
tree.links.new(tex.outputs[0],ramp.inputs[0]);tree.links.new(ramp.outputs[0],next(x for x in tree.nodes if x.type=='BSDF_PRINCIPLED').inputs[0])
root=b.data.objects.new('road',None);s.collection.objects.link(root)
def box(x,y,z,w,l,h,m):
 mesh=b.data.meshes.new('strip')
 mesh.from_pydata([(i*w/2,j*l/2,k*h/2) for i in [-1,1] for j in [-1,1] for k in [-1,1]],[],[(1,5,7,3),(0,2,6,4),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)])
 o=b.data.objects.new('strip',mesh);s.collection.objects.link(o);o.location=(x,y,z);o.data.materials.append(m);o.parent=root
box(0,0,-.105,22,180,.2,roadmat)
for side in [-1,1]:
 box(side*6.34,0,.001,.12,175,.002,white)
 box(side*7.7,0,.42,.4,175,.84,edge)
 box(side*7.7,0,.85,.16,175,.03,white)
 for j in range(-9,10):
  box(side*7,4*j,.008,1.12,4,.01,white if j%2 else red)
 for j in range(9):
  y=-3.5-9*j-(4.5 if side==1 else 0)
  box(side*2.57,y,.003,2.4,.085,.003,white)
  for k in [-1,1]:box(side*2.57+k*1.2,y-.58,.003,.085,1.2,.003,white)
for j in range(24):
 for k in range(2):box((j-11.5)*.5,k*.5-.25,.003,.5,.5,.004,white if (j+k)%2 else black)
for i in [1,96]:
 root.location.y=(49-i)*26/24;root.keyframe_insert(data_path='location',frame=i)
for fc in root.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_start=1;s.frame_end=96;r.filepath=str(D/'rough/a');r.use_motion_blur=False;r.motion_blur_shutter=.32
b.ops.render.render(animation=True)
