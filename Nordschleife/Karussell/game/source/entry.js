// Use the selected Vale Dourado car and camera on both Nordschleife routes.
if (carKeys.includes('sf26') && /\/(?:index\.html)?$/i.test(location.pathname)) {
  const grid=find('.broadcast'),links=document.createElement('div');
  // Portable editions which split the engine out of Vale ship only the
  // short practice sector. The installed game includes the complete lap.
  const full=!document.querySelector('script[src$="Nordschleife/Karussell/game/assets/engine.js"]');
  const routes=[
    ['U','krEntry','Karussell','Karussell','452 米练习'],
    ['I','ringEntry','Nordschleife','纽北全圈','20.832 km']
  ].slice(0,full?2:1);
  style.textContent+=`
    #vd97 .broadcast:not(.grid) .eifel,#vd97.gpActive .eifel,#vd97.gpActive .routeChoice{display:none}
    #vd97 .broadcast .eifel{border:1px solid #d9ff6985;color:#d9ff69}
    #vd97 .broadcast .eifel kbd{color:#d9ff69}
    #vd97 .broadcast .ringEntry{background:#d9ff69;color:#101910;border-color:#d9ff69}
    #vd97 .broadcast .ringEntry kbd{color:inherit}
    #vd97 .broadcast.grid .ringEntry:hover{background:#edffaa;color:#101910}
    #vd97 .sheet .routeChoice{display:flex;gap:6px;margin:0 0 9px}
    #vd97 .sheet .eifel{background:#b6ee4010;border:1px solid #d9ff6985;color:#d9ff69;letter-spacing:.65px;line-height:1.35}
    #vd97 .sheet .eifel small{display:block;font-size:10px;font-weight:500}
    #vd97 .broadcast .krEntry:hover,#vd97 .sheet .eifel:hover{background:#435222}
    @media(max-width:1160px){#vd97:not(.narrow) .broadcast.grid button{padding-inline:8px;gap:5px}}
    @media(max-width:1030px){#vd97:not(.narrow) .broadcast.grid button{padding-inline:6px;letter-spacing:.4px}}
    @media(max-width:920px){#vd97:not(.narrow) .broadcast.grid{max-width:calc(100% - 236px);justify-content:center;flex-wrap:wrap}}
  `;
  function enter(path){
    if (grandPrix||woodlandTrip||hud.classList.contains('gpMenu')||options.inspect||options.watch)return;
    const model=carKeys[selection]==='w14-original'?'w14':carKeys[selection];
    location.href='Play/'+path+'.html#'+model+(options.view===1?'-cockpit':'-chase');
  }
  links.className='routeChoice';
  for(const [key,cls,path,label,detail] of routes){
    const track=document.createElement('button'),option=document.createElement('button');
    for(const link of [track,option]){
      link.className='eifel '+cls;link.type='button';link.onclick=()=>enter(path);
      link.title='驾驶当前赛车进入 '+label+' · '+detail;
      link.setAttribute('aria-keyshortcuts',key);
    }
    track.innerHTML='<kbd>'+key+'</kbd> '+label;
    option.innerHTML=key+'　·　'+label+'<small>'+detail+'</small>';
    entry.after(track);
    links.prepend(option);
  }
  find('.switch').after(links);
  addEventListener('keydown',e=>{
    if(e.repeat||e.ctrlKey||e.metaKey||e.altKey||e.defaultPrevented)return;
    const pick=routes.find(r=>e.code==='Key'+r[0]);if(!pick)return;
    if(!options.paused && (!grid.classList.contains('grid')||state.started))return;
    if(!grandPrix&&!hud.classList.contains('gpMenu')&&!woodlandTrip&&!options.inspect&&!options.watch){e.preventDefault();enter(pick[2])}
  });
}
