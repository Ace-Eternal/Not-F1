"""Codex · 2026-12-26。解包实际游戏载荷，对照合批前数据与原始纹理，检查三档共用的贴花和车号。"""
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parents[1]
KEY = "mercedes_w14_detail"
WORK = BASE / "work" / KEY
CHECK = BASE / "checks"
asset = (BASE.parent / "Garage/data" / (KEY + ".js")).read_bytes()
assert asset == (BASE / "work" / (KEY + ".js")).read_bytes()
compressed = base64.b64decode(asset.split(b'","', 1)[1].split(b'"', 1)[0], validate=True)
buf = gzip.decompress(compressed)
size = int.from_bytes(buf[:4], "little")
data = json.loads(buf[4:4+size])
binary = memoryview(buf)[(size+7) & ~3:]
assert data["groups"] == json.loads((BASE / "game/groups.json").read_text(encoding="utf8"))
ao = np.fromfile(WORK / "ao", np.uint8)
totals = np.zeros(3, dtype=np.int64)
peak = np.zeros(8)
cursor = protected = 0
logos = {}
for i, (parent, mid, tag, n, low, span, (start, length), levels) in enumerate(data["parts"]):
    assert start % 4 == 0 and length == n * 21
    assert parent in data["groups"]
    ref = np.fromfile(WORK / f"{i}.v", "<f4").reshape(n, 10)
    pos = np.frombuffer(binary, "<u2", n*7, start).reshape(7, n).T
    restored = (pos * (np.array(span) / 65535) + low).astype("f")
    norm = np.frombuffer(binary, "<i2", n*3, start+n*14).reshape(n, 3) / 32767
    shade = np.frombuffer(binary, "u1", n, start+n*20)
    assert np.array_equal(shade, ao[cursor:cursor+n])
    cursor += n
    err = np.max(abs(restored - ref[:, [0, 1, 2, 6, 7, 8, 9]]), axis=0)
    assert np.all(err <= np.array(span)/131070 + 2e-6), (i, err)
    peak = np.maximum(peak, np.r_[err, abs(norm-ref[:, 3:6]).max()])
    mat = data["materials"][mid]
    name = mat["name"]
    if name in ("STICKERS_02", "NUMBERS_24", "BODY_01", "GLASS_33"):
        index = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        slot = data["images"][index]
        at, nb = data["maps"][slot]
        actual = Image.open(io.BytesIO(binary[at:at+nb])).convert("RGBA")
        original = Image.open(BASE / "textures" / (name+".png")).convert("RGBA")
        assert original.size == actual.size and np.array_equal(np.asarray(actual), np.asarray(original)), name
        logos[name] = {"size": list(original.size), "rgba_sha256": hashlib.sha256(original.tobytes()).hexdigest()}
    if mat.get("alphaMode") == "BLEND" or name in ("NUMBERS_24", "STICKERS_02") or tag in ("LED", "LCD") or parent=="Rack":
        assert levels[0] == levels[1] == levels[2], (i, parent, name)
        protected += 1
    index_type = np.dtype("<u4" if n > 65535 else "<u2")
    for lod, (at, nb) in enumerate(levels):
        assert at % 4 == 0 and nb % (3*index_type.itemsize) == 0
        idx = np.frombuffer(binary, index_type, nb//index_type.itemsize, at)
        assert not len(idx) or idx.max() < n
        if lod == 2:
            assert np.array_equal(idx, np.fromfile(WORK/f"{i}.f", "<u4"))
        totals[lod] += len(idx)//3
assert len(logos) == 4 and len(ao) == cursor and peak[-1] < .000016
assert totals.tolist() == data["triangles"] and totals[0] < totals[1] < totals[2]
report = dict(vertices=cursor, triangles=totals.tolist(), protected_batches=protected, batches=len(data["parts"]),
              vertex_max_component_m=max(peak[:3]), uv_max_component=max(peak[3:5]),
              grain_max_component=max(peak[5:7]), normal_max_component=peak[7],
              ao=[int(ao.min()), int(ao.max())], original_rgba=logos, sha256=hashlib.sha256(asset).hexdigest())
(CHECK / "payload.json").write_text(json.dumps(report, indent=2), encoding="utf8")
print(json.dumps(report, indent=2))
print("W14 PAYLOAD OK")
