// The camera pivots about a static tripod. A point travelling with the
// subject remains sharp, all other points sweep across the film gate.
if(panning>.5){
   float focus=panning;
   vec2 ray=(tc-.5)*lensScale;
   vec2 omega=velocity.xy/focus;
   vec2 trail=(omega+ray*dot(ray,omega))*(1./224.)/lensScale;
   trail/=max(1.,length(trail)/.024);
   float lens=.036/lensScale.x;
   float coc=lens*lens/(4.6*.036*max(.05,focus-lens))*abs(z-focus)/max(z,.5);
   vec2 disc=min(.008,coc)*vec2(.5,.5*lensScale.x/lensScale.y);
   if(!inVehicle(tc,z) && length((abs(trail)+disc)/texel)>.7){
      vec3 sum=c;
      float weights=1.;
      float phase=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005838))));
      vec2 dir=vec2(cos(phase*6.2832),sin(phase*6.2832));
      for(int j=0;j<14;j++){
         float t=(float(j)+phase)/14.;
         dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
         vec2 sampleAt=tc+trail*(t-.5)+disc*dir*sqrt(fract(t*5.));
         float other=viewDist(sampleAt);
         if(!inVehicle(sampleAt,other)){
            float w=1.-.24*abs(2.*t-1.);
            sum+=readScene(sampleAt)*w;
            weights+=w;
         }
      }
      c=sum/weights;
   }
}
