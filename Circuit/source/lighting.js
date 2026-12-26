// Prefiltered, linear, scene-referred light from seven surveyed positions along
// the course. Only the environments straddling the current station are mixed.
function lightingRoute(){
 if(hdr===THREE.UnsignedByteType)return ()=>{};
 const T=THREE;
 const cube=new T.WebGLCubeRenderTarget(128,{type:hdr,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 const lens=new T.CubeCamera(.162,3450,cube),generator=new T.PMREMGenerator(renderer);
 const probes=[],previous=renderer.shadowMap.needsUpdate;
 car.root.visible=false;renderer.shadowMap.needsUpdate=false;
 for(let s of [-22,680,1010,1318,1407,2227,PIT.stop]){
    const p=sample(s);
    if(s===PIT.stop)lens.position.set(PIT.stall,.959,-PIT.stop);
    else lens.position.set(p.x,p.y+1.566,p.z);
    const station={position:lens.position};
    nature(0,station,1);districts.update(0,station,0);paddock(0,false,station);
    lens.update(renderer,scene);
    probes.push(generator.fromCubemap(cube.texture))
 }
 generator.dispose();cube.dispose();
 car.root.visible=true;renderer.shadowMap.needsUpdate=previous;
 districts.update(0,camera,2);nature(0,camera,2);paddock(0,false,camera);
 const buffer=probes[0].clone();buffer.texture.name='Vale Dourado / local radiance';
 scene.environment=buffer.texture;
 const screen=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const mixUniforms={fromLight:{value:null},toLight:{value:null},weight:{value:0}};
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
   depthTest:false,depthWrite:false,uniforms:mixUniforms,
   vertexShader:'varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}',
   fragmentShader:`
     varying vec2 st;
     uniform float weight;
     uniform sampler2D fromLight,toLight;
     void main(){
       gl_FragColor=vec4(mix(texture2D(fromLight,st).rgb,texture2D(toLight,st).rgb,weight),1.);
     }`
 }));
 const zones=[
   [0,0],[92,0],[236,1],[777,1],[933,2],[1127,2],[1280,3],
   [1389,3],[1402,4],[1411,4],[1423,3],[1487,3],[1573,2],
   [1712,2],[1810,1],[2010,1],[2124,5],[2327,5],[2430,3],
   [2499,3],[2630,1],[2885,1],[3071,0],[trackLength,0]
 ];
 let last=-1;
 return function illuminate(s){
    const v=wrap(s);let j=1;
    while(j<zones.length-1&&v>zones[j][0])j++;
    const [lo,a]=zones[j-1],[hi,next]=zones[j];
    const indoor=smooth(13.46,17.81,state.d)*smooth(PIT.start-2,PIT.start+6,v)*(1-smooth(PIT.end-6,PIT.end+2,v));
    const b=indoor>0?6:next,k=indoor>0?Math.round(96*indoor):a===b?0:Math.round(96*smooth(lo,hi,v));
    const key=(a*8+b)*100+k;
    if(last===key)return;
    last=key;
    mixUniforms.fromLight.value=probes[a].texture;
    mixUniforms.toLight.value=probes[b].texture;
    mixUniforms.weight.value=k/96;
    const restore=renderer.getRenderTarget();
    renderer.setRenderTarget(buffer);
    renderer.render(quad,screen);
    renderer.setRenderTarget(restore);
 };
}
