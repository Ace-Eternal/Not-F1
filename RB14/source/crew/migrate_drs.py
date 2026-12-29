"""One-off adjustment of the right index finger in pre-final RB14 assemblies.
The authoring source already emits this shape on a clean build. Running this on
a finished file checks the shape and returns without rewriting the archive.
"""
import bpy, numpy as np, os
from pathlib import Path
assert bpy.app.background
file=Path(bpy.data.filepath)
assert file.name in ("RB14.blend","RB14D.blend"),file
driver=bpy.data.objects["Racing glove R"]
assert driver.parent.name=="HandR"
data=driver.data
arc=data.shape_keys.key_blocks["Index • clear shifter"]
coords=np.empty((len(data.vertices),3),"f")
current=np.empty_like(coords)
data.vertices.foreach_get("co",coords.ravel())
arc.data.foreach_get("co",current.ravel())
hand=coords.astype("d")[:,[0,2,1]]*[1000,1000,-1000]
def ease(t):
    u=np.clip(t,0,1)
    return u*u*(3-2*u)
x,y,z=hand.T
tip=ease((y-18.75)/1.4)*ease((-z-2)/49)
old=hand.copy()
old[:,2]-=13*tip*tip
new=old.copy()
new[:,0]+=6*tip
def xyz(p):return np.ascontiguousarray(p[:,[0,2,1]]*[.001,-.001,.001],dtype="f")
new_xyz=xyz(new)
error=np.max(np.abs(current-new_xyz))
if error<1e-8:
    print("RB14 DRS arc already current",file)
else:
    assert np.max(np.abs(current-xyz(old)))<1e-8,"Custom shape detected"
    assert np.max(np.abs(current[:,1:]-new_xyz[:,1:]))<1e-8
    assert .00599<error<.00601,error
    arc.data.foreach_set("co",new_xyz.ravel())
    data.update();bpy.context.view_layer.update()
    if os.getenv("APPLY")=="1":
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(file.resolve()),compress=True)
        print("RB14 DRS arc updated",file,"peak mm",round(error*1000,4))
    else:
        print("RB14 DRS arc verified in memory",file,"peak mm",round(error*1000,4))

