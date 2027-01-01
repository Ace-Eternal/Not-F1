"""2026-12-26 · Codex。复用 W17/game/prepare.py 的双面 Embree 遮蔽，保留 GLB 原几何、纹理与层级。"""
import argparse
import copy
import hashlib
import json
import os
import struct
import time
from pathlib import Path

os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['TBB_NUM_THREADS'] = '2'


def limit_bake_cores():
    # 本进程与 Cycles 共用工作站。Embree 可能用 TBB 启动工作线程，因此在载入它前就限定两个逻辑处理器。
    if os.name == 'nt':
        import ctypes as c
        kernel = c.WinDLL('kernel32', use_last_error=True)
        handle = c.c_void_p(-1)
        old, system = c.c_size_t(), c.c_size_t()
        if not kernel.GetProcessAffinityMask(handle, c.byref(old), c.byref(system)):
            raise c.WinError(c.get_last_error())
        available = [i for i in range(old.value.bit_length()) if old.value & (1 << i)]
        chosen = available[::2][:2]
        if not kernel.SetProcessAffinityMask(handle, c.c_size_t(sum(1 << i for i in chosen))):
            raise c.WinError(c.get_last_error())
        return chosen
    if hasattr(os, 'sched_getaffinity'):
        chosen = sorted(os.sched_getaffinity(0))[:2]
        os.sched_setaffinity(0, chosen)
        return chosen


BAKE_CORES = limit_bake_cores() if __name__ == '__main__' else None
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'work/web'
LIGHTS = Path(__file__).with_name('softboxes.json')
TYPES = {5126:'<f4', 5125:'<u4', 5123:'<u2', 5121:'u1', 5120:'i1', 5122:'<i2'}
SIZES = {'VEC2':2, 'VEC3':3, 'VEC4':4, 'SCALAR':1}


def read_attribute(doc, blob, index):
    a = doc['accessors'][index]
    v = doc['bufferViews'][a['bufferView']]
    n, dtype = SIZES[a['type']], np.dtype(TYPES[a['componentType']])
    values = np.ndarray((a['count'], n), dtype=dtype, buffer=blob,
                        offset=v.get('byteOffset', 0) + a.get('byteOffset', 0),
                        strides=(v.get('byteStride', n*dtype.itemsize), dtype.itemsize))
    if a.get('normalized'):
        return np.maximum(-1., values.astype('f') / np.iinfo(dtype).max)
    return values


def local_matrix(node):
    if 'matrix' in node:
        return np.asarray(node['matrix']).reshape(4, 4).T
    matrix = np.eye(4)
    if 'rotation' in node:
        matrix[:3, :3] = Rotation.from_quat(node['rotation']).as_matrix()
    if 'scale' in node:
        matrix[:3, :3] *= node['scale']
    matrix[:3, 3] = node.get('translation', [0, 0, 0])
    return matrix


def surfaces(doc, buf):
    # 相同网格若被放置在多个位置，分别存储遮蔽。原索引与属性仍共享。
    seen = set()
    points, normals, all_faces, spans = [], [], [], []
    size = 0
    # 拆解状态只取实际保留的支撑、动力与冷却件。歧管视图不含左右冷却器。
    service = {name: ([], []) for name in ('_MCLBENCH', '_MCLHEADERS')}

    def walk(i, parent, rack=False, fixed=True, power=False, cooler=False):
        nonlocal size
        node = doc['nodes'][i]
        first = len(points)
        world = parent @ local_matrix(node)
        name = node.get('name', '')
        rack = rack or name == 'Rack'
        power = power or name == 'Powertrain' or name.startswith('Cell • monocoque')
        cooler = cooler or name in ('CoolerL', 'CoolerR')
        fixed = fixed and not rack and not node.get('name','').startswith(
            ('King','FrontFlap','RearFlap','Column','FrontRod','RearRod','FrontRam','RearRam',
             'LowerF','TieF','Pedal'))
        if 'mesh' in node:
            k = node['mesh']
            if k in seen:
                node['mesh'] = len(doc['meshes'])
                doc['meshes'].append(copy.deepcopy(doc['meshes'][k]))
            seen.add(k)
            for prim in doc['meshes'][node['mesh']]['primitives']:
                assert prim.get('mode', 4) == 4
                a = prim['attributes']
                p = read_attribute(doc, buf, a['POSITION'])
                n = read_attribute(doc, buf, a['NORMAL'])
                faces = (read_attribute(doc, buf, prim['indices']).ravel().astype('i4')
                         if 'indices' in prim else np.arange(len(p), dtype='i4'))
                pts = (p @ world[:3, :3].T + world[:3, 3]).astype('f')
                norm = (n @ np.linalg.inv(world[:3, :3])).astype('f')
                norm /= np.maximum(np.linalg.norm(norm, axis=1, keepdims=True), 1e-8)
                points.append(pts)
                normals.append(norm)
                mat = doc['materials'][prim['material']]
                # 印刷层不应在底漆留下重影。方向盘另算，拆出时不烘焙座舱遮挡。
                opaque = mat.get('alphaMode', 'OPAQUE') == 'OPAQUE' and not mat.get('emissiveFactor')
                if opaque:
                    triangles = (faces + size).reshape(-1, 3)
                    all_faces.append((rack, triangles))
                if power:
                    for state, (occluders, parts) in service.items():
                        if state == '_MCLHEADERS' and cooler:
                            continue
                        if opaque:
                            occluders.append(triangles)
                        parts.append((a, size, size + len(pts)))
                spans.append((rack, fixed, a, size, size + len(pts)))
                size += len(pts)
        for child in node.get('children', []):
            walk(child, world, rack, fixed, power, cooler)
        # 满舵及轮组外移时，按实际几何给预设机位补足取景边界。只写预览副本。
        if node.get('name') in ('Rack', 'CarrierFL', 'CarrierFR', 'CarrierRL', 'CarrierRR','PedalL','PedalR') and len(points)>first:
            cloud = np.vstack(points[first:]).astype('d')
            local = (cloud[ConvexHull(cloud).vertices] - world[:3, 3]) @ np.linalg.inv(world[:3, :3]).T
            node.setdefault('extras', {})['framing_hull'] = np.round(local.ravel(), 6).tolist()
    for root in doc['scenes'][doc.get('scene', 0)]['nodes']:
        walk(root, np.eye(4))
    return np.vstack(points), np.vstack(normals), all_faces, spans, service


