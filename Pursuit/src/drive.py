# All dimensions in SI. The front of every exported vehicle points to +Y.
radius={'serra':.294,'veloce':.321,'f97':.326,'W11':.335,'RB20':.36,'MP421':.33,'X01':.336}
bodyname={'serra':'Aurora Serra','veloce':'Veloce GT 3.2','f97':'Node_1','X01':'Monocoque'}
def animate_car(car,nodes,base,f,u,dist,curve=0,roll=0,pitch=0,heave=0):
 # dist is integrated arc length along the lane at the current retimed instant.
 for side in ['FL','FR','RL','RR']:
  wh=nodes['Spin'+side]
  dr=-dist/radius[car]
  if car=='veloce' and side[1]=='L':dr=-dr
  for part in [wh,nodes.get('Rotor'+side)]:
   if part:
    part.rotation_mode='XYZ';part.rotation_euler[0]=dr;k(part,'rotation_euler',f)
    part.cycles.motion_steps=3
  p=wh.parent
  if car in ['veloce','f97']:p=p.parent
  if side[0]=='F':
   p.rotation_mode='XYZ';p.rotation_euler[2]=-math.atan(curve*{'veloce':2.52,'f97':2.96,'RB20':3.6,'MP421':3.16,'X01':3.04}.get(car,3.7))
   k(p,'rotation_euler',f)
  if car=='f97' and shot=='kerb' and side[1]=='L':
   t=u-(.19 if side[0]=='R' else 0)
   p.location.z=.318+(.046+.006*cos(11.78*(dist+1.6)))*step(t,.03,.38)*(1-step(t,.66,.99))
   k(p,'location',f)
 chassis=nodes.get(bodyname.get(car,'Chassis'))
 if chassis:
  chassis.rotation_mode='XYZ';chassis.rotation_euler[0]=pitch;chassis.rotation_euler[1]=roll;chassis.location.z=heave
  k(chassis,'location',f);k(chassis,'rotation_euler',f)
 head=nodes.get('Helmet') or nodes.get('F97helmet')
 if head:
  head.rotation_mode='XYZ';head.rotation_euler.y=.006*sin(f*.48)+roll*.76;head.rotation_euler.z=-3.9*curve+.009*cos(f*.22);k(head,'rotation_euler',f)
 rack=nodes.get('F97wheel') or nodes.get('Rack') or nodes.get('UNOwheel')
 if rack and shot!='das':
  rack.rotation_mode='XYZ';rack.rotation_euler.y=curve*22;k(rack,'rotation_euler',f)
 if car=='X01':
  flap=nodes['Servo flap'];flap.rotation_mode='XYZ';flap.rotation_euler[0]=.338*step(u,.05,.33) if shot=='velocity' else .338;k(flap,'rotation_euler',f)
  for side in (-1,1):
   fan=nodes['Extractor '+str(side)];fan.rotation_mode='XYZ';fan.rotation_euler[1]=-side*1.93*dist;k(fan,'rotation_euler',f)
 if car=='W11' and shot=='drs':
  v=.686*step(u,.08,.47);flap=nodes['DRS'];flap.rotation_euler.x=v;k(flap,'rotation_euler',f)
  dy=.048*(1-cos(v))+.076*sin(v);dz=.168-.048*sin(v)-.076*cos(v)
  ram=nodes['Ram'];ram.rotation_euler.x=-atan2(dy,dz);ram.scale.y=math.hypot(dy,dz)/.092
  k(ram,'rotation_euler',f);k(ram,'scale',f)
