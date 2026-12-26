panel=rig['LCD'].children[0];m=panel.active_material;mesh=panel.data
uv=mesh.uv_layers.active
for li,loop in enumerate(mesh.loops):
 v=mesh.vertices[loop.vertex_index].co
 uv.data[li].uv=(.005+.99*(v.x+.062)/.124,.0004+.0547*(v.z+.006)/.064)
t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
tx=t.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(D/'assets/telemetry.png'));tx.image.pack()
mp=t.nodes.new('ShaderNodeMapping');tc=t.nodes.new('ShaderNodeTexCoord')
t.links.new(tc.outputs['UV'],mp.inputs[0]);t.links.new(mp.outputs[0],tx.inputs[0])
t.links.new(tx.outputs[0],bs.inputs['Base Color']);t.links.new(tx.outputs[0],bs.inputs['Emission Color'])
for fr,un in frames():
 mp.inputs['Location'].default_value[1]=(17-max(0,min(17,fr-A)))/18
 k(mp.inputs['Location'],'default_value',fr)
