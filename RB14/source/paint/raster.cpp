/* Hidden-surface inspection helper. Perspective-correct, double-sided; smaller depth = nearer. */
#include <algorithm>
#include <cmath>
#include <cstdint>
extern "C" void raster(int w,int h,int n, const float* xyw, int32_t* out, float* bary,float* z){
 for(int t=0;t<n;++t,xyw+=9){
  const float u=xyw[0], v=xyw[1], d=xyw[2], x=xyw[3], y=xyw[4], e=xyw[5], a=xyw[6], b=xyw[7], f=xyw[8];
  if(d<=0.f || e<=0.f || f<=0.f) continue;
  const int i0=std::max(0,(int)std::floor(std::min({u,x,a}))),i1=std::min(w,(int)std::ceil(std::max({u,x,a})));
  const int j0=std::max(0,(int)std::floor(std::min({v,y,b}))),j1=std::min(h,(int)std::ceil(std::max({v,y,b})));
  const float det=(x-u)*(b-v)-(y-v)*(a-u);
  if(std::abs(det)<1e-8) continue;
  const float r=1.f/det;
  for(int j=j0;j<j1;++j){
   const float Y=j+.5f-v;
   for(int i=i0;i<i1;++i){
    const float X=i+.5f-u;
    const float B=(X*(b-v)-Y*(a-u))*r, C=((x-u)*Y-(y-v)*X)*r, A=1.f-B-C;
    if(A<-.00001f || B<-.00001f || C<-.00001f) continue;
    const int k=j*w+i;
    const float Z=1.f/(A/d+B/e+C/f);
    if(Z>z[k]) continue;
    z[k]=Z;out[k]=t;bary[3*k+0]=A/d*Z;bary[3*k+1]=B/e*Z;bary[3*k+2]=C/f*Z;
   }
  }
 }
}
