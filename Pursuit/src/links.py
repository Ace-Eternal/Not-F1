# Use the suspension hardpoints exported as instances, in the game's original order.
def link_rig(data):
 def name(prefix,i):return data[prefix+('.%03d'%i if i else '')]
 rods=[];m=0
 for i in range(26):
  a=name('Mesh_126',2*i);b=name('Mesh_126',2*i+1)
  rod=name('Mesh_124',i)
  groupindex=i%6 if i<12 else (i-12)%7
  corner=['FL','FR','RL','RR'][0 if i<6 else 1 if i<12 else 2 if i<19 else 3]
  mount=data['Spin'+corner].parent.parent
  origin=a.location.copy();pivot=b.location.copy()-mount.location
  count=[4,4,4,4,6,6,16][groupindex]
  collars=[name('Mesh_125',m+index) for index in range(count)];m+=count
  axis=b.location-origin;L=axis.length
  members=[(c,(c.location-origin).dot(axis)/(L*L)) for c in collars]
  for c in [*collars,rod,a,b]:
   bs=next(n for n in c.active_material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   bs.inputs['Base Color'].default_value=(.024,.029,.039,1) if c==rod else (.224,.24,.29,1)
  rods.append((mount,origin,pivot,a,b,rod,members))
 assert m==144
 return rods
def pose_links(data,rods,f):
 chassis=data['Node_1']
 for mount,at,shift,a,b,bar,members in rods:
  start=chassis.rotation_euler.to_matrix()@at+chassis.location
  end=mount.rotation_euler.to_matrix()@shift+mount.location
  ab=end-start;z=ab.normalized();x=z.cross(V((0,0,1))).normalized()
  q=Matrix((x,z.cross(x),z)).transposed().to_quaternion()
  put(a,start,None,f);put(b,end,None,f);put(bar,start+ab*.5,q,f)
  bar.scale.z=ab.length;k(bar,'scale',f)
  for band,t in members:put(band,start+ab*t,q,f)
