"""Record the Vale Dourado centreline for the driver's printed track card.
Blender -b Circuit/ValeDourado.blend -P RB14/source/crew/circuit_guide.py
"""
import bpy, json
from pathlib import Path

centre = bpy.data.curves["Lap / centreline"].splines[0].points
stride = max(1,len(centre)//300)
pairs = [[round(centre[j].co.x, 2), round(-centre[j].co.y, 2)] for j in range(0,len(centre),stride)]
Path(__file__).with_name("guide.json").write_text(json.dumps(pairs,separators=(",",":"))+"\n")
print('TRACK CARD',len(pairs))

