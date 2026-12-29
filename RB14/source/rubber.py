"""2018 tyre transfers, P ZERO slicks, normal and roughness masters."""
from pathlib import Path
import sys, math, numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
lib=root.parent/'W11/source'
sys.path.insert(0,str(lib))
import paint, racing_rubber as rr
for white in [False,True]:
    path=root/'textures'/('white' if white else 'soft')
    path.mkdir(exist_ok=True)
    paint.save=lambda im,name: im.save(path/(name+'.png'))
    paint.SIDEWALL_INK=(237,237,237) if white else (255,214,38)
    s=(lib/'racing_rubber.py').read_text().replace('13"   2020','13"   2018').replace('P    C 2    2 0 2 0','P    F 1    2 0 1 8').replace('H A R D','M E D I U M' if white else 'S O F T')
    exec(compile(s,str(lib/'racing_rubber.py'),'exec'),rr.__dict__)
    rr.sidewall(paint,False)
