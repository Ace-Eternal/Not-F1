const rank=[0,1,2,3,5,4,9,7,6,8,11,10]
function pose(i,t){
 const j=rank[i],slot=gpSlot(j),begin=3.3,stop=10.35+j*.235
 const start=-198-lag[i],v=24,S=start+v*begin,T=7.5-begin,u=Math.max(0,Math.min(1,(t-begin)/T))
 const left=22,arrival=stop-7.5
 const st=t<=begin?start+t*v:t<7.5?S+(slot.s-left-S)*u*u*(3-2*u)+v*T*u*(1-u)**2-10*T*u*u*(1-u):slot.s-Math.max(0,(stop-t)/arrival)**2*(left+(2*left-10*arrival)*Math.min(1,(t-7.5)/arrival))
 const change=5.12+j*.095-(i===0?.58:0)-(i===4?.91:i===8?.9:0),q=smooth(change,change+2.1,t)
 const gap=(i===3?1.15:i===8?-.55:0)*smooth(3.5,5.45,t)*(1-smooth(6,7.55,t)); return [st+gap,xs[i]+(slot.d-xs[i])*q]
}






