// Orthographic floor plan in the polar coordinate system used to build the architecture.
import {positions,rad} from './walk.mjs'
import cars from './collection.json' with {type:'json'}
const NS='http://www.w3.org/2000/svg'
export class Plan {
 constructor(aside,move){
  this.el=aside
  const pt=(angle,r)=>[r*Math.sin(rad*angle),-r*Math.cos(rad*angle)]
  const arc=(a,b,r)=>`M${pt(a,r)} A${r} ${r} 0 0 1 ${pt(b,r)}`
  const sector=(a,r)=>`${arc(-a,a,r)}L0 0Z`
  const levels=[38.3,27.7,18.2]
  const labels=['#151b23','#1e2227','#27282a']
  const risers=[-1,1].map(s=>{
    const steps=[]
    for(const [front,count] of [[15.715,8],[24.15,11]]){
       for(let j=0;j<count;j++)steps.push(`<path d="${arc(s*50-4,s*50+4,front+j*.355)}"/>`)
    }
    return `<g stroke="#ccb088" stroke-width=".14" fill="none">${steps.join('')}</g>`
  }).join('')
  aside.innerHTML=`<div class="planHead"><b>展厅导览</b><button type="button" aria-label="关闭导览图" title="关闭导览图 (G)">×</button></div>
  <svg id="scheme" viewBox="-33 -40 66 47" role="group" aria-label="点击车型名称前往展台">
  <defs><linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#ecbd83" stop-opacity=".64"/><stop offset="1" stop-color="#ecbd83" stop-opacity="0"/></linearGradient></defs>
  ${levels.map((r,i)=>`<path d="${sector(54,r)}" fill="${labels[i]}"/>`).join('')}
  <path fill="${labels[2]}" d="M-6 -5H6V4.5H-6Z"/>
  <g fill="none" stroke="#999386" stroke-width=".13">${levels.map((r,i)=>`<path d="${arc(i?-46:-54,i?46:54,r)}"/>`).join('')}
  <path d="M${pt(-54,38.3)}L-6 -4.36V4.5H6V-4.36L${pt(54,38.3)}"/></g>
  ${risers}
  <text class="access" x="-22.8" y="-10.1">楼梯</text><text class="access" x="22.8" y="-10.1">楼梯</text>
  <text class="access" x="0" y="3.7">入口</text>
  ${positions.map((p,i)=>{
    const name=['X-01','MP4-21','E20','W11','W14','RB20','W17','SF-26','R26','R26/27','RB22','MAC-26','RB14/33','RB14/3'][i]
    return `<g class="carPin" tabindex="0" role="button" aria-label="${cars[i].team} ${name}" data-car-no="${i}" transform="translate(${p.x} ${p.z})">
    <circle r="${p.disc*.88}" fill="#090b10" stroke="#837461" stroke-width=".12"/>
    <g transform="rotate(${-p.yaw/rad}) scale(.87)" fill="#${cars[i].color}"><path d="M-.92 -2.18H.92V-1.69H.35L.74 .3 .32 .96 .2 1.77H.97V2.22H-.97V1.77H-.2L-.32 .96-.74 .3-.35-1.69H-.92Z"/><path fill="#adaca7" d="M-.95 -1.5h.4v.73h-.4zm1.5 0h.4v.73h-.4zm-1.5 2.34h.4v.68h-.4zm1.5 0h.4v.68h-.4z"/></g>
    <rect x="-3" width="6" y="-4.6" height="1.96" rx=".28" fill="#090a0de0"/>
    <text y="-3.09" fill="#f4efe3" font-size="${name.length>4?1.454:1.64}">${name}</text></g>`
  }).join('')}
  <g id="cursor" pointer-events="none">
    <path d="M0 0 -6 -8Q0 -11 6 -8Z" fill="url(#beam)"/>
    <circle fill="#d7a162" stroke="#171717" stroke-width=".15" r="1.05"/>
    <path d="M0 -1.9L.81 .63 0 .24-.81 .63Z" fill="#fff8e7" stroke="#482f13" stroke-width=".1"/>
  </g>
  </svg><div class="planFoot">G　显示或隐藏　·　点击车型前往展台</div>`
  this.pin=aside.querySelector('#cursor')
  for(const el of aside.querySelectorAll('.carPin')){
    const go=()=>move(+el.dataset.carNo)
    el.addEventListener('click',go)
    el.addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();e.stopPropagation();go()}})
  }
 }
 set(w){
    if(this.el.hidden)return
    this.pin.setAttribute('transform',`translate(${w.x.toFixed(3)} ${w.z.toFixed(3)}) rotate(${(w.yaw/rad).toFixed(2)})`)
 }
}
