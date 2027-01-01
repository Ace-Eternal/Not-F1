"""2026-12-26 · Codex。在重开文件上检验大翼承印面的三角对应、刚体运动与油墨覆盖。"""
import json
from pathlib import Path

import bpy
import numpy as np

base = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
objects = scene.objects
root = objects['MCL40']


def corners(obj):
    # 网格面序随归档保存。取每个三角的原始角序，不能将同位置的 UV 接缝合并。
    data = obj.data
    p = np.empty((len(data.vertices), 3), 'f')
    data.vertices.foreach_get('co', p.ravel())
    tri = np.empty(len(data.loops), 'i')
    data.loops.foreach_get('vertex_index', tri)
    assert len(tri) == 3*len(data.polygons)
    return p[tri].reshape(-1, 3, 3).astype(float)


def world(obj, positions):
    mat = np.asarray(obj.matrix_world)
    return positions@mat[:3, :3].T+mat[:3, 3]


def ink_coverage(obj):
    data = obj.data
    material = obj.active_material
    shader = material.node_tree.nodes['Principled BSDF']
    source = shader.inputs['Alpha'].links[0].from_node
    img = source.image
    assert img.packed_file and img.channels == 4 and not obj.visible_shadow
    width, height = img.size
    px = np.empty((height, width, 4), 'f')
    img.pixels.foreach_get(px.ravel())
    j, i = np.where(px[:, :, 3] >= .5)
    points = np.c_[(i+.5)/width, (j+.5)/height]
    triangles = np.empty((len(data.loops), 2), 'f')
    data.uv_layers.active.uv.foreach_get('vector', triangles.ravel())
    count = np.zeros(len(points), 'i')
    for t in triangles.reshape(-1, 3, 2).astype(float):
        keep = np.flatnonzero(((points >= t.min(0)-1e-7) & (points <= t.max(0)+1e-7)).all(1))
        mat = t[1:]-t[0]
        if not len(keep) or abs(np.linalg.det(mat)) < 1e-12:
            continue
        uv = (points[keep]-t[0])@np.linalg.inv(mat)
        count[keep] += (uv.min(1) >= -1e-6) & (uv.sum(1) <= 1.000001)
    return dict(texture=img.name, pixels=int(count.size), uncovered=int((count == 0).sum()),
                shared_edge_or_overlap=int((count > 1).sum()))


def check(obj):
    k, j = map(int, obj['printed_on'].split('.'))
    rear = k == 1
    assert obj.parent == objects['RearFlap' if rear else 'Chassis']
    host = []
    for part in objects:
        if part.get('source_index') != k or part.parent != obj.parent:
            continue
        if f'{j:03d}' not in part['components'].split(','):
            continue
        data = part.data
        ids = np.empty(len(data.polygons), 'i')
        data.attributes['component'].data.foreach_get('value', ids)
        host.append(world(part, corners(part)[ids == j]))
    host = np.concatenate(host)
    flat = corners(obj)
    initial = world(obj, flat)
    # 承印面的三个角须与图层的三个角按同一顺序一一对应，允许定向薄层偏移。
    offset_mm = [0, .05, .152] if rear else [.16 if obj.name.endswith(' L') else -.16, 0, 0]
    ref = initial-np.array(offset_mm)*.001
    choices = host.mean(1)
    indices = [np.linalg.norm(choices-v, axis=1).argmin() for v in ref.mean(1)]
    matched = host[indices]
    error = float(np.linalg.norm(matched-ref, axis=-1).max()*1e6)
    assert error < 1. and len(set(indices)) == len(flat), (obj.name, error)
    n = np.cross(matched[:, 1]-matched[:, 0], matched[:, 2]-matched[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None]
    gap = n@offset_mm
    assert min(gap) > .040, (obj.name, min(gap))
    reference = np.linalg.norm(initial-np.roll(initial, 1, axis=1), axis=-1)
    prior = root['Aero']
    start = np.array(obj.parent.matrix_world)
    error_motion = 0.
    deviation = 0.
    try:
        for value in np.linspace(0., 1., 21):
            root['Aero'] = float(value)
            root.update_tag()
            bpy.context.view_layer.update()
            expected = np.asarray(obj.parent.matrix_world)@np.linalg.inv(start)
            delta = world(obj, flat)
            err = np.linalg.norm(delta-(initial@expected[:3, :3].T+expected[:3, 3]), axis=-1)
            length = np.linalg.norm(delta-np.roll(delta, 1, axis=1), axis=-1)
            error_motion = max(error_motion, float(err.max()*1e6))
            deviation = max(deviation, float(abs(length-reference).max()*1e6))
        displacement = float(np.linalg.norm(delta-initial, axis=-1).max()*1000)
        assert error_motion < 1. and deviation < 1. and ((displacement > 1.) if rear else displacement < .001)
    finally:
        root['Aero'] = prior
        root.update_tag()
        bpy.context.view_layer.update()
    coverage = ink_coverage(obj)
    assert not coverage['uncovered'] and coverage['pixels'] > 10000, coverage
    return dict(parent=obj.parent.name, triangles=len(flat), source=f'{k}.{j}', match_error_um=error,
                min_normal_gap_mm=float(min(gap)), full_travel_mm=displacement, states=21,
                movement_error_um=error_motion, edge_length_error_um=deviation, ink=coverage)


report = {}
for obj in objects:
    if obj.get('printed_on') in ('03.001', '01.012'):
        report[obj.name] = check(obj)
        print(obj.name, report[obj.name], flush=True)
assert len(report) == 3
(base/'checks/wing-ink.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf8')
