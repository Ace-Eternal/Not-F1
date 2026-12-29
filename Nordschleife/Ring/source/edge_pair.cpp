// Joint inference of the two painted edge lines in a rectified DOP20 strip.
// Each state is a pair of 10 cm offsets from the mapped reference. A coarse
// width envelope bounds only the search. Scores come from independent colour
// and reflectance observations on either side.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <limits>
#include <vector>

extern "C" int trace_both(int n,int cols,const float* lhs,const float* rhs,
                          const float* prior,int32_t* result){
  if(n<300 || cols<80)return 1;
  const int sub=23,band=2*sub+1,cells=cols*band;
  constexpr float impossible=-1.e15f;
  std::vector<float> a(cells,0),b(cells);
  std::vector<uint8_t> trace(static_cast<size_t>(cells)*(n+240));
  // +/- .2 m laterally per half-metre station. Penalise motion of the two
  // sides independently and also sudden changes in paved width. A route
  // whose centreline is off by 2 m can still follow the two parallel lines.
  constexpr float penalty[]={0,.23f,1.05f};
  float cost[5][5];
  for(int di=-2;di<=2;di++)for(int dj=-2;dj<=2;dj++)
    cost[di+2][dj+2]=penalty[std::abs(di)]+penalty[std::abs(dj)]+.26f*(di+dj)*(di+dj);
  int best=-1;
  for(int k=-200;k<n+240;k++){
    const int now=(k+n)%n,prev=(now+n-1)%n;
    const int base=int(prior[now]*10+.5f)-1-sub;
    const int delta=base-(int(prior[prev]*10+.5f)-1-sub);
    float maxscore=impossible;
    best=-1;
    const float* left=lhs+now*cols;
    const float* right=rhs+now*cols;
    float p[band];
    for(int j=0;j<band;j++){
      const float off=std::abs(.1f*(base+j+1)-prior[now]);
      // Normal changes in width are inexpensive. An additional 1.5–2 m
      // usually means the outer silver guardrail has beaten a shaded stripe.
      p[j]=.106f*off*off+.49f*std::pow(std::max(0.f,off-.79f),2.f);
    }
    for(int i=0;i<cols;i++)for(int t=0;t<band;t++){
      const int j=base+t-i,pos=i*band+t;
      if(j<0 || j>=cols || left[i]<-5 || right[j]<-5){
        b[pos]=impossible;
        continue;
      }
      float top=impossible;
      int arg=12;
      for(int u=0;u<=4;u++){
        const int prevI=i+u-2;
        if(unsigned(prevI)>=unsigned(cols))continue;
        const int prevT=t+delta+u-4;
        for(int v=0;v<=4;v++){
          if(unsigned(prevT+v)>=unsigned(band))continue;
          float val=a[prevI*band+prevT+v]-cost[u][v];
          if(val>top){arg=5*u+v;top=val;}
        }
      }
      if(k>=0)trace[static_cast<size_t>(k)*cells+pos]=arg;
      b[pos]=top+left[i]+right[j]-p[t];
      if(b[pos]>maxscore){maxscore=b[pos];best=pos;}
    }
    if(best<0)return 2;
    for(auto &v:b)v-=maxscore;
    a.swap(b);
  }
  int i=best/band,j=int(prior[239]*10+.5f)-1-sub+best%band-i;
  for(int k=n+239;k>=0;k--){
    const int base=int(prior[k%n]*10+.5f)-1-sub,slot=i+j-base;
    if(i<0 || i>=cols || j<0 || j>=cols || slot<0 || slot>=band)return 3;
    if(k<n){result[k]=i; result[n+k]=j;}
    int arg=trace[static_cast<size_t>(k)*cells+i*band+slot];
    i+=arg/5-2; j+=arg%5-2;
  }
  return 0;
}
