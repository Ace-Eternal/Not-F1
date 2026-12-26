// The horizontal centreline and banked racing surface are immutable. The scenery
// height field may only move outside the road, gravel beds, safety rail and pits.
const spectatorBanks=[
  [272,-1,27,4,7,'aurora',0x0f4947,true],[339,-1,26,5,9,'vale',0xba382c,true],[403,-1,27,4,6,'vento',0x375075,false],
  [1076,-1,32,3,6,'summit',0x0f4947,false],
  [1594,-1,29,4,8,'serra',0xba382c,false],[1653,-1,32,5,11,'radio',0x375075,true],
  [1718,-1,31,4,10,'vale',0x0f4947,true],[1945,1,28,3,5,'cafe',0xba382c,false],
  [2637,1,29,3,6,'aurora',0x375075,false],
  [2752,-1,28,4,9,'vento',0x0f4947,true],[2804,-1,28,4,8,'vale',0xba382c,true],[2858,-1,28,4,6,'serra',0x375075,false]
 ];
const benches=spectatorBanks.map(([s,side,gap,bays,n])=>{
 const p=sample(s);
 return {p,x:p.x+p.rx*gap*side,z:p.z+p.rz*gap*side,y:roadY(s,gap*side)+.75,side,width:bays*4.21,d:n*.818};
});
const supportArea=[
   [132,1,24,'resgate'],[387,1,17.6,'track'],[679,-1,22,'visita'],
   [833,1,24.76,'track'],[1174,-1,22.5,'visita'],[1529,-1,24.4,'resgate'],
   [1753,-1,22,'visita'],[1874,1,19.8,'track'],[2025,1,22.2,'resgate'],
   [2491,1,21.6,'track'],[2607,1,26,'resgate'],[2860,1,20,'track'],[2963,-1,21,'resgate']
 ];
