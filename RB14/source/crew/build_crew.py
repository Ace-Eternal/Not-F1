"""RB14 driver assembly; shared mesh helpers have Three.js coordinates."""
from pathlib import Path
import numpy as np

def build(env,variant="RB14",wheel=(0,.590,-.634),rig=True,parts=None):
    if variant not in ("RB14","RB14D"):raise ValueError(variant)
    src=Path(__file__).resolve().parent
    g=dict(env,number="03" if variant=="RB14D" else "33",art=src.parents[1]/"crew"/"maps",
           crew_src=src,variant=variant,rig=rig,np=np,wheel_centre=wheel)
    modules=parts or ["palette","controls","clothing","helmet","seat","articulation"]
    for name in modules:
        f=src/(name+".py")
        exec(compile(f.read_text(),str(f),"exec"),g)
    offset=g["V"](wheel)-g["WC"]
    g["groups"]["SeatFrame"].location=g["convert"](offset)
    return g["groups"]["SeatFrame"]

