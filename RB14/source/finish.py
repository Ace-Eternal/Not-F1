"""Repair singular tangent frames and explicitly mark conforming vinyl cutouts."""
import json,sys,struct,runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
filename=Path(sys.argv[1])
runpy.run_path(str(root.parent/'RB22/source/glb_finish.py'))
raw=filename.read_bytes();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
doc['asset']['copyright']='Dave Love SketchFab / CC BY 4.0. 1996uno adaptation, see RB14/CREDITS.md'
for m in doc['materials']:
    if m.get('extras',{}).get('alphaMode')=='MASK':
        m.update(alphaMode='MASK',alphaCutoff=.39)
data=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
data+=b' '*(-len(data)%4)
filename.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(data)-n,len(data),b'JSON')+data+raw[20+n:])