def visibility(scene, p, normal, rays, reach):
    # 采用余弦加权半球。双面外壳取较通透的一侧，以免把没有厚度的翼面烘成黑色。
    light = np.zeros(len(p), 'f')
    for sign in (1, -1):
        n = normal * sign
        guide = np.where((abs(n[:, 1]) > .86)[:, None], [1, 0, 0], [0, 1, 0])
        b = np.cross(guide, n).astype('f')
        b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-6)
        t = np.cross(n, b)
        start = np.ascontiguousarray(p + .00135*n)
        hit = np.zeros(len(p), 'f')
        for j in range(rays):
            phi = j * 2.399963229728653
            radius = np.sqrt((j+.5)/rays)
            ray = (np.float32(radius*np.cos(phi))*b + np.float32(radius*np.sin(phi))*t
                   + np.float32(np.sqrt(1-radius**2))*n)
            distance = scene.run(start, ray, query='DISTANCE')
            hit += np.maximum(0, 1-distance/reach)**2
        light = np.maximum(light, 1-hit/rays)
    return np.uint8(np.clip(np.rint(255*(.26+.74*light**1.22)), 1, 255))


def card_visibility(scene, p, panel, samples):
    # 矩形灯的漫反射、镜面项由 Three 的 LTC 计算。只预采样固定车身到灯面的可见比例。
    c = np.asarray(panel['eye'])
    z = c - panel['aim']
    z /= np.linalg.norm(z)
    y = np.cross(z, panel['along'])
    y /= np.linalg.norm(y)
    x = np.cross(y, z)
    lit = np.zeros(len(p), 'f')
    for i in range(samples):
        u = (i+.5)/samples - .5
        v = ((i+.5)*.6180339887498948) % 1 - .5
        target = c + u*panel['width']*x + v*panel['height']*y
        ray = target.astype('f')-p
        length = np.linalg.norm(ray, axis=1)
        ray /= length[:, None]
        distance = scene.run(p+.00165*ray, ray, query='DISTANCE')
        lit += (distance >= length-.002)
    return np.uint8(np.rint(255*(.08+.92*lit/samples)))


