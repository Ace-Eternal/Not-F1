import bpy,collections
s=bpy.context.scene
print([(key,[x.identifier for x in s.cycles.bl_rna.properties[key].enum_items]) for key in dir(s.cycles) if 'texture_limit' in key])
print([(k,getattr(s.render,k)) for k in dir(s.render) if 'simplify' in k])
print('Sizes',collections.Counter([tuple(i.size) for i in bpy.data.images if i.users>0]).most_common(16))
print('Mpix',sum(i.size[0]*i.size[1] for i in bpy.data.images if i.users>0)*1e-6)
