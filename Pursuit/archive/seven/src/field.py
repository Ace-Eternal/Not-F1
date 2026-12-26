# Two diagonally staggered pairs beside the leader; the touring cars stay in the tow.
field=[('X01',root,rig,0,0)]
for car,lane,gap in [('W11',-2.59,4.14),('RB20',2.61,3.31),('MP421',-4.51,9.84),('f97',4.48,8.94),('veloce',-.99,13.63),('serra',1.71,16.02)]:
 path=D.parent/car/(car+'.blend') if car in ('W11','RB20','MP421') else D/'assets'/(car+'.blend')
 with bpy.data.libraries.load(str(path),link=False) as (srcfile,loaded):
  names=list(srcfile.objects);loaded.objects=names[:]
 mapping=dict(zip(names,loaded.objects))
 base=mapping.get(car) or mapping['Hero']
 chosen={base}
 for o in loaded.objects:
  a=o
  while a.parent:a=a.parent
  if a==base and o.type in ('MESH','EMPTY') and not (o.parent==base and o.type=='MESH' and len(o.data.polygons)==2):chosen.add(o)
 coll=bpy.data.collections.new('Grid • '+car);s.collection.children.link(coll)
 nodes={}
 for keyname,o in mapping.items():
  if o in chosen:
   nodes[keyname]=o;coll.objects.link(o)
   if o.animation_data:o.animation_data_clear()
 bpy.data.batch_remove([o for o in loaded.objects if o not in chosen])
 field.append((car,base,nodes,lane,gap))
 print('CAR',car,len(nodes),flush=True)
s.cycles.adaptive_threshold=.096
s.render.motion_blur_shutter=.35
def field_frame(f,u,d,st):
 progress=(st-3023)/203
 for i,(car,base,nodes,lane,gap) in enumerate(field):
  drift=.13*sin(progress*4.39+i*1.711)
  lateral=lane+drift
  if car=='X01':lateral-=2.29*step(progress,.59,.95)
  if car=='W11':lateral-=1.99*step(progress,.56,.86)
  if car=='MP421':lateral+=.36*step(progress,.56,.84)
  pos,ori=road(st-gap*(.94+.11*progress),lateral)
  put(base,pos,ori,f)
  animate_car(car,nodes,base,f,u,d*(1-gap*.11/203),.00019*sin(i+u),.0008*sin(.41*f+2*i),.00072*sin(.58*f+i),.0011*sin(.69*f+i))
 if shot=='aerial':
  aim(to((-8.2-4.6*v,-12.9+9.82*v,27-8.57*v)),to((0,-7.41,.33)),28.95-3.2*v,7.1,f,6.9-3*v)
 if shot=='grid':
  aim(to((1.54-2.84*v,22.36-13.86*v,2.06-1.57*v)),to((-.14-.87*v,-2.2+2.48*v,.51)),68-27*v,8,f,-.81+1.35*v,to((-.38,1.13,.47)))
 if shot=='pass':
  cp=road(start+22.1,-5.63)[0]+V((0,0,.57))
  if f<=678:
   target=road(start+min(14,d*.54),-.62)[0]+V((0,0,.53))
   aim(cp,target,48-24*step(u,0,.53),7.1,f,-1.75, max(4.3,22-d))
  else:
   # Insert from a second hard-mounted camera alongside the leading car's lane.
   cp=road(start+62.7,-3.44)[0]+V((0,0,.313))
   focus=road(start+54.1,-2.38)[0]+V((0,0,.349))
   aim(cp,focus,38,5.6,f,-3.1,max(.35,62.7-d))
  if f in (678,679):
   hold=f+(.31 if f==678 else -.31)
   k(cam,'location',hold);k(cam,'rotation_quaternion',hold);k(cam.data,'lens',hold);k(cam.data.dof,'focus_distance',hold)
