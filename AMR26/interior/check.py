"""2026-12-26 Codex。本地静态检查，读取 AMR26.glb 的方向盘层级、灯序及光学 UV。"""
from pathlib import Path
import json
import struct
import numpy as np

folder = Path(__file__).resolve().parent
with (folder.parent/"AMR26.glb").open("rb") as f:
    assert f.read(4)==b"glTF"
    f.seek(12)
    length,kind=struct.unpack("<II",f.read(8))
    doc=json.loads(f.read(length))
    f.read(8)
    binary=f.read()


def read(i):
    a=doc["accessors"][i]
    view=doc["bufferViews"][a["bufferView"]]
    assert a["componentType"]==5126
    width={"VEC3":3,"VEC2":2}[a["type"]]
    stride=view.get("byteStride",4*width)
    return np.ndarray((a["count"],width),dtype="<f4",buffer=binary,
                      offset=view.get("byteOffset",0)+a.get("byteOffset",0),strides=(stride,4))


def descendants(i):
    for k in doc["nodes"][i].get("children",[]):
        yield k
        yield from descendants(k)


nodes=doc["nodes"]
by_name={v["name"]:i for i,v in enumerate(nodes)}
sw=by_name["steering_wheel"]
children=set(descendants(sw))
meshes={}
for i,n in enumerate(nodes):
    if "mesh" not in n:
        continue
    for p in doc["meshes"][n["mesh"]]["primitives"]:
        name=doc["materials"][p["material"]]["name"]
        meshes[name]=(i,p["attributes"])

leds=[]
for i in range(1,16):
    name="LED_%02d"%i
    j,attr=meshes[name]
    assert j in children
    pos=read(attr["POSITION"])
    assert np.isfinite(pos).all()
    leds.append(pos[:,0].mean())
pitch=-np.diff(leds)
assert np.allclose(pitch,.00619,atol=.00001)
print("PASS LED_01..15 • %.2f mm"%(1000*pitch.mean()))
for name in ["mirror_L","mirror_R","LCD_14"]:
    j,attr=meshes[name]
    assert (j in children)==(name=="LCD_14")
    pos,uv=read(attr["POSITION"]),read(attr["TEXCOORD_0"])
    assert np.allclose(uv.min(0),[0,0],atol=.00001)
    assert np.allclose(uv.max(0),[1,1],atol=.00001)
    assert np.corrcoef(pos[:,0],uv[:,0])[0,1]<-.999
    assert np.corrcoef(pos[:,1],uv[:,1])[0,1]<-.999
    print("PASS",name,"• UV [0,1] •",len(uv))
for obsolete in ["generic_lcd.001","indicator.001","kers_white","vehicle_revs_type1"]:
    assert obsolete not in meshes
assert meshes["force_india_sw_decals"][0] in children
print("PASS old LCD/KERS absent, legends attached")

