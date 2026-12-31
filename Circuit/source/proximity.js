// Short-range, view-space ambient visibility for contact between articulated
// parts, tyres and road, vegetation and surrounding surfaces. Reconstruct the
// less discontinuous one-sided derivative at silhouettes. The horizon in a
// given direction is counted only once, even if multiple samples cover it.
function makeProximityPass(uniforms,vertexShader,sceneUV){
 const T=THREE;
 const target=new T.WebGLRenderTarget(8,8,{type:hdr,depthBuffer:false,
     format:T.RGFormat,minFilter:T.NearestFilter,magFilter:T.NearestFilter});
 const texel={value:new T.Vector2()},extent={value:new T.Vector2(1,1)},enabled={value:0};
 Object.assign(uniforms,{contactField:{value:target.texture},contactTexel:texel,contactEnabled:enabled,contactExtent:extent});
 const shader=new T.ShaderMaterial({depthWrite:false,depthTest:false,vertexShader,uniforms,fragmentShader:`
   varying vec2 tc;
   ${sceneUV}
   uniform vec2 lensScale;
   uniform sampler2D zBuffer;
   uniform float nearClip;
   float readZ(vec2 uv){
      float k=nearClip/4600.;
      return nearClip/max(k,1.-texture2D(zBuffer,sceneUV(uv)).r*(1.-k));
   }
   vec3 positionAt(vec2 uv){
      return vec3((uv-.5)*lensScale,-1.)*readZ(uv);
   }
   vec3 along(vec2 uv,vec2 stepUV,vec3 centre){
      vec3 low=centre-positionAt(uv-stepUV);
      vec3 high=positionAt(uv+stepUV)-centre;
      return abs(low.z)<abs(high.z)?low:high;
   }
   float elevation(vec2 uv,vec3 centre,vec3 normal,float invR2){
      vec3 diff=positionAt(uv)-centre;
      float d2=max(dot(diff,diff),1.e-9);
      float slope=max(.0,dot(diff,normal)*inversesqrt(d2)-.091);
      return slope*max(.0,1.-d2*invR2);
   }
   // Opposite directions use the same three rounded offsets. Retain the
   // two independent horizons and all 24 depth samples.
   float horizons(vec2 uv,vec2 dir,float size,vec3 centre,vec3 normal,float invR2){
      vec2 result=vec2(0.);
      for(int i=0;i<3;i++){
        float fraction=(float(i)+.66)/3.;
        vec2 tap=round(dir*(1.2+fraction*fraction*size))*texel;
        result=max(result,vec2(elevation(uv+tap,centre,normal,invR2),
                               elevation(uv-tap,centre,normal,invR2)));
      }
      return result.x+result.y;
   }
   void main(){
      vec2 uv=(floor(tc/texel)+.5)*texel;
      vec3 p=positionAt(uv);
      float z=-p.z;
      if(z>102.||z<.04){gl_FragColor=vec4(0.,clamp(z,.04,102.),0.,1.);return;}
      vec3 n=cross(along(uv,vec2(texel.x,0.),p),along(uv,vec2(0.,texel.y),p));
      n*=inversesqrt(max(dot(n,n),1.e-23));
      float radius=mix(.031,.072,smoothstep(.05,.94,z))+.039*min(z,37.);
      float pixels=clamp(radius/(texel.y*lensScale.y*z),4.5,60.);
      float occ=0.,invR2=1./(radius*radius);
      // An interleaved phase is constant in time. Neighbouring views of
      // the same surface supply the intervening angles during upsampling.
      vec2 v=mod(floor(gl_FragCoord.xy),2.);
      float phase=(v.x+2.*v.y)*.19634954;
      vec2 dir=vec2(cos(phase),sin(phase));
      for(int a=0;a<4;a++){
        occ+=horizons(uv,dir,pixels,p,n,invR2);
        dir=vec2(dir.x-dir.y,dir.x+dir.y)*.70710678;
      }
      occ*=.125*(1.-smoothstep(53.,102.,z));
      gl_FragColor=vec4(occ,z,0.,1.);
   }`});
 function resize(w,h,q){
   enabled.value=q===2&&hdr===T.HalfFloatType?1:0;
   const x=enabled.value?Math.ceil(w/2):2,y=enabled.value?Math.ceil(h/2):2;
   target.setSize(x,y);texel.value.set(1/x,1/y);
 }
 function draw(quad,lens,width,height){
   if(!enabled.value)return;
   // One contact estimate per 2 × 2 group of actual scene pixels. Retain
   // the complete angular sampling pattern when the viewport changes.
   const w=Math.ceil(width/2),h=Math.ceil(height/2);
   target.viewport.set(0,0,w,h);target.scissor.copy(target.viewport);
   target.scissorTest=w<target.width||h<target.height;
   texel.value.set(1/w,1/h);extent.value.set(w/target.width,h/target.height);
   renderer.setRenderTarget(target);quad.material=shader;renderer.render(quad,lens);
 }
 return {resize,draw}
}
const contactGLSL=`
  uniform sampler2D contactField;
  uniform float contactEnabled;
  uniform vec2 contactTexel,contactExtent;
  float contactShadow(float z){
    vec2 pixel=tc/contactTexel-.5;
    vec2 cell=floor(pixel),frac=fract(pixel);
    float shaded=0.,count=.081;
    for(int i=0;i<4;i++){
      vec2 index=vec2(i%2,i/2);
      vec2 sampleUV=(cell+index+.5)*contactTexel;
      vec2 tap=texture2D(contactField,min(sampleUV,1.-.5*contactTexel)*contactExtent).rg;
      float delta=(tap.g-z)/max(.00345,.026*z);
      vec2 blend=1.-abs(frac-index);
      float w=(blend.x*blend.y+.064)/(1.+delta*delta);
      shaded+=w*tap.r;count+=w;
    }
    return 1.-clamp(shaded/count*.968,.0,.503);
  }
`;
