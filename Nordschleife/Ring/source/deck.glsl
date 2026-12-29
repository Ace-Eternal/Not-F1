     // The atlas repeats at 1 km, with 12 m of padding from the next
     // section. Use metric gradients even on a page boundary.
     float roadIndex=floor(krCell.y);
     ivec2 tile=ivec2(floor(krCell.x)+floor(roadIndex/4096.)*122.,mod(roadIndex,4096.));
     vec4 face=texelFetch(krStyle,tile,0);
     vec3 tint=face.rgb*(255./110.);
     float kind=face.a*255.;
     float st=krSD.x,row=krCell.x;
     physical=vec2(st,-krSD.y);
     float section=floor(st*.001);
     vec2 atlas=vec2((st-section*1000.+12.)/1024.,(section+(krSD.y+12.)/24.)/21.);
     vec2 gradX=dFdx(krSD)/vec2(1024.,504.);
     vec2 gradY=dFdy(krSD)/vec2(1024.,504.);
     vec3 ink=textureGrad(krPaint,atlas,gradX,gradY).rgb;
     vec3 marks=textureGrad(krPatina,atlas,gradX,gradY).rgb;
     vec2 lane=vec2(.5+.45*sin(.00482*st),(krSD.y+8.)/20.);
     vec3 field=texture2D(krLane,lane).rgb;
     vec3 traffic=textureGrad(krTraffic,atlas,gradX,gradY).rgb;
     float distLine=min(st,20832.-st);
     ink.r=max(ink.r,1.-smoothstep(.105,.139+min(.24,fwidth(st)),distLine));
