"""Codex · 2026-12-26。沿用 W17 游戏制备流程，保留活动关节，按父节点、材质和仪表用途合批。"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]


def bake(path, positions, normals, faces, count):
    """在车辆中立姿势下烘焙顶点可见度。薄片两面取较亮一侧。"""
    print("AO", len(positions), "vertices", len(faces), "opaque triangles", count, "samples", flush=True)
    if count == 0:
        np.full(len(positions), 255, dtype="u1").tofile(path)
        return
    scene = EmbreeScene()
    surface = TriangleMesh(scene, positions, faces)
    light = np.empty(len(positions), "f")
    for start in range(0, len(positions), 45000):
        p = positions[start:start + 45000]
        n = normals[start:start + 45000]
        visible = np.zeros(len(p), "f")
        for sign in (1, -1):
            t = n * sign
            b = np.cross(np.where((abs(t[:, 1]) > .86)[:, None], [1, 0, 0], [0, 1, 0]), t).astype("f")
            b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-6)
            tangent = np.cross(t, b)
            origin = np.ascontiguousarray(p + .0014 * t)
            obscured = np.zeros(len(t), "f")
            for j in range(count):
                phi = j * 2.39996323
                radius = ((j + .5) / count) ** .5
                ray = np.float32(radius * np.cos(phi)) * b + np.float32(radius * np.sin(phi)) * tangent
                ray += np.float32((1 - radius * radius) ** .5) * t
                d = scene.run(origin, ray, query="DISTANCE")
                obscured += np.maximum(0, 1 - d / .49) ** 2
            visible = np.maximum(visible, 1 - obscured / count)
        light[start:start + len(p)] = visible
    out = (255 * (.135 + .865 * light ** 1.5)).round().clip(1, 255).astype("u1")
    out.tofile(path)
    print("AO quantiles", np.percentile(out, [0, 10, 50, 90, 100]).tolist(), flush=True)
    del surface


def function_tag(name, material):
    """独立保留发光件、镜面与屏幕，避免合批后不能逐个点亮。"""
    match = re.fullmatch(r"Shift (\d\d)", name)
    if match:
        return f"Shift{int(match[1]):02}"
    if material in ("Screen", "Telemetry"):
        return "LCD"
    if material == "Silvered mirror":
        return "Mirror" + name[-1]
    if name.startswith("Column  /  rotating shaft"):
        return "ColumnShaft"
    if material == "Carbon" and name.startswith(("End fence  /  moulding", "Swan  /  endplate",
                                                  "Crash structure  /  diagonal layup", "Graphite keyline",
                                                  "Mirror housing", "Halo  /  band")):
        return "PaintSubstrate"
    if re.match(r"^(?:Front|Rear) drum\s+/", name):
        return "BrakeCover" + name[-2:]
    return ""


def encode_image(payload, target):
    """复用已经编码的相同贴图，材质变化时按原图重新压缩。"""
    rgba = Image.open(io.BytesIO(payload)).convert("RGBA")
    pixels = rgba.tobytes()

    def identical():
        if not target.is_file():
            return False
        try:
            with Image.open(target) as image:
                return image.size == rgba.size and image.convert("RGBA").tobytes() == pixels
        except OSError:
            return False

    if not identical():
        # 有损 WebP 的色度抽样会破坏切线法线和粗糙度细纹。透明处保留 RGB 以减少边缘串色。
        rgba.save(target, lossless=True, quality=92, method=4, exact=True)
    return rgba.size


def prepare(model, spec, target, samples):
    start = time.monotonic()
    target.mkdir(exist_ok=True, parents=True)
    raw = model.read_bytes()
    length = int.from_bytes(raw[12:16], "little")
    doc = json.loads(raw[20:20 + length])
    binary = memoryview(raw)[28 + length:]
    source_digest = hashlib.sha256(raw).hexdigest()
    manifest = json.loads(spec.read_text(encoding="utf-8"))
    print("GLB", model.name, source_digest, flush=True)

    def view(i):
        buf = doc["bufferViews"][i]
        offset = buf.get("byteOffset", 0)
        return binary[offset:offset + buf["byteLength"]]

    def attr(i):
        a = doc["accessors"][i]
        dt = np.dtype({5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]])
        size = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        block = doc["bufferViews"][a["bufferView"]]
        stride = block.get("byteStride", size * dt.itemsize)
        return np.ndarray((a["count"], size), dtype=dt, buffer=view(a["bufferView"]),
                          offset=a.get("byteOffset", 0), strides=(stride, dt.itemsize))

    batches = {}
    groups = {}
    frames = {None: np.eye(4)}
    credits = {}
    total_faces = 0

    def walk(i, owner=None):
        nonlocal total_faces
        node = doc["nodes"][i]
        name = node["name"]
        quat = node.get("rotation", [0, 0, 0, 1])
        tr = node.get("translation", [0, 0, 0])
        scale = node.get("scale", [1, 1, 1])
        assert "matrix" not in node, name
        rot = Rotation.from_quat(quat).as_matrix()
        local = np.eye(4)
        local[:3, :3] = rot * scale
        local[:3, 3] = tr
        if "mesh" not in node:
            assert name not in groups, name
            groups[name] = [owner, tr, quat, scale]
            frames[name] = frames[owner] @ local
            if owner is None:
                credits.update({k: v for k, v in node.get("extras", {}).items()
                                if k in ("Author", "Credit", "Source", "Adaptation", "Car", "Version")})
            for child in node.get("children", []):
                walk(child, name)
            return
        assert owner and not node.get("children"), name
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            a = p["attributes"]
            pos = attr(a["POSITION"]) @ local[:3, :3].T + tr
            normal = attr(a["NORMAL"]) @ np.linalg.inv(local[:3, :3])
            normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
            uv = attr(a["TEXCOORD_0"]) if "TEXCOORD_0" in a else np.zeros((len(pos), 2), "f")
            mat = p["material"]
            mname = doc["materials"][mat]["name"]
            tag = function_tag(name, mname)
            # 独立合批悬挂和卡钳短管。每条杆的材质分区与字标共用原始销点。
            ext = node.get("extras", {})
            joint = ext.get("A526Joint")
            hose = ext.get("A526BrakeLine")
            if joint:
                assert owner == "Chassis" and joint in ("FL", "FR", "RL", "RR"), (owner, name, joint)
                pin = np.asarray(ext["A526Pin"], dtype=float)
                anchor = np.asarray(ext["A526Anchor"], dtype=float)
                assert pin.shape == anchor.shape == (3,) and np.linalg.norm(pin - anchor) > 1e-6
                assert np.isfinite(pin).all() and np.isfinite(anchor).all()
                tag = "Link" + joint
            if hose:
                assert not joint and owner == "Incline" + hose, (owner, name, hose)
                assert np.allclose(frames[owner], frames["King" + hose]), owner
                assert "TEXCOORD_0" in a and uv[:, 0].min() == 0 and uv[:, 0].max() == 1, name
                tag = "BrakeHose" + hose
            # 保留 Blender 导出的切线方向和手性，法线纹理的编织方向在倒角、UV 接缝处也保持一致。
            has_tangent = "TANGENT" in a and "normalTexture" in doc["materials"][mat]
            if has_tangent:
                src = attr(a["TANGENT"])
                tangent = src[:, :3] @ local[:3, :3].T
                tangent -= normal * (normal * tangent).sum(axis=1, keepdims=True)
                tangent /= np.maximum(np.linalg.norm(tangent, axis=1, keepdims=True), 1e-9)
                hand = src[:, 3:4] * np.sign(np.prod(scale))
                tangent = np.hstack((tangent, hand))
            if tag.startswith("Mirror"):
                uv = (pos[:, :2] - pos[:, :2].min(0)) / np.maximum(np.ptp(pos[:, :2], axis=0), 1e-8)
                uv[:, 1] = 1 - uv[:, 1]
            faces = attr(p["indices"]).reshape(-1, 3).astype("i4")
            if np.prod(scale) < 0:
                faces = faces[:, ::-1]
            b = batches.setdefault((owner, mat, tag, has_tangent), [[], [], 0, [], []])
            b[0].append(np.hstack((pos, normal, uv)).astype("f"))
            b[1].append(faces + b[2])
            if joint:
                b[4].append(dict(name=name, start=b[2], count=len(pos), corner=joint,
                                 pin=pin.tolist(), anchor=anchor.tolist()))
                if "A526Release" in ext:
                    x0, x1 = ext["A526Release"]
                    assert 0 <= x0 < x1, name
                    b[4][-1]["release"] = [x0, x1]
            if hose:
                b[4].append(dict(name=name, start=b[2], count=len(pos), corner=hose, hose=True))
            b[2] += len(pos)
            if has_tangent:
                b[3].append(tangent)
            total_faces += len(faces)

    for i in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(i)

    rows = []
    faces = []
    verts = []
    normals = []
    total = 0
    for j, ((owner, mid, tag, has_tangent), (vs, fs, nv, ts, arms)) in enumerate(batches.items()):
        v = np.vstack(vs)
        f = np.concatenate(fs)
        assert np.isfinite(v).all() and 0 <= f.min() <= f.max() < nv
        v.tofile(target / f"{j}.v")
        f.tofile(target / f"{j}.f")
        if has_tangent:
            t = np.vstack(ts)
            assert len(t) == nv and np.isfinite(t).all() and np.allclose(abs(t[:, 3]), 1)
            (t * 32767).round().astype("<i2").tofile(target / f"{j}.t")
        if arms:
            assert sum(region["count"] for region in arms) == nv
        rows.append([owner, mid, tag, nv, has_tangent, arms])
        frame = frames[owner]
        verts.append(v[:, :3] @ frame[:3, :3].T + frame[:3, 3])
        normals.append(v[:, 3:6] @ np.linalg.inv(frame[:3, :3]))
        mat = doc["materials"][mid]
        if mat.get("alphaMode") != "BLEND" and mat["name"] not in ("Transfer", "Windscreen"):
            faces.append(f + total)
        total += nv
    p = np.vstack(verts).astype("f")
    n = np.vstack(normals).astype("f")
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    bake(target / "ao", p, n, np.concatenate(faces).astype("i4"), samples)

    sources = [t["source"] for t in doc["textures"]]
    maps = []
    for j, image in enumerate(doc["images"]):
        size = encode_image(view(image["bufferView"]), target / f"{j}.webp")
        maps.append([image.get("name", ""), *size, True])
    data = dict(groups=groups, materials=doc["materials"], images=sources, parts=rows, count=len(doc["images"]),
                credits=credits, source=source_digest, vertexCount=total, faceCount=total_faces, samples=samples,
                mapNames=maps, bounds=[p.min(0).tolist(), p.max(0).tolist()],
                meta={k: v for k, v in manifest.items() if k != "parts"})
    (target / "parts.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print("batches", len(rows), "groups", len(groups), "triangles", total_faces, "images", len(maps),
          "elapsed", round(time.monotonic() - start, 2), "s", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--model", type=Path, default=ROOT / "A526.glb")
    cli.add_argument("--manifest", type=Path, default=ROOT / "game/model.json")
    cli.add_argument("--cache", default="model")
    cli.add_argument("--samples", type=int, default=64)
    args = cli.parse_args()
    prepare(args.model, args.manifest, ROOT / "work/viewer" / args.cache, args.samples)