const rescuePads=supportArea.map(([s,side,d])=>{
 const p=sample(s);
 return {x:p.x+p.rx*side*d,z:p.z+p.rz*side*d,p,height:roadY(s,d*side)+.185}
});
// Plan and profile of the causeways. An eased transition at the half-span avoids
// a step at the deck joint. Terrain and vehicles share the same reference.
function approachHeight(x){
 const dx=Math.max(0,Math.abs(x)-361);
 return 19.8+(x<0?-3.05:1.64)*smooth(0,x<0?157:53,dx)
}
const lakeLevel=-7.8;
const port={x:695,z:294,angle:-.134,origin:-31.85,level:.393,steps:31};
const pierPoint=(u,v)=>[port.x+Math.cos(port.angle)*u+Math.sin(port.angle)*v,port.z-Math.sin(port.angle)*u+Math.cos(port.angle)*v];
function rampAt(u){const m=Math.max(0,u-15);return [port.origin-.34-.00089*m*m,port.level-.176+Math.min(25.6,m*.153)]}
function pierCoords(x,z){
 const dx=x-port.x,dz=z-port.z,c=Math.cos(port.angle),s=Math.sin(port.angle);
 return [dx*c-dz*s,dx*s+dz*c]
}
// One survey line controls the causeway junctions, graded foreshore and
// building setbacks. The parametrisation follows the reservoir's long axis.
const waterfrontPlots=[];
const avenue={
  east:Math.atan2((495-Math.sin(.122)*487-520)/296,(613+Math.cos(.122)*487-621)/367),
  west:Math.atan2((495+Math.sin(.122)*532-520)/296,(613-Math.cos(.122)*532-621)/367),
  start:Math.hypot((495-Math.sin(.122)*487-520)/296,(613+Math.cos(.122)*487-621)/367),
  end:Math.hypot((495+Math.sin(.122)*532-520)/296,(613-Math.cos(.122)*532-621)/367),
  blocks:[.29,.587,.91,1.218,1.527,1.792,2.118,2.412],
  radius(a){
    return 1.119+(this.start-1.119)*(1-smooth(-.204,.238,a))+(this.end-1.119)*smooth(2.579,3.041,a)
  },
  rise(a){
    return 21.44+3.16*smooth(-.041,.614,a)+5.2*smooth(.608,1.429,a)
            -19.43*smooth(1.571,2.554,a)+6.38*smooth(2.596,3.012,a)
  },
  coords(x,z){
    const dx=(x-621)/367,dz=(z-520)/296,a=Math.atan2(dz,dx);
    return [a,(Math.sqrt(dx*dx+dz*dz)-this.radius(a))*327]
  },
  sample(a,d=0){
    const r=this.radius(a)+d/327;
    return [621+367*r*Math.cos(a),this.rise(a)+d*.041,520+296*r*Math.sin(a)]
  },
  // Ease into the lakeside town from either ramp. Both the traffic and
  // the road builders use this curve, including the sloped cross-section.
  divisions:306,
  corner(a,d=0){
    const da=(this.west-this.east)/this.divisions,turn=9*da;
    const west=a>this.west-turn;
    if(!west&&a>this.east+turn)return this.sample(a,d);
    const side=west?-1:1,end=west?this.west:this.east;
    const t=clamp((a-end)*side/turn,0,1),r=1-t;
    const head=end+side*turn;
    const u=west?-505:460,v=-d*1.491;
    const c=Math.cos(.122),s=Math.sin(.122);
    const from=[613+c*u+s*v,approachHeight(u),495-s*u+c*v];
    const to=this.sample(head,d);
    const tangent=this.sample(head-turn*.01*side,d);
    const k=side*(14.875+Math.min(7,d)*.6);
    const bow=[from[0]+k*c,from[1],from[2]-k*s];
    return from.map((val,i)=>val*r*r*r+3*r*r*t*bow[i]+3*r*t*t*(to[i]+(tangent[i]-to[i])*(53+d*1.6))+to[i]*t*t*t)
  },
  deck(a,d=0){
    const [x,y,z]=this.corner(a,d);
    return [x,Math.max(y-.043,ground(x,z)+.151)+.019,z]
  },
  clear(x,z,pad=0){
    if(z<390)return true;
    if(Math.abs(.1217*(x-613)+.99256*(z-495))<11+pad)return false;
    if((x<144&&z<599||x>1048&&z<488)&&z>411&&
       (Math.hypot(x-1084,z-446)<39+pad||Math.hypot(x-98,z-571)<43+pad))return false;
    const [a,d]=this.coords(x,z);
    if(a<this.east-.037||a>this.west+.037)return true;
    if(Math.abs(d)<8.7+pad)return false;
    if(a>this.blocks[0]-.016-pad/327&&a<this.blocks.at(-1)+.016+pad/327&&Math.abs(d-68.9)<5.22+pad)return false;
    if(d< -35-pad||d>73+pad)return true;
    return !this.blocks.some(b=>Math.abs(a-b)*327<5.41+pad)
  },
  grade(x,y,z){
    if(z<376)return y;
    const [a,d]=this.coords(x,z);
    if(a<this.east-.083||a>this.west+.068||d< -71||d>149)return y;
    const fade=smooth(this.east-.083,this.east-.005,a)*(1-smooth(this.west+.001,this.west+.068,a));
    const lane=smooth(-71,-31,d)*(1-smooth(97,149,d));
    return mix(y,this.rise(a)+d*.041-.18,fade*lane)
  }
};
function inlet(x,z){
 const coast=Math.hypot((x-621)/367,(z-520)/296);
 return 1-smooth(.79,1.06,coast+.067*(noise2(.019*x,.019*z)-.5))
}
function relief(x,z){
 const mound=-14+54*noise2(x*.004+9,z*.004)+22*noise2(x*.011,z*.011+39);
 const foot=6*noise2(x*.033,z*.033)+1.6*noise2(x*.12,z*.12);
 return Math.max(-6.2,mound+foot);
}
function ground(x,z){
 let q=nearRoad(x,z),abs=Math.abs(q.d),t=relative(q.s);
 let flat=1-smooth(105,192,Math.abs(t-21)),w=mix(21,42,flat);
 let h=roadY(q.s,clamp(q.d,-18,18));
 let shore=smooth(7,10,abs)*smooth(155,200,Math.abs(t));
 let gripBed=1-smooth(11.4,12.5,limit(q.s,q.d<0?-1:1));
 let rise=(noise2(x*.031,z*.031)*2-.86)*.097*shore*gripBed;
 let offsite=relief(x,z);
 // Beyond the lower hairpin the same valley continues into the estuary.
 offsite-=smooth(535,685,x)*smooth(-227,-73,z)*(1-smooth(162,255,z))*Math.max(0,offsite-11)*.75;
 let y=mix(h-.062+rise,offsite,smooth(w,w+57,abs));
 // Terraced orchard above the first crest, and the service road depression.
 const hamlet=smooth(335,489,x)*(1-smooth(685,842,x))*(1-smooth(-470,-361,z));
 const shelf=36+(.159*(-442-z))+.037*(x-537)+8*noise2(x*.024,z*.021);
 y=mix(y,shelf,hamlet*smooth(20,69,abs));
 const meadows=smooth(114,153,x)*(1-smooth(332,425,x))*smooth(74,143,z);
 y=mix(y,-.4+12*noise2(x*.012,z*.012),meadows*smooth(21,55,abs)*.91);
 // Flatten the actual rotated footprints of the stands. Keep their back
 // rows clear of rising terrain on the downhill side of each hairpin.
 if(abs>18){
   for(const pad of benches){
     const dx=x-pad.x,dz=z-pad.z;if(Math.abs(dx)>37||Math.abs(dz)>37)continue;
     const along=Math.abs(dx*pad.p.tx+dz*pad.p.tz);
     const back=pad.side*(dx*pad.p.rx+dz*pad.p.rz);
     const padBlend=(1-smooth(pad.width+1,pad.width+10,along))*smooth(-10,-2,back)*(1-smooth(pad.d+2,pad.d+14,back));
     const grade=pad.y-.51+.376*clamp(back,0,pad.d);
     y=mix(y,grade,padBlend*smooth(18,21.3,abs));
   }
 }
 if(abs>12&&abs<49){
   for(let a of rescuePads){
     const dx=x-a.x,dz=z-a.z;
     if(Math.abs(dx)>18||Math.abs(dz)>18)continue;
     const u=dx*a.p.tx+dz*a.p.tz,v=dx*a.p.rx+dz*a.p.rz;
     y=mix(y,a.height,(1-smooth(8.1,13.6,Math.abs(u)))*(1-smooth(5,9.1,Math.abs(v)))*smooth(12,15,abs));
   }
 }
 // Form a cut-and-fill terrace for the hauliers on the infield side.
 if(x>20&&x<139&&z>-166&&z<125){
    const weight=smooth(20,28,x)*(1-smooth(93,139,x))*smooth(-166,-123,z)*(1-smooth(86,125,z));
    y=mix(y,-.118,weight)
 }
 // Approach the water continuously from the outer perimeter only.
 y=mix(y,lakeLevel-8+3.7*noise2(x*.021,z*.022),inlet(x,z)*smooth(18.6,51,-q.d));
 if(x>654&&x<950&&z>168&&z<304){
    const [u,v]=pierCoords(x,z),ax=Math.abs(u),run=port.origin+7.61;
    // Bench cut and landing. The last tread meets the timber ramp exactly.
    const plateau=(1-smooth(15.8,39,ax))*smooth(-71,-40.7,v)*(1-smooth(run,run+6,v));
    y=mix(y,port.level-.193,plateau);
    const fall=mix(port.level-.34,lakeLevel+1.73,clamp((v-run)/9.3,0,1));
    y=mix(y,fall,(1-smooth(3.36,8,ax))*smooth(run-2,run+.7,v)*(1-smooth(-15,-11,v)));
    const [zAxis,bed]=rampAt(u);
    y=mix(y,bed,smooth(8,13,u)*(1-smooth(185,222,u))*(1-smooth(5,27,Math.abs(v-zAxis))));
 }
 if(abs>140)y=avenue.grade(x,y,z);
 if(z>355&&z<645&&abs>115){
   const c=Math.cos(.122),s=Math.sin(.122);
   const u=c*(x-613)-s*(z-495),v=s*(x-613)+c*(z-495);
   const k=(u<0?smooth(404,482,-u)*(1-smooth(532,554,-u)):smooth(332,366,u)*(1-smooth(490,521,u)))*(1-smooth(10,31,Math.abs(v)));
   y=mix(y,approachHeight(u)-.184,k)
 }
 return y;
}
function reserveScenery(x,z,q,id) {
 const s=q.s,d=q.d,a=Math.abs(d),t=relative(s);
 if(!avenue.clear(x,z,3.46))return true;
 if(z>355&&Math.abs(.1217*(x-613)+.99256*(z-495))<18)return true;
 if(x>676&&z>160&&z<294){
   const [u,v]=pierCoords(x,z);
   if(u>-25&&u<208&&Math.abs(v-rampAt(u)[0])<10.8)return true;
 }
 if(a<33&&supportArea.some(([p,side])=>d*side>0&&Math.abs(s-p)<11))return true;
 if(inlet(x,z)>.23&&d<-16)return true;
 if(a>106&&z>170&&x>506)return true;
 if(Math.abs(t)<188&&a<45)return true;
 if(s>210&&s<456&&d<0&&a<53)return true;
 if(s>494&&s<665&&d<0&&a<29)return true;
 if(s>815&&s<1185&&d<0&&(a<128||z<-415||id!==5))return true;
 if(s>1271&&s<1517&&(a<36||Math.abs(s-1407)<22))return true;
 if(s>1540&&s<1812&&d<0&&a<72)return true;
 if(s>1810&&s<2020&&d>0&&a<51)return true;
 if(s>2044&&s<2527&&d<0&&(a<147||id!==5))return true;
 if(s>2480&&s<2735&&d>0&&a<42)return true;
 if(s>2701&&s<2903&&d<0&&a<58)return true;
 if((Math.abs(s-186)<13||Math.abs(s-875)<19||Math.abs(s-2584)<17)&&a<48)return true;
 return false
}
function pitExtension(s){
 return 1.512*smooth(-61,-55,s)*(1-smooth(95,101,s))
}
