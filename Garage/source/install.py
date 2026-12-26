from pathlib import Path
import os
src=Path(__file__).resolve().parent
f=src.parents[1]/'index.html'
stamp=f.stat().st_mtime_ns
s=f.read_bytes()
start=b'// Garage additions begin'
end=b'// Garage additions end'
payload=b'\n'.join([start,(src/'loader.js').read_bytes(),(src/'cars.js').read_bytes(),end])
def edit(a,b):
 global s
 assert s.count(a.encode())==1,a
 s=s.replace(a.encode(),b.encode())
if start in s:s=s[:s.index(start)]+payload+s[s.index(end)+len(end):]
else:
 anchor=b'const {THREE,RoundedBoxGeometry,mergeGeometries}=VD_ENGINE;'
 assert s.count(anchor)==1
 s=s.replace(anchor,anchor+b'\n'+payload)
 edit('const nextVehicle=[3,2,0,6,5,1,4];','''const nextVehicle=[3,2,0,6,5,7,4,8,9,10,11,12,1];
 for(const spec of additions){carKeys.push(spec[0]);factories.push(()=>importedCar(spec))}
 const garageLink=additions.findIndex(a=>location.hash==='#'+a[0]||location.hash==='#'+a[0]+'-inspect');''')
 edit('const initialCar=x01Start?', 'const initialCar=garageLink>=0?7+garageLink:x01Start?')
 edit("if(x01Start||rbLaunch", "if(garageLink>=0||x01Start||rbLaunch")
 edit("if(location.hash==='#x01-photo'||", "if((garageLink>=0&&location.hash.endsWith('-inspect'))||location.hash==='#x01-photo'||")
 edit('const carId=s.x01?', 'const carId=selection>=7?selection:s.x01?')
 edit('let prevProfile,prevCar',"""for(const a of additions)fleet.push([a[2],a[3]+'  /  '+(a[0]==='e20'?'MP4-21':'RB20')+' PHYSICS',a[0]==='e20'?18700:12600,a[0]==='e20'?20000:16000]);
  let prevProfile,prevCar""")
 edit('const model=carKeys[selection];',"""const model=carKeys[selection];
 if(selection>=7)return makePhysics(true,true,demo,false,model!=='e20',model==='e20',false,false,model);""")
 edit('mp421=false,race=false,x01=false){',"mp421=false,race=false,x01=false,custom=''){")
 edit("'.v2'+(x01?", "'.v2'+(custom?'.'+custom:x01?")
 edit('detailCameras(views);','detailCameras(views); for(const spec of additions)views.push(views[4].slice());')
 edit("if(v.formula)eye.set(0,v.x01?", "if(car.eyeY)eye.set(0,car.eyeY,car.eyeZ);else if(v.formula)eye.set(0,v.x01?")
 edit('studioButton.hidden=!(s.x01','studioButton.hidden=selection>=7||!(s.x01')
 edit('if(!(state.x01||state.rb20||state.mp421)','if(selection>=7||!(state.x01||state.rb20||state.mp421)')
 edit("if(options.view===3&&['f97'", "if(options.view===3&&selection>=7)options.view=1; if(options.view===3&&['f97'")
if b"find('wingHelp').hidden=!(" in s:
 edit("find('wingHelp').hidden=!(","find('wingHelp').hidden=selection>=7||!(")
out=f.with_suffix('.garage.tmp')
out.write_bytes(s)
assert stamp==f.stat().st_mtime_ns
os.replace(out,f)
