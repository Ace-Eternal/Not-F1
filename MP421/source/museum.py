"""Add the matched lens and studio control to the existing garage."""
def update(html):
    if 'const studioStart=' in html:return html
    def replace(a,b):
        nonlocal html
        assert html.count(a)==1,(a,html.count(a))
        html=html.replace(a,b)
    replace("[3.14159,.29,20.4,0,.402,-1.733]", "[Math.PI,.1914,18.520443,0,.495,-1.86683]")
    replace("const initialCar=", "const studioStart=location.hash==='#mp421-studio';\nconst initialCar=studioStart?5:")
    replace("if(detailRequest||['#mp421',","if(studioStart||detailRequest||['#mp421',")
    replace("const options={sound:true,", "const options={studio:studioStart,sound:true,")
    replace("const actions={", """const actions={
 studio(){
   if(!state.mp421||!options.inspect||options.paused)return;
   options.studio=!options.studio;dirty=snap=true
 },""")
    replace("const shortcuts={KeyB:","const shortcuts={KeyL:'studio',KeyB:")
    replace("if(options.inspect)setView(0,true);", """if(options.inspect)setView(0,true);
  else options.studio=false;""")
    replace("return {toggle,orbit,stop,tyre:", "return {toggle,orbit,stop,front:()=>setView(3,true),tyre:")
    replace("const aspect=camera.aspect;\n  camera.fov=clamp(2*Math.atan(Math.tan(f*Math.PI/360)*Math.max(1,1.75/aspect))","""const aspect=camera.aspect;
  const gate=state.mp421&&part===3?1.5:1.75;
  camera.fov=clamp(2*Math.atan(Math.tan(f*Math.PI/360)*Math.max(1,gate/aspect))""")
    replace(" mountCar(nextVehicle[selection]);", " options.studio=false;mountCar(nextVehicle[selection]);")
    replace('    <button type="button" class="inspectModel"',"""    <button type="button" class="inspectStudio" hidden data-action="studio" aria-keyshortcuts="L" title="Studio or circuit lighting (L)"></button>
    <button type="button" class="inspectModel" """.rstrip())
    replace("    #vd97 .inspectBar button:hover","""    #vd97 .inspectBar .inspectStudio{position:absolute;bottom:calc(100% + 8px);left:0;min-height:30px;gap:8px;padding:4px 12px;font:700 11px Arial,sans-serif;letter-spacing:1px;color:#fff}
    #vd97 .inspectStudio b{color:var(--gold)}
    #vd97 .inspectStudio[aria-pressed=true]{border-color:#ff622f;background:#23191bf2}
    #vd97.portrait .inspectStudio{left:50%;transform:translateX(-50%)}
    #vd97 .inspectBar button:hover""")
    replace("    const inspect=!!o.inspect, showing=", """    const studioButton=find('inspectStudio');
    studioButton.hidden=!s.mp421;
    if(s.mp421&&studioButton.getAttribute('aria-pressed')!==String(o.studio)){
      studioButton.setAttribute('aria-pressed',String(o.studio));
      studioButton.innerHTML='<b>L</b> '+(o.studio?'TRACK LIGHT':'STUDIO LIGHT')
    }
    const inspect=!!o.inspect, showing=""")
    replace("if(location.hash==='#mp421-inspect')inspection.toggle();","""if(location.hash==='#mp421-inspect'||studioStart)inspection.toggle();
if(studioStart)inspection.front();
let mp421Studio=null;""")
    replace(" followLight(state);\n districts.update(clock,camera,quality);", """ if(state.mp421&&options.inspect&&options.studio){
   (mp421Studio??=makeMP421Studio())();
   lastReflection=false;lastShadow=-1;
 }else{
 followLight(state);
 districts.update(clock,camera,quality);""")
    replace(" film.render(dt);\n if(boot)", " film.render(dt);\n }\n if(boot)")
    return html
