"""2026-12-26 · Codex。给已打开的 MCL40 空舱临时加入匿名静态手套、前臂和膝腿。
在 MCL40 目录运行 Blender -b MCL40.blend -P source/pov.py -P source/render.py
-- POV:3072 POVWheel:3072。保持零转向与未按下的拨片，不保存覆盖主车。
"""
import bpy
import importlib.util
import math
import sys
import time
from pathlib import Path

import numpy as np
from mathutils import Vector

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
SCENE = bpy.context.scene
TEXTURES = ROOT/'textures'


def local_module(name):
    spec = importlib.util.spec_from_file_location(name, SRC/(name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


previous_bytecode = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True
    grip = local_module('pov_glove')
    tailor = local_module('pov_suit')
finally:
    sys.dont_write_bytecode = previous_bytecode


def colour(code):
    values = np.array(tuple(bytes.fromhex(code)), dtype='f')/255.
    return (*np.where(values < .04045, values/12.92, ((values+.055)/1.055)**2.4), 1.)


def textile(name, base, ink=None, weave=True, gloss=.20, fuzz=.13, bump=.26):
    """丝印沿制版 UV，针织纱线沿毫米 UV。细褶与车缝线使用实体。"""
    mat = bpy.data.materials.new('POV • '+name)
    if not mat.node_tree:
        mat.use_nodes = True
    mat.diffuse_color = colour(base)
    tree = mat.node_tree
    bs = tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = mat.diffuse_color
    bs.inputs['Specular IOR Level'].default_value = gloss
    bs.inputs['Roughness'].default_value = .718
    bs.inputs['Sheen Weight'].default_value = fuzz
    bs.inputs['Sheen Roughness'].default_value = .612
    bs.inputs['Sheen Tint'].default_value = colour('797875')
    bs.location = (549,310)

    def node(kind, x, y):
        item = tree.nodes.new('ShaderNode'+kind)
        item.location = (x,y)
        return item

    def image(file, layer, y):
        uv = node('UVMap', -1190,y)
        uv.uv_map = layer
        tex = node('TexImage', -932,y)
        tex.image = bpy.data.images.load(str(TEXTURES/(file+'.png')), check_existing=True)
        tex.label = file
        tex.interpolation = 'Linear'
        tree.links.new(uv.outputs['UV'], tex.inputs['Vector'])
        return tex

    if weave:
        texture = image('POVWeave', 'Fibre', -46)
        texture.image.colorspace_settings.name = 'Non-Color'
        rgb = node('SeparateColor',-630,-49)
        tree.links.new(texture.outputs['Color'], rgb.inputs['Color'])
        mix = node('MixRGB', -294,329)
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = .86
        mix.inputs[1].default_value = mat.diffuse_color
        if ink:
            art = image(ink,'Cut',381)
            tree.links.new(art.outputs['Color'], mix.inputs[1])
        tree.links.new(rgb.outputs[1], mix.inputs[2])
        pigment = mix.outputs[0]
        if ink!='POVHand':
            # 仅前臂、裤面与腕筒有按衣片几何计算的局部微遮蔽。
            ambient = node('Attribute',-198,925)
            ambient.attribute_name = 'Cloth visibility'
            occlude = node('MixRGB',222,914)
            occlude.blend_type = 'MULTIPLY'
            occlude.inputs[0].default_value = .97
            tree.links.new(pigment,occlude.inputs[1])
            tree.links.new(ambient.outputs['Fac'],occlude.inputs[2])
            pigment = occlude.outputs[0]
        tree.links.new(pigment, bs.inputs['Base Color'])
        tree.links.new(rgb.outputs[2], bs.inputs['Roughness'])
        fold = node('Bump', -119,-156)
        fold.inputs['Distance'].default_value = .00021
        fold.inputs['Strength'].default_value = bump
        tree.links.new(rgb.outputs[0], fold.inputs['Height'])
        normal = fold.outputs['Normal']
        if ink in ('POVHand','POVCuff'):
            # 指背和腕背的丝印比针织物略平，掠射时留有很薄的高光边缘。
            red = node('SeparateColor',-619,384)
            tree.links.new(art.outputs['Color'],red.inputs['Color'])
            level = node('MapRange',-587,654)
            level.inputs['From Min'].default_value = .039
            level.inputs['From Max'].default_value = .47
            tree.links.new(red.outputs[0],level.inputs['Value'])
            mask = level.outputs['Result']
            varnish = node('MixRGB',102,52)
            varnish.inputs[2].default_value = (.515,.515,.515,1.)
            tree.links.new(mask,varnish.inputs[0])
            tree.links.new(rgb.outputs[2],varnish.inputs[1])
            tree.links.new(varnish.outputs[0],bs.inputs['Roughness'])
            for field, low, high, y in (('Specular IOR Level',gloss,.286,712),
                                        ('Sheen Weight',fuzz,.012,473)):
                response = node('MapRange',88,y)
                response.inputs['To Min'].default_value = low
                response.inputs['To Max'].default_value = high
                tree.links.new(mask,response.inputs['Value'])
                tree.links.new(response.outputs['Result'],bs.inputs[field])
            ink_edge = node('Bump',132,-205)
            ink_edge.inputs['Distance'].default_value = .000064
            ink_edge.inputs['Strength'].default_value = .89
            tree.links.new(mask,ink_edge.inputs['Height'])
            tree.links.new(normal,ink_edge.inputs['Normal'])
            normal = ink_edge.outputs['Normal']
        tree.links.new(normal, bs.inputs['Normal'])
    tree.nodes.get('Material Output').location = (906,320)
    return mat


def palette():
    return {
        'hand': textile('knitted glove','1e1f23','POVHand',gloss=.166,fuzz=.154,bump=.382),
        'cuff': textile('gauntlet','191a1d','POVCuff',gloss=.128,fuzz=.119,bump=.318),
        'sleeve': textile('papaya forearm','f46e13','POVForearm',gloss=.15,fuzz=.108,bump=.197),
        'leg': textile('papaya twill','b45011',gloss=.089,fuzz=.098,bump=.248),
        'gusset': textile('suit gusset','242527',gloss=.126,fuzz=.157,bump=.252),
        'knee': textile('knee wrap','212125',gloss=.132,fuzz=.164,bump=.358),
        'piping': textile('binding','14151a',weave=False,gloss=.20,fuzz=.072),
        'topstitch': textile('charcoal thread','4a494a',weave=False,gloss=.22,fuzz=.12),
        'overlock': textile('black flatlock','101116',weave=False,gloss=.108,fuzz=.065),
        'orange': textile('dyed thread','bf4809',weave=False,gloss=.134,fuzz=.094),
        'orange stitch': textile('papaya topstitch','ee792d',weave=False,gloss=.154,fuzz=.115),
        'underarm': textile('undersleeve','13222a',weave=False,gloss=.134,fuzz=.076),
    }


def coords(point):
    return Vector((point[0]*.001, -point[2]*.001, point[1]*.001))


def model(point):
    return np.array((point.x, point.z, -point.y))*1000.


def pov_camera(collection, name, eye, aim, focal, aspect, aperture):
    data = bpy.data.cameras.new(name)
    data.lens = focal
    data.sensor_width = 36.
    data.clip_start = .014
    data.clip_end = 700.
    cam = bpy.data.objects.new(name,data)
    collection.objects.link(cam)
    cam.location = coords(eye)
    cam.rotation_euler = (coords(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam['ratio'] = aspect
    cam['eye_mm'] = eye.tolist()
    cam['optional_POV'] = True
    if aperture:
        data.dof.use_dof = True
        data.dof.focus_distance = (coords(aim)-cam.location).length
        data.dof.aperture_fstop = aperture
        data.dof.aperture_blades = 9
    cam.hide_set(True)
    return cam


def visibility(collection):
    # 只对当前进程注册。临时集合默认关闭，不改原场景的任何网格或灯具。
    # render.py 每次会重置普通网格的 hide_render，因此统一在集合层控制。
    def before(s, *args):
        active = bool(s.camera and s.camera.get('optional_POV'))
        collection.hide_render = not active
        if active:
            print('Optional POV layer •',s.camera.name,flush=True)

    def after(s, *args):
        collection.hide_render = True

    collection.hide_render = True
    collection.hide_viewport = True
    bpy.app.handlers.render_init.append(before)
    bpy.app.handlers.render_complete.append(after)
    bpy.app.handlers.render_cancel.append(after)


def install():
    started = time.monotonic()
    rack = SCENE.objects['Rack']
    vehicle = SCENE.objects['MCL40']
    if 'POV' in SCENE.objects or 'POVWheel' in SCENE.objects:
        raise RuntimeError('当前场景已含 POV 机位，请从空舱主文件单独加载。')
    if any(abs(vehicle.get(k,0))>1.e-5 for k in ('Steer','Upshift','Downshift','Clutch')):
        raise RuntimeError('手套按直行静态握姿裁制，加载时请使用未转向且拨片松开的空舱姿势。')
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    center = model(rack.matrix_world.translation)
    eye = model(SCENE.objects['Driver'].matrix_world.translation)
    collection = bpy.data.collections.new('POV  •  Optional studio')
    SCENE.collection.children.link(collection)
    gear = bpy.data.collections.new('POV  •  Driving kit')
    collection.children.link(gear)
    materials = palette()
    for sign in (-1, 1):
        label = 'L' if sign < 0 else 'R'
        owner = bpy.data.objects.new('POV • '+label,None)
        gear.objects.link(owner)
        owner.empty_display_size = .02
        owner['source'] = 'Static grip • dimensions from evaluated Rack'
        vertices, quads, paths = grip.sculpt(rack, graph, sign)
        art, fibre = grip.unfold(vertices, quads, paths, sign)
        tailor.dress(gear, owner, materials, center, sign, vertices, quads, paths, art, fibre)
        print('POV',label,len(quads),'hand quads',round(time.monotonic()-started,2),flush=True)
    bpy.context.view_layer.update()
    pov_camera(collection,'POV',eye,center+[0.,102.,-4.],12.94,1.875,0.)
    pov_camera(collection,'POVWheel',eye,center+[0.,-5.,34.],46.50,1.68,19.)
    visibility(gear)
    print('POV ready',len(gear.objects),'objects',round(time.monotonic()-started,2),flush=True)


install()
