"""Compile the accepted dry road response against the continuous Ring UVs."""
from pathlib import Path

src=Path(__file__).resolve().parent
base=src.parents[1]/'Karussell/game/source'

def pavement():
    js=(base/'paving.js').read_text()
    a=js.index('   vec3 krLand(vec2 p){')
    b=js.index(' `;\n const surface=',a)
    js=js[:a]+'   ${ringVergeGLSL}\n   vec3 krLand(vec2 xy){return ringVerge(xy);}\n'+js[b:]
    js=js.replace('Object.assign(sh.uniforms,uniforms);','Object.assign(sh.uniforms,uniforms);bindRingVerge(sh);')
    a=js.index('     vec4 face=texture2D(krStyle')
    b=js.index('     vec2 drift=',a)
    js=js[:a]+(src/'deck.glsl').read_text()+js[b:]
    a=js.index('     float bowl=')
    b=js.index('     float lip=',a)
    js=js[:a]+'     float bowl=smoothstep(-.45,-.005,krPlate);\n'+js[b:]
    js=js.replace('const N=13200;', 'const N=44300;')
    js=js.replace('   const pockets=Array.from({length:119},()=>207+132*rnd());','''   const pockets=Array.from({length:390},()=>2+20827*rnd());
   const seams=[...K.joints,...K.littleJoints];''')
    js=js.replace('K.joints[Math.floor(rnd()*K.joints.length)]','seams[Math.floor(rnd()*seams.length)]')
    js=js.replace('208+131*rnd()','K.joints[0]+(K.joints[K.joints.length-1]-K.joints[0])*rnd()')
    js=js.replace('13+500*rnd()','2+20827*rnd()')
    js=js.replace('const k=Math.floor(s/18);','const k=Math.floor(s/74);')
    js=js.replace('const seam=choice<.13,rubber=choice>=.13&&choice<.245,lip=choice>=.245&&choice<.52;', '''const seam=choice<.031,rubber=choice>=.031&&choice<.13,lip=choice>=.13&&choice<.22;''')
    js=js.replace('j=rubber?83+24.5*Math.pow(roll,.38):side?54.012+3.2*roll*roll:21.983-.78*roll;', '''const inBowl=seam||karOnSlab(s,(krOffset(s,'ci')+krOffset(s,'co'))*.5);
        j=!inBowl?(side?110.4-1.15*roll:12.6+1.39*roll):(rubber?83+24.5*Math.pow(roll,.38):side?54.012+3.2*roll*roll:21.983-.78*roll);''')
    js=js.replace('mesh.visible=block||distance<','mesh.visible=(block&&distance<290)||distance<')
    return js
