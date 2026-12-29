"""Karussell-only optics. Keep the other tracks' standalone render path intact."""


def replace(src, *pairs):
    for old, new in pairs:
        if src.count(old) != 1:
            raise ValueError("Check the shared shader: " + old[:68])
        src = src.replace(old, new)
    return src


def local_renderer(src):
    return replace(
        src,
        ("THREE.ACESFilmicToneMapping", "THREE.AgXToneMapping"),
        (
            "near:.5,far:207,left:-40,right:40,bottom:-36,top:36",
            "near:48,far:172,left:-18,right:18,bottom:-16,top:16",
        ),
        (
            "sun.shadow.normalBias=.025;sun.shadow.bias=-.00023",
            "sun.shadow.normalBias=.008;sun.shadow.bias=-.000056",
        ),
        (
            "v.x+Math.sin(v.yaw)*12,v.y,v.z-Math.cos(v.yaw)*12",
            "v.x+Math.sin(v.yaw)*4.3,v.y,v.z-Math.cos(v.yaw)*4.3",
        ),
        (
            "[[lightEast,80/2048],[lightNorth,72/2048]]",
            "[[lightEast,36/sun.shadow.mapSize.x],[lightNorth,32/sun.shadow.mapSize.y]]",
        ),
    )


def local_camera(src):
    return replace(
        src,
        ("v.formula?1.91:v.sport?2.093", "v.formula?1.74:v.sport?2.01"),
        (
            "Math.max(48.4,2*Math.atan(.63/aspect)*180/Math.PI)+speed*6.5",
            "Math.max(44.6,2*Math.atan(.63/aspect)*180/Math.PI)+speed*4.7",
        ),
        ("bank*.17+v.roll*.18", "bank*.112+v.roll*.18"),
    )


def local_optics(src):
    return replace(
        src,
        (
            "const pixels=[921600,1600000,3184000][quality];",
            """const highBudget=matchMedia('(pointer:coarse)').matches?3184000:8294400;
   const pixels=[921600,1944000,highBudget][quality];""",
        ),
        (
            "Math.min(devicePixelRatio||1,[1,1.25,1.9][quality]",
            "Math.min(Math.max(quality===2?1.25:1,devicePixelRatio||1),[1,1.35,2.0][quality]",
        ),
        (
            "const samples=quality===2&&hdr===THREE.HalfFloatType?2:0;",
            """const samples=quality===2&&hdr===THREE.HalfFloatType?Math.min(renderer.capabilities.maxSamples,4):0;
   const span=quality===2&&renderer.capabilities.maxTextureSize>=4096?4096:2048;
   if(sun.shadow.mapSize.x!==span){
      sun.shadow.map?.dispose();sun.shadow.map=null;sun.shadow.mapSize.set(span,span);
      renderer.shadowMap.needsUpdate=true;
   }""",
        ),
        ("(.10,.39,contrast)*.67", "(.10,.39,contrast)*.39"),
        ("(1.-sceneExtent.x)*1.4", "(.096+1.-sceneExtent.x)*1.4"),
        ("(c+glow*.82)*vec3(1.026,1.01,.993)", "(c+glow*.34)*vec3(1.008,1.0,.994)"),
        ("c*=1.-.18*smoothstep", "c*=1.-.115*smoothstep"),
        ("c,1.035);", "c,1.093);"),
        ("?.0043*smooth(13,50,Math.abs(vSpeed))", "?.0034*smooth(12,44,Math.abs(vSpeed))"),
    )


def broadcast_lens(src):
    from pathlib import Path

    exposure = (Path(__file__).parent / "shutter.glsl").read_text()
    a = src.index("   if(panning>.5){")
    b = src.index("   vec3 glow=", a)
    src = src[:a] + exposure + src[b:]
    return replace(
        src,
        (
            "p.y<1.14&&abs(p.x)<1.07&&p.z<2.15&&p.z> -2.64;",
            "p.y<1.27&&abs(p.x)<1.055&&p.z<2.82&&p.z> -2.68;",
        ),
        (
            "state.x01&&options.inspect&&options.studio&&inspection.mainLens()?1:0;",
            "quality===2&&options.view===2?Math.max(2.,camera.position.distanceTo(car.root.position)):0;",
        ),
        (
            "gl_FragColor.rgb+=(grain-.5)*.008;",
            """
    // Mild display contrast around middle grey after the linear highlight rolloff.
    vec3 rgb=clamp(gl_FragColor.rgb,0.,1.);
    rgb+=rgb*(1.-rgb)*((rgb-.48)*1.01-.103);
    gl_FragColor.rgb=rgb+(grain-.5)*.0075;""",
        ),
    )


def still_camera(src):
    return replace(
        src,
        ("function resize(quality){", "function resize(quality,paperWidth=0){"),
        (
            "renderer.setSize(w,h,false);camera.aspect=innerWidth/innerHeight;",
            """if(paperWidth){w=paperWidth;h=Math.round(w*9/16)}
   renderer.setSize(w,h,false);camera.aspect=paperWidth?w/h:innerWidth/innerHeight;""",
        ),
        ("const samples=quality===2&&", "const samples=!paperWidth&&quality===2&&"),
        (
            "v.copy(camera.position).addScaledVector(sunDir,300).project(camera);",
            """uniforms.src.value=finder?.active?finder.accumulate(image):image.texture;
  v.copy(camera.position).addScaledVector(sunDir,300).project(camera);""",
        ),
    )
