"""Cut classic-car gloves on the same forms as the W11. The road version
opposes the thumb to a round rim. The F97 version reaches for a lever.
"""
from pathlib import Path
import sys,struct
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'W11'/'source'))
import glove,glove_paint,paint

def cut(road):
    p,f,_=glove.sculpt(1,road)
    uv=glove.unwrap(1,1,road).reshape(-1,2)
    u=np.rint(uv*65535).astype('<u2')
    info,remap=np.unique(np.column_stack((f.reshape(-1),u)),axis=0,return_inverse=True)
    ix=remap.reshape(f.shape)
    triangles=ix[:,[0,1,2,0,2,3]].astype('<u2')
    assert len(info)<65536
    # Roll the table from the square wheel's coordinate system into the
    # local reference frame of each car. Leave room for the F97 display.
    points=p-[146.,0,10]
    if not road:
        t=glove.ease((122-p[:,0])/13.)*glove.ease((p[:,2]-8)/12.)
        points+=t[:,None]*[4.04,0,14.6]
    # Store the smooth shared normals before splitting off any UV islands.
    normal=np.zeros_like(points)
    for face in (f[:,[0,1,2]],f[:,[0,2,3]]):
        a,b,c=points[face].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        for i in face.T:np.add.at(normal,i,n)
    normal=glove.unit(normal)
    assert np.min(np.linalg.norm(normal,axis=1))>.99
    q=info[:,0]
    assert np.abs(points).max()<100
    v=np.column_stack((np.rint(points[q]*256.),np.rint(normal[q]*32767),info[:,1:]))
    return struct.pack('<II',len(v),triangles.size)+v.astype('<i2').tobytes()+triangles.tobytes()

if __name__=='__main__':
    dest=root/'models'
    dest.mkdir(exist_ok=True)
    for road in [True,False]:
        out=dest/('road.bin' if road else 'single.bin')
        out.write_bytes(cut(road))
        print(out.name,out.stat().st_size)
    if '--geometry' not in sys.argv:
        for key,palette in {
          'GT':('#d73225','#20232a','#ffac60','#41434b','#ec5841','#8d150d','VELOCE','CORSA'),
          'Serra':('#ded2ae','#16323a','#df6c35','#304043','#ede2cc','#bcaf91','AURORA','SERRA'),
          'F97':('#f2ede2','#111d4c','#f4be38','#233875','#fffaf0','#c4bfb7','AURORA','F97')
        }.items():
            img=glove_paint.gloveAtlas(vars(paint),palette)
            img=img.resize((1536,1536),Image.Resampling.LANCZOS)
            img.save(root/'textures'/('Gauntlet'+key+'.webp'),quality=91,method=5)
            print('Gauntlet',key)