def bake(doc, blob, rays):
    points, normals, groups, spans, service = surfaces(doc, blob)
    # 按 glTF 的四字节顶点对齐，第一个通道为环境可见度，余下三个通道对应实景矩形灯箱。
    extra = np.full((len(points), 4), 255, 'u1')
    ao = extra[:, 0]
    lamps = json.loads(LIGHTS.read_text(encoding='utf-8'))
    cards = lamps['body']
    bench = lamps['bench'] + cards[:1]
    assert len(cards) == len(bench) == 3
    samples = max(6, rays//2)
    for rack in (False, True):
        slices = [np.arange(start, end) for is_rack, _, _, start, end in spans if rack == is_rack]
        batches = [faces for is_rack, faces in groups if rack == is_rack]
        if not batches or not slices:
            continue
        ids = np.concatenate(slices)
        scene = EmbreeScene()
        mesh = TriangleMesh(scene, points, np.concatenate(batches))
        print('Rack' if rack else 'Car', len(ids), 'vertices', rays, 'directions per side', flush=True)
        for start in range(0, len(ids), 40000):
            part = ids[start:start+40000]
            ao[part] = visibility(scene, points[part], normals[part], rays, .115 if rack else .38)
        if not rack:
            static = np.concatenate([np.arange(lo, hi) for _, fixed, _, lo, hi in spans if fixed])
            print('Studio', len(static), 'static vertices', samples, 'rays per light', flush=True)
            for j, card in enumerate(cards):
                for start in range(0, len(static), 40000):
                    part = static[start:start+40000]
                    extra[part, j+1] = card_visibility(scene, points[part], card, samples)
        del mesh, scene
    assert len(blob) % 4 == 0
    payload = bytearray(extra.tobytes())

    def attach(target, key, byte_offset, count):
        vi = len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob)+byte_offset,
                                       byteLength=4*count, target=34962))
        target[key] = len(doc['accessors'])
        doc['accessors'].append(dict(bufferView=vi, componentType=5121, normalized=True,
                                     type='VEC4', count=count))

    for _, _, attributes, lo, hi in spans:
        attach(attributes, '_MCLAO', 4*lo, hi-lo)
    # 两种工作台状态只额外编码实际使用的顶点，无需复制整车网格或纹理。
    service_counts = {}
    for key, (occluders, parts) in service.items():
        if not occluders:
            continue
        scene = EmbreeScene()
        mesh = TriangleMesh(scene, points, np.concatenate(occluders))
        ids = np.concatenate([np.arange(lo, hi) for _, lo, hi in parts])
        service_counts[key] = len(ids)
        print(key, len(ids), 'vertices', flush=True)
        packed = np.empty((len(ids), 4), 'u1')
        for start in range(0, len(ids), 40000):
            part = ids[start:start+40000]
            output = packed[start:start+len(part)]
            output[:, 0] = visibility(scene, points[part], normals[part], rays, .38)
            for j, card in enumerate(bench):
                output[:, j+1] = card_visibility(scene, points[part], card, samples)
        offset = len(payload)
        for attributes, lo, hi in parts:
            attach(attributes, key, offset, hi-lo)
            offset += 4*(hi-lo)
        payload.extend(packed.tobytes())
        assert len(payload) == offset
        del mesh, scene
    doc['buffers'][0]['byteLength'] = len(blob) + len(payload)
    stats = dict(vertices=len(ao), primitives=len(spans), rays=rays, card_rays=samples,
                 access_min=int(ao.min()), access_median=float(np.median(ao)),
                 access_max=int(ao.max()))
    stats['service_vertices'] = service_counts
    return bytes(payload), stats


def prepare(source, rays):
    CACHE.mkdir(parents=True, exist_ok=True)
    source = source.resolve()
    assert ROOT in source.parents
    raw = source.read_bytes()
    manifest = dict(source=str(source.relative_to(ROOT)).replace('\\', '/'),
                    source_sha256=hashlib.sha256(raw).hexdigest(),
                    recipe_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    lights_sha256=hashlib.sha256(LIGHTS.read_bytes()).hexdigest(),
                    rays=rays)
    output, record = CACHE / 'shaded.glb', CACHE / 'shaded.json'
    if output.exists() and record.exists():
        prior = json.loads(record.read_text(encoding='utf-8'))
        # 草稿和发布目录的同一份模型共用预计算。仅目录改变时核验内容摘要即可。
        if all(prior.get(k) == v for k, v in manifest.items() if k != 'source'):
            if hashlib.sha256(output.read_bytes()).hexdigest() == prior['output_sha256']:
                if prior.get('source') != manifest['source']:
                    prior['source'] = manifest['source']
                    record.write_text(json.dumps(prior, indent=2), encoding='utf-8')
                print('AO cache matches model and recipe.')
                return
    start = time.perf_counter()
    assert raw[:4] == b'glTF' and struct.unpack_from('<II', raw, 4) == (2, len(raw))
    size = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20+size])
    blob = memoryview(raw)[28+size:]
    assert len(doc['buffers']) == 1
    extra, stats = bake(doc, blob, rays)
    text = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    text += b' ' * (-len(text) % 4)
    length = len(blob) + len(extra)
    temp = output.with_suffix('.tmp')
    with temp.open('wb') as f:
        f.write(struct.pack('<4sIII4s', b'glTF', 2, 28+len(text)+length, len(text), b'JSON'))
        f.write(text)
        f.write(struct.pack('<I4s', length, b'BIN\0'))
        f.write(blob)
        f.write(extra)
    temp.replace(output)
    manifest.update(stats, seconds=round(time.perf_counter()-start, 2), logical_processors=BAKE_CORES,
                    output_sha256=hashlib.sha256(output.read_bytes()).hexdigest())
    record.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT/'MCL40.glb')
    parser.add_argument('--rays', type=int, choices=range(1, 129), default=48)
    args = parser.parse_args()
    prepare(args.source, args.rays)

