"""Add the 2006 wing shortcuts to the shared garage, retaining the RB20 views."""
WING_VIEWS=""" // MP421:wing views
 const wingBase=views[5].length-3;
 const wingLenses=[
  // yaw, elevation, FOV, target XYZ, orbit radius, aspect gate
  [Math.PI-.0065,.2547,9.91,0,.259,-2.428,5.355,1.77],
  [Math.PI-.245,.238,8.31,-.483,.3515,-2.384,1.56,1.61],
  [Math.PI+.245,.238,8.31, .483,.3515,-2.384,1.56,1.61],
  [2.235,.118,12.90,.268,.282,-2.408,1.235,1.67],
  [Math.PI-.704,.305,10.15,-.498,.336,-2.397,1.534,1.67],
  [Math.PI+.869,.387,12.34,-.539,.318,-2.425,1.572,1.67],
  // Keep the dark seal between the true flap tip and its mirror in frame.
  [Math.PI-.022,.231,7.76,-.526,.282,-2.492,1.566,1.49],
  [Math.PI+.022,.231,7.76, .526,.282,-2.492,1.566,1.49]
 ];
 views[5].splice(wingBase,0,...wingLenses.map(v=>v.slice(0,6)));
 function wingInMotion(){
   // The orbit remains live after release until its damping reaches
   // the goal. Changes to the inspection lens use the same criterion.
   if(drag!==null)return true;
   for(let j=0;j<p.length;j++){
     if(Math.abs(p[j]-goal[j])>(j===2?.003:.00012))return true
   }
   return false
 }
 function inspectWing(shortcut){
   if(!state.mp421){setView(launchWing,true);return}
   if(shortcut!==undefined){setView(wingBase+shortcut,true);return}
   const i=part-wingBase;
   setView(wingBase+(i>=0&&i<wingLenses.length?(i+1)%wingLenses.length:0),true)
 }
 // /MP421:wing views"""
WING_START="""const mp421WingStart=['#mp421-wing','#mp421-wing-right','#mp421-wing-left',
 '#mp421-wing-gap','#mp421-wing-inner','#mp421-wing-outer',
 '#mp421-wing-middle-right','#mp421-wing-middle-left'].indexOf(location.hash);"""

def install(html):
    def edit(old,new):
        nonlocal html
        assert html.count(old)==1,(old,html.count(old))
        html=html.replace(old,new)
    start="}else if(mp421WingStart>=0)inspection.wing(mp421WingStart);"
    flag="const studioStart=mp421WingStart>=0||"
    if 'const mp421WingStart=' in html:
        # Refresh existing cameras as well as installing into a clean game.
        i=html.index(" // MP421:wing views")
        j=html.index(" // /MP421:wing views",i)+len(" // /MP421:wing views")
        html=html[:i]+WING_VIEWS+html[j:]
        i=html.index('const mp421WingStart=')
        j=html.index("location.hash==='#mp421-studio'",i)
        html=html[:i]+WING_START+'\n'+flag+html[j:]
        if 'wing:inspectWing,wingInMotion,' not in html:
            edit('wing:inspectWing,','wing:inspectWing,wingInMotion,')
        return html.replace('}else if(mp421WingStart)inspection.wing();',start)
    edit('const studioStart=location.hash===',WING_START+'\n'+flag+'location.hash===')
    edit('}else if(studioStart)inspection.front();',start+'\nelse if(studioStart)inspection.front();')
    edit('if(!state.rb20||state.started||options.watch||options.paused)return;',
         'if(!(state.rb20||state.mp421)||state.started||options.watch||options.paused)return;')
    edit("find('inspectWing').hidden=!s.rb20;",
         "find('inspectWing').hidden=!(s.rb20||s.mp421);")
    edit('title="RB20 front wing (G)"','title="Front wing (G)"')
    # The last three indices continue to hold the shared tyre views.
    edit(' detailCameras(views);'," detailCameras(views);\n" + WING_VIEWS)
    edit('wing:()=>setView(launchWing,true)','wing:inspectWing,wingInMotion')
    edit('[Math.PI,.1914,18.520443,0,.495,-1.86683]',
         '[Math.PI-.0035,.1914,18.520443,.0025,.495,-1.86683]')
    edit('  const k=lensCut||!state.rb20?1:blend;lensCut=false;',"""  const wingLens=state.mp421?wingLenses[part-wingBase]:null;
  const k=lensCut||!(state.rb20||state.mp421)?1:blend;lensCut=false;""")
    edit('lensDistance+=k*((wing?', 'lensDistance+=k*((wingLens?wingLens[6]:wing?')
    edit('lensGate+=k*((wing?', 'lensGate+=k*((wingLens?wingLens[7]:wing?')
    edit('const rail=options.hud&&camera.aspect>1?(wing?',"""const rail=options.hud&&camera.aspect>1?(wingLens?
    (part===wingBase?.022+.039*small:.008+.012*small):wing?""")
    edit('  const gate=state.mp421&&part===3?1.5:lensGate;',"""  // Slight clockwise roll of the reference camera, never of the chassis.
  if(state.mp421&&(part===3||part===wingBase)){
    camera.rotateZ(.0107*Math.exp(-4.*Math.pow(Math.sin(a-Math.PI),2)));
  }
  const gate=state.mp421&&part===3?1.5:lensGate;""")
    edit('goal[2]=clamp(goal[2]*Math.exp(clamp(e.deltaY*(e.deltaMode?.036:.0018),-.235,.235)),5.1,state.hybrid?74:61)',
         'goal[2]=clamp(goal[2]*Math.exp(clamp(e.deltaY*(e.deltaMode?.036:.0018),-.235,.235)),state.mp421&&wingLenses[part-wingBase]?2.2:5.1,state.hybrid?74:61)')
    edit('Math.max(1,gate/aspect))*180/Math.PI,5,113);','Math.max(1,gate/aspect))*180/Math.PI,wingLens?2.2:5,113);')
    return html
