"""2026-12-26 · Codex。Blender 离线方向盘装配验证。
以 MCL_MODULES=controls,rig 运行 build.py 后用第二个 -P 参数运行本文件。
读原始三角形编号及节点关系，不保存或更改整车。
"""
import csv
import json
from collections import Counter
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
OBJECTS = bpy.data.objects
RACK = OBJECTS['Rack']
bpy.context.view_layer.update()
PARTS = [o for o in RACK.children_recursive if o.type == 'MESH']
NODES = {o.name: o for o in RACK.children if o.type == 'EMPTY'}
AXES = json.loads((ROOT/'checks/axes.json').read_text(encoding='utf-8'))


def check_ledger():
    # 对原三角形的材料、岛、总数进行双重核算。表格中的保留行还要与实物网格逐面对应。
    with (ROOT/'checks/controls-ownership.csv').open(encoding='utf-8-sig') as source:
        rows = list(csv.DictReader(source))
    expected, retained = Counter(), Counter()
    for row in rows:
        key = int(row['material']), int(row['island'])
        expected[key] += int(row['triangles'])
        if row['action'] == '保留':
            retained[key] += int(row['triangles'])
    total, triangles = Counter(), set()
    uv_sets = {}
    uv_errors = []
    for obj in PARTS:
        if 'source_index' not in obj:
            continue
        k = int(obj['source_index'])
        attrs = obj.data.attributes
        assert all(name in attrs for name in ('source_triangle', 'component', 'source_vertex', 'source_normal'))
        if k not in uv_sets:
            with np.load(ROOT/f'work/{k:02d}.npz') as source:
                uv_sets[k] = source['uv']
        data = obj.data
        saved = data.uv_layers.get('Source UV') or data.uv_layers.active
        tex = np.asarray([list(p.vector) for p in saved.uv])
        orig = np.asarray([p.value for p in attrs['source_vertex'].data])
        corners = np.asarray([p.vertex_index for p in data.loops])
        uv_errors.append(float(np.max(abs(tex-uv_sets[k][orig[corners]]))))
        for original_id, island in zip(attrs['source_triangle'].data, attrs['component'].data):
            triangle = (k, original_id.value)
            assert triangle not in triangles, ('多重保留', triangle)
            triangles.add(triangle)
            total[k, island.value] += 1
    assert retained == total, (retained-total, total-retained)
    actual = Counter()
    for k in (15, *range(18, 27)):
        with np.load(ROOT/f'work/{k:02d}.npz') as source:
            for j in source['index']:
                if k != 15 or int(j) == 1:
                    actual[k, int(j)] += 1
    assert expected == actual, (expected-actual, actual-expected)
    assert max(uv_errors) < 1e-6, max(uv_errors)
    return {'all_source_triangles': sum(actual.values()), 'retained': len(triangles),
            'cleaned_or_replaced': sum(actual.values())-len(triangles),
            'source_uv_max_abs_error': max(uv_errors),
            'by_action': dict(sum_action(rows))}


def sum_action(rows):
    grouped = Counter()
    for row in rows:
        category = row['action']
        if row['component'] == 'Overlapping coarse shell removed':
            category = '去除重叠简化网格'
        grouped[category] += int(row['triangles'])
    return grouped


