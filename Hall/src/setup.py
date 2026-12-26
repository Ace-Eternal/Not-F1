"""Exhibition data. Dimensions are in metres. Each step shares the polar origin of the main camera."""
from pathlib import Path
from math import radians,sin,cos,atan2,hypot,degrees,pi,tau,sqrt
import os,json
H=Path(__file__).resolve().parents[1]
work=Path(os.environ.get('HALL_WORK',H/'work'))
work.mkdir(exist_ok=True,parents=True)
cars=json.loads((H/'src/collection.json').read_text())
bounds=json.loads((H/'checks/geometry.json').read_text())
def radial(a,r,z):
    t=radians(a)
    return (sin(t)*r,cos(t)*r,z)
def centre(c):
    return radial(c['angle'],c['r'],c['z'])
def local(c,x,y,z):
    u,v,w=centre(c)
    ang=radians(c['turn']-c['angle'])
    return (u+x*cos(ang)-y*sin(ang),v+x*sin(ang)+y*cos(ang),w+z)
