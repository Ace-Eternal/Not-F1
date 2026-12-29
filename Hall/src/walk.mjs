import cars from './collection.json' with { type:'json' }
import dimensions from '../checks/geometry.json' with { type:'json' }
export const rad=Math.PI/180
export const clamp=(v,l,h)=>Math.max(l,Math.min(h,v))
export const positions=cars.map((c,i)=>{
 const yaw=rad*(c.turn-c.angle),a=c.angle*rad
 const [w,h,l]=dimensions[c.key].span
 return {key:c.key,x:c.r*Math.sin(a),z:-c.r*Math.cos(a),y:c.z,yaw,s:Math.sin(yaw),c:Math.cos(yaw),w,h,l,disc:i===0?3.52:c.z<1?2.90:i<=5?3.014:3.307,base:c.z<1?0:i<=5?1.36:3.16}
})
export const localPoint=(p,x,y,z)=>[p.x+p.c*x+p.s*z,p.y+y,p.z-p.s*x+p.c*z]
const stairs=[{start:15.715,end:18.2,lift:1.36},{start:24.15,end:27.7,lift:1.80}]
export const landings=[[0,-.37,0,.0011],[-12.22,-14.12,18*rad,-.23],[-6.02,-27.49,30*rad,-.219]]
export function ground(x,z){
 const r=Math.hypot(x,z),a=Math.atan2(Math.abs(x),-z)/rad
 // Rise continuously over the stair treads. The open side at a landing
 // is constrained by the same vertical clearance as the front of the tier.
 let y=0
 for(const t of stairs)y+=t.lift*(a>46?clamp((r-t.start+.18)/(t.end-t.start+.32),0,1):r>=t.end-.014?1:0)
 return y
}
function discFloor(x,z,base){
 for(const p of positions){
  const d=Math.hypot(x-p.x,z-p.z)
  if(d<p.disc+.10)return base+(p.y-p.base)*clamp((p.disc+.10-d)/.2,0,1)
 }
 return base
}
export function boundary(x,z){
 const vestibule=z<4.37&&z>-4.9&&Math.abs(x)<Math.min(5.92,5.03+Math.max(0,z+3.73)*.82)
 const auditorium=z<0&&Math.abs(x)<-z*Math.tan(55*rad)-1.81&&Math.hypot(x,z)<37.48
 return vestibule||auditorium
}
function clear(p,x,z){
 const u=(x-p.x)*p.c-(z-p.z)*p.s,v=(x-p.x)*p.s+(z-p.z)*p.c
 const dx=Math.max(0,Math.abs(u)-(p.w/2-.14)),dz=Math.max(0,Math.abs(v)-(p.l/2-.14))
 return Math.hypot(dx,dz)-.39
}
export const safe=(x,z)=>boundary(x,z)&&positions.every(p=>clear(p,x,z)>0)
export class Walk {
 constructor(){this.keys=new Set();this.stick=[0,0];this.crouch=false;this.zoom=1;this.floor(0)}
 stop(){this.keys.clear();this.stick=[0,0];this.vx=this.vz=0}
 place(x,z,yaw,pitch){
    this.stop();this.x=x;this.z=z;this.yaw=yaw;this.pitch=pitch;this.zoom=1
    this.base=ground(x,z);this.crouch=false
    this.height=discFloor(x,z,this.base)+1.77
 }
 floor(i){this.place(...landings[i])}
 beside(i,aspect=16/9){
    const p=positions[i]
    // Stand on the inner edge of the promenade, looking outwards. Check the
    // full footprint first so an entrance can never drop inside another car.
    const a=cars[i].angle*rad
    for(let r of [i===0?5.67:4.16,3.80,3.46]){
      const x=p.x-r*Math.sin(a),z=p.z+r*Math.cos(a)
      if(safe(x,z)&&Math.abs(ground(x,z)-p.base)<.1){
        // Fit the entire exhibit, including the two tips of the near wing. The
        // near axle projects farther to the side than the geometric centre.
        const corners=[]
        for(let f of [-1,1])for(let u of [-1,1])for(let y of [0,p.h]){
           const [xx,yy,zz]=localPoint(p,u*p.w/2,y,f*p.l/2)
           corners.push([xx-x,yy-p.base-1.77,zz-z])
        }
        const mid=v=>(Math.min(...v)+Math.max(...v))/2
        const yaw=mid(corners.map(([xx,yy,zz])=>Math.atan2(xx,-zz)))
        const screen=corners.map(([xx,yy,zz])=>[Math.cos(yaw)*xx+Math.sin(yaw)*zz,yy,Math.sin(yaw)*xx-Math.cos(yaw)*zz])
        const pitch=mid(screen.map(([u,v,d])=>Math.atan2(v,d)))-.036
        const extent=Math.max(...screen.map(([u,v,d])=>Math.max(Math.abs(u)/aspect/.87,Math.abs(v*Math.cos(pitch)-d*Math.sin(pitch))/.77)/(d*Math.cos(pitch)+v*Math.sin(pitch))))
        this.place(x,z,yaw,pitch)
        this.zoom=clamp(Math.tan(51.8*rad/2)*clamp(1.778/aspect,.78,1.63)/extent,.67,1.27)
        return
      }
    }
    this.floor(p.base===0?0:i<=5?1:2)
 }
 rotate(dx,dy,sensitivity=.0022){
    this.yaw+=dx*sensitivity/this.zoom
    this.pitch=clamp(this.pitch-dy*sensitivity/this.zoom,-1.508,1.481)
 }
 step(dx,dz){
    const oldX=this.x,oldZ=this.z
    const test=(x,z)=>{
      if(!boundary(x,z)||Math.abs(ground(x,z)-this.base)>.15)return false
      // Keep space for the body at a drop. Crossing the edge sideways is allowed only at landings.
      const r=Math.hypot(x,z)
      if(r>14){
        const a=Math.atan2(Math.abs(x),-z)/rad
        if(a<46.6){
          for(const t of stairs)if(r>t.end-.31&&r<t.end+.20)return false
        }
        if(a>45.52&&a<46.48&&Math.abs(ground(x,z)-ground(r*Math.sin(46.65*rad),-r*Math.cos(46.65*rad)))>.15)return false
      }
      return positions.every(p=>clear(p,x,z)>0)
    }
    if(test(oldX+dx,oldZ+dz)){this.x+=dx;this.z+=dz}
    else{
      const p=positions.find(p=>clear(p,oldX+dx,oldZ+dz)<=0)
      let slid=false
      if(p){
        const u=dx*p.c-dz*p.s,v=dx*p.s+dz*p.c
        for(const [tx,tz] of [[u*p.c,-u*p.s],[v*p.s,v*p.c]]){
          if(Math.hypot(tx,tz)>1e-6&&test(oldX+tx,oldZ+tz)){this.x+=tx;this.z+=tz;slid=true;break}
        }
      }
      if(!slid){
        if(test(oldX+dx,oldZ))this.x+=dx
        if(test(this.x,oldZ+dz))this.z+=dz
      }
    }
    this.base=ground(this.x,this.z)
 }
 advance(dt){
    const k=code=>+this.keys.has(code)
    const x=k('KeyD')-k('KeyA')+this.stick[0],z=k('KeyW')-k('KeyS')-this.stick[1]
    const speed=this.crouch?1.75:(k('ShiftLeft')||k('ShiftRight')?6.5:3.16)
    const rate=speed/Math.max(1,Math.hypot(x,z)),smooth=1-Math.exp(-dt*16.2)
    const c=Math.cos(this.yaw),s=Math.sin(this.yaw)
    this.vx+=((x*c+z*s)*rate-this.vx)*smooth
    this.vz+=((x*s-z*c)*rate-this.vz)*smooth
    if(Math.hypot(this.vx,this.vz)<.004)this.vx=this.vz=0
    const steps=Math.ceil(Math.hypot(this.vx,this.vz)*dt/.052)
    for(let i=0;i<steps;i++)this.step(this.vx*dt/steps,this.vz*dt/steps)
    const h=discFloor(this.x,this.z,this.base)+(this.crouch?.782:1.77)
    this.height+=(h-this.height)*(1-Math.exp(-dt*13))
    if(Math.abs(h-this.height)<.00035)this.height=h
    const a=k('ArrowRight')-k('ArrowLeft'),b=k('ArrowDown')-k('ArrowUp')
    if(a||b)this.rotate(a,b,dt*1.37)
    return !!(steps||a||b||x||z||this.height!==h)
 }
}