def check_controls():
    centre = RACK.matrix_world.translation
    assert np.allclose([centre.x, centre.z, -centre.y], AXES['rack'], atol=1e-6)
    expected = set('LCD PaddleL PaddleR ClutchL ClutchR Rocker ToggleL ToggleR'.split())
    expected.update('Button'+tag for tag in 'B Red X N PLS Cancel Amber C Step10 Step1'.split())
    expected.update('Selector'+tag for tag in 'LMR')
    expected.update('Thumb'+location+tag for location in ('Upper', 'Inner', 'Lower') for tag in 'LR')
    expected.update('Marshal'+tag+str(i) for tag in 'LR' for i in range(3))
    expected.update(f'Rev{i:02}' for i in range(15))
    assert expected.issubset(NODES), expected-set(NODES)
    for key in expected:
        assert NODES[key].parent == RACK and len(NODES[key].children), key
    lcd, = NODES['LCD'].children
    assert lcd.active_material.name == 'Telemetry'
    uv = np.asarray([list(x.vector) for x in lcd.data.uv_layers.active.uv])
    assert np.allclose(uv.min(0), 0) and np.allclose(uv.max(0), 1)
    xy = np.asarray([(v.co.x, v.co.z) for v in lcd.data.vertices])
    coords = (xy-xy.min(0))/np.ptp(xy, axis=0)
    assert np.allclose(uv, coords[[loop.vertex_index for loop in lcd.data.loops]], atol=1e-5)
    img = bpy.data.images['SWTelemetry.png']
    assert tuple(img.size) == (1024, 592)
    assert abs(np.ptp(xy[:, 0])/np.ptp(xy[:, 1])-1024/592) < .08
    assert np.all(np.diff([NODES[f'Rev{i:02}'].location.x for i in range(15)]) > 0)
    assert all(np.all(np.diff([NODES['Marshal'+s+str(i)].location.z for i in range(3)]) > 0) for s in 'LR')
    revs = []
    for i in range(15):
        lamp = NODES[f'Rev{i:02}']
        assert lamp['rpm_example'] == 9300+i*200
        label = f'SW • Rev {i:02} '+('Green', 'Red', 'Blue')[i//5]
        obj, = [x for x in lamp.children if x.active_material.name == label]
        shader, = [n for n in obj.active_material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
        revs.append(shader.inputs['Emission Strength'].default_value > 1)
    assert revs == [True]*10+[False]*5
    return {'named_nodes': len(expected), 'mesh_objects': len(PARTS),
            'rack_glTF_m': AXES['rack'], 'lift_m': AXES['lift'],
            'instanced_triangles': sum(len(o.data.loop_triangles) for o in PARTS),
            'lcd': {'size': list(img.size), 'uv': [uv.min(0).tolist(), uv.max(0).tolist()]},
            'rev_lamps_lit': sum(revs), 'rpm_example': 11140, 'marshal_lamps': 6}


def surface(objects, transform=None):
    transform = transform or Matrix.Identity(4)
    verts, faces = [], []
    for obj in objects:
        base = len(verts)
        world = transform @ obj.matrix_world
        verts.extend(world @ v.co for v in obj.data.vertices)
        faces.extend([base+i for i in f.vertices] for f in obj.data.loop_triangles)
    assert verts and faces
    return BVHTree.FromPolygons(verts, faces, all_triangles=True), verts


def check_motion():
    # 三角面接触计数用于筛查超出支座附近的穿插，实际操作力及机械行程不在演示范围内。
    fixed = ('SW • moulded carbon pan', 'SW • carbon grip return', 'SW • elastomer grip',
             'SW • rear cap', 'SW • rear toggle lever', 'SW • clutch signal loop',
             'SW • quick release case', 'SW • ring • hand rim', 'SW • lower rocker')
    solids = [o for o in PARTS if o.name.startswith(fixed)]
    stationary = [(obj.name, surface([obj])[0]) for obj in solids]
    motion = {}
    for name in ('PaddleL', 'PaddleR', 'ClutchL', 'ClutchR'):
        node = NODES[name]
        pivot = node.matrix_world.translation
        axis = node.matrix_world.to_3x3() @ Vector((0, 0, 1))
        travel = node['travel_rad']
        moving = list(node.children)
        _, rest = surface(moving)
        poses = []
        for fraction in np.linspace(0, 1, 9):
            rotation = Matrix.Rotation(travel*float(fraction), 4, axis)
            transform = Matrix.Translation(pivot) @ rotation @ Matrix.Translation(-pivot)
            mesh, points = surface(moving, transform)
            contacts = {}
            for fixed_name, tree in stationary:
                pairs = mesh.overlap(tree)
                if pairs:
                    contacts[fixed_name] = len(pairs)
            assert not contacts, ('拨杆与外部结构接触', name, fraction, contacts)
            delta = [b-a for a, b in zip(rest, points)]
            along_z = max(-d.y for d in delta)
            poses.append({'fraction': float(fraction), 'toward_driver_mm': round(along_z*1000, 3),
                          'contact_pairs': contacts})
        assert all(a['toward_driver_mm'] < b['toward_driver_mm'] for a, b in zip(poses, poses[1:]))
        assert 2 < poses[-1]['toward_driver_mm'] < 16
        motion[name] = {'pivot_glTF_m': [round(v, 6) for v in (pivot.x, pivot.z, -pivot.y)],
                        'travel_rad': round(travel, 6), 'samples': poses}
    return motion


def check_drivers():
    # 同时覆盖第一、最后开灯边界和满行程，最后还原车模初始状态。
    root = OBJECTS['MCL40']
    if 'RPM' not in root:
        return {'tested': False, 'reason': '组件检查未载入 rig.py'}
    reset = {name: root[name] for name in ('Steer', 'Upshift', 'Downshift', 'Clutch', 'RPM')}
    data = {}

    def pose(rpm, steer, up, down, clutch):
        for field, value in zip(('RPM', 'Steer', 'Upshift', 'Downshift', 'Clutch'), (rpm, steer, up, down, clutch)):
            root[field] = float(value)
        root.update_tag()
        bpy.context.view_layer.update()

    try:
        for rpm in (0, 9299, 9300, 11140, 12099, 12100, 15000):
            pose(rpm, 0, 0, 0, 0)
            lamps = []
            for i in range(15):
                label = f'SW • Rev {i:02} '+('Green', 'Red', 'Blue')[i//5]
                tree = bpy.data.materials[label].node_tree
                shader, = [n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED']
                lamps.append(shader.inputs['Emission Strength'].default_value > 1)
            assert lamps == [rpm >= 9300+200*i for i in range(15)]
            data[str(rpm)] = sum(lamps)
        for steer, up, down, clutch in ((-18, 0, 1, 0), (18, 1, 0, 1), (0, .5, .5, .5)):
            pose(11140, steer, up, down, clutch)
            assert abs(RACK.rotation_euler.y-OBJECTS['Column'].rotation_euler.y) < 1e-6
            assert abs(RACK.rotation_euler.y-1.4*np.arctan(6.57*np.radians(steer))) < 1e-6
            for label, value in (('PaddleL', down), ('PaddleR', up), ('ClutchL', clutch), ('ClutchR', clutch)):
                assert abs(NODES[label].rotation_euler.z-value*NODES[label]['travel_rad']) < 1e-6
    finally:
        for field, value in reset.items():
            root[field] = value
        root.update_tag()
        bpy.context.view_layer.update()
    return {'tested': True, 'rpm_to_lit': data, 'steer_degrees': [-18, 18, 0], 'column_coherent': True}


report = {'date': '2026-12-27', 'author': 'Codex', 'blender': bpy.app.version_string, 'source': check_ledger(),
          'assembly': check_controls(), 'motion': check_motion(), 'drivers': check_drivers()}
out = ROOT/'checks/controls.json'
out.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print('MCL40 controls', report['source'], report['assembly'], flush=True)
print('MCL40 controls motion', {k: v['samples'][-1] for k, v in report['motion'].items()}, flush=True)
print('MCL40 controls drivers', report['drivers'], flush=True)
