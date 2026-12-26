"""Install the gallery's original, model-derived prints and staircase markers."""
import bpy as b, json, sys,os
from pathlib import Path
from math import radians,pi
from mathutils import Vector,Matrix
H=Path(__file__).resolve().parents[1]
def install():
    s=b.context.scene
    group=b.data.collections.new('05   /   Wayfinding')
    s.collection.children.link(group)
    brass=b.data.materials.new('Anodised return')
    brass.use_nodes=True
    bs=brass.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.25,.147,.054,1);bs.inputs['Metallic'].default_value=.74
    for entry in json.loads((H/'src/panels.json').read_text()):
        key=entry['name'];x,h,z=entry['pos']
        a=radians(entry['yaw'])
        w,d=entry['width'],entry['height']
        m=b.data.materials.new('Backlit film   /   '+key)
        m.use_nodes=True;tree=m.node_tree
        t=tree.nodes.new('ShaderNodeTexImage')
        t.image=b.data.images.load(str(H/'assets'/(key+'.webp')));t.image.pack()
        t.location=(-611,90)
        surface=tree.nodes.get('Principled BSDF')
        tree.links.new(t.outputs['Color'],surface.inputs['Base Color'])
        tree.links.new(t.outputs['Color'],surface.inputs['Emission Color'])
        surface.inputs['Emission Strength'].default_value=.86
        surface.inputs['Roughness'].default_value=.31
        m.cycles.emission_sampling='NONE'
        loc=Vector((x,-z,h))
        b.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=(pi/2,0,a))
        panel=b.context.object;panel.name='Print   /   '+key
        panel.scale=(w,d,1);panel.data.materials.append(m)
        b.ops.mesh.primitive_cube_add(size=1,location=loc+Matrix.Rotation(a,3,'Z')@Vector((0,.045,0)),rotation=(0,0,a))
        frame=b.context.object;frame.name='Frame   /   '+key
        frame.scale=(w+.04,.087,d+.04);frame.data.materials.append(brass)
        for ob in (panel,frame):
            for c in list(ob.users_collection):c.objects.unlink(ob)
            group.objects.link(ob)
    b.ops.object.select_all(action='DESELECT')
if __name__=='__main__':
    assert '05   /   Wayfinding' not in b.data.collections
    install()
    b.context.preferences.filepaths.save_version=0
    tmp=H/'Reframed.blend'
    b.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True)
    tmp.replace(H/'Vale-Dourado.blend')
