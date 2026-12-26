"""Install the RB20 launch lens without changing the grid, saved cars or lap times.
Runs on the current offline edition so changes to the circuit, the other cars and
their assets survive subsequent RB20 builds. The new studio is loaded on demand.
"""
from pathlib import Path
HERE=Path(__file__).resolve().parent
def integrate(html):
    start='// RB20:lighting'
    end='// /RB20:lighting'
    light=start+'\n'+(HERE/'studio.js').read_text().strip()+'\n'+end
    if start in html:
        # Keep the installed camera controls and migrate the three-quarter
        # pose to the same lens, target and orbit radius as gallery.py.
        html=html.replace('[-2.164,.2983,30.1,0,.423,-.688]',
                          '[-2.170800,.343537,29.85248,0,.21455,-.63391]')
        html=html.replace('wing?4.168:wide?5.818:full?4.727:',
                          'wing?4.168:wide?6.01028:full?4.727:')
        a,b=html.split(start,1)
        return a+light+b.split(end,1)[1]
    def edit(old,new):
        nonlocal html
        assert html.count(old)==1,(old,html.count(old))
        html=html.replace(old,new)
    edit('// W11:renderer',light+'\n// W11:renderer')
    edit("const studioStart=location.hash==='#mp421-studio';", """const rbLaunch=/^#rb20-(front|studio|wing|head-on)$/.exec(location.hash);
const studioStart=location.hash==='#mp421-studio'||!!(rbLaunch&&rbLaunch[1]!=='wing');""")
    edit('const initialCar=studioStart?5:', 'const initialCar=rbLaunch?4:studioStart?5:')
    edit("if(studioStart||detailRequest||['#mp421',","if(rbLaunch||studioStart||detailRequest||['#mp421',")
    edit("if(location.hash==='#mp421-inspect'||studioStart)inspection.toggle();\nif(studioStart)inspection.front();",
         """if(location.hash==='#mp421-inspect'||studioStart||rbLaunch)inspection.toggle();
if(rbLaunch){
 if(rbLaunch[1]==='studio')inspection.launch();
 else if(rbLaunch[1]==='head-on')inspection.headOn();
 else inspection.wing()
}else if(studioStart)inspection.front();
let rb20Studio=null;""")
    edit(' detailCameras(views);',""" // RB20: photographically matched centreline and left front lenses.
 const launchWing=views[4].length,launchWide=launchWing+1,launchFront=launchWing+2;
 let lensDistance=5.85,lensGate=1.75,lensLift=0,lensCut=true;
 views[4].push([Math.PI,.309405,10.365,0,.2809,-2.78],
               [-2.170800,.343537,29.85248,0,.21455,-.63391],
               [Math.PI,.21015,25.73,0,.401,-1.917]);
 detailCameras(views);""")
    edit('  part=n;goal.set(views[selection][part]);','  part=n;lensCut=cut;goal.set(views[selection][part]);')
    edit('return {toggle,orbit,stop,front:', 'return {toggle,orbit,stop,wing:()=>setView(launchWing,true),launch:()=>setView(launchWide,true),headOn:()=>setView(launchFront,true),front:')
    edit('  aim.set(v.x+x,v.y+y,v.z+z);\n  const dist=5.85;',"""  const wing=state.rb20&&part===launchWing,wide=state.rb20&&part===launchWide;
  const full=state.rb20&&part===launchFront;
  const dist=5.85;
  const k=lensCut||!state.rb20?1:blend;lensCut=false;
  lensDistance+=k*((wing?4.168:wide?6.01028:full?4.727:dist)-lensDistance);
  lensGate+=k*((wing?2.815:wide?1.865:full?1.54:1.75)-lensGate);
  const small=clamp((740-innerHeight)/380,0,1),wideScreen=clamp((camera.aspect-1.61)/1,0,1);
  const rail=options.hud&&camera.aspect>1?(wing?.038+.082*small+.043*wideScreen:
    (wide||full)?.095+.213*small:0):0;
  lensLift+=k*((wing?.105*clamp((2.815-camera.aspect)/1.037,0,1):0)-rail-lensLift);
  aim.set(v.x+x,v.y+y+lensLift,v.z+z);""")
    edit('Math.cos(a)*Math.cos(b)).multiplyScalar(dist).add(aim);','Math.cos(a)*Math.cos(b)).multiplyScalar(lensDistance).add(aim);')
    edit('const gate=state.mp421&&part===3?1.5:1.75;','const gate=state.mp421&&part===3?1.5:lensGate;')
    edit(' if(state.mp421&&options.inspect&&options.studio){',""" if(state.rb20&&options.inspect&&options.studio){
   (rb20Studio??=makeRB20Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.mp421&&options.inspect&&options.studio){""")
    edit(" studio(){\n   if(!state.mp421||!options.inspect||options.paused)return;", """ wing(){
   if(!state.rb20||state.started||options.watch||options.paused)return;
   if(!options.inspect)inspection.toggle();
   inspection.wing();dirty=snap=true
 },
 studio(){
   if(!(state.rb20||state.mp421)||!options.inspect||options.paused)return;""")
    edit("const shortcuts={KeyL:'studio',","const shortcuts={KeyG:'wing',KeyL:'studio',")
    edit('    <button type="button" class="inspectStudio"',"""    <button type="button" class="inspectWing" hidden data-action="wing" aria-keyshortcuts="G" title="RB20 front wing (G)"><b>G</b> FRONT WING</button>
    <button type="button" class="inspectStudio" """.rstrip())
    edit('    #vd97 .inspectBar .inspectStudio{',"""    #vd97 .inspectBar .inspectWing{position:absolute;bottom:calc(100% + 8px);right:0;min-height:30px;gap:8px;padding:4px 12px;font:700 11px Arial,sans-serif;letter-spacing:1px;color:#fff}
    #vd97 .inspectWing b{color:var(--gold)}
    #vd97.portrait .inspectWing{bottom:calc(100% + 44px);right:50%;transform:translateX(50%)}
    #vd97 .inspectBar .inspectStudio{""")
    edit("    studioButton.hidden=!s.mp421;\n    if(s.mp421&&studioButton.getAttribute", """    find('inspectWing').hidden=!s.rb20;
    studioButton.hidden=!(s.mp421||s.rb20);
    if((s.mp421||s.rb20)&&studioButton.getAttribute""")
    return html
