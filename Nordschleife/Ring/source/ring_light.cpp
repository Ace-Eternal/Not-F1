// Horizon and direct optical depth on 1 m GeoBasis terrain / object samples.
// Positive Y is north. This is an offline CPU kernel, never loaded by WebGL.
#include <algorithm>
#include <cmath>
#include <cstdint>

using byte=std::uint8_t;
using altitude=std::int16_t;

static inline float saturate(float x){return std::clamp(x,0.f,1.f);}
static inline int tone(float x){return int(saturate(x)*255.f+.5f);}

extern "C" void illuminate(
    const altitude *ground,const byte *cover,const byte *built,const float *range,
    int stride,int x0,int y0,int width,int step,int rowBegin,int rowEnd,byte *pixels){
    constexpr float east=-.265f,north=-.963f,up=.642f;
    constexpr int depth=85;
    float dx[depth],dz[depth];
    int offset[depth];
    for(int i=1;i<depth;i++){
        float ray=-i*east/north;
        offset[i]=-i*stride+int(std::floor(ray));
        dx[i]=ray-std::floor(ray);
        dz[i]=-i*up/north;
    }
    constexpr int rays=12;
    constexpr int levels=9;
    const float radii[levels]={1,2,3.7,6.4,10.1,15.7,24,36,55};
    int side[rays][levels];
    float radius[rays][levels];
    for(int j=0;j<rays;j++)for(int k=0;k<levels;k++){
        float angle=j*6.283185307f/rays;
        int x=int(std::round(std::cos(angle)*radii[k]));
        int y=int(std::round(std::sin(angle)*radii[k]));
        side[j][k]=x+stride*y;
        radius[j][k]=std::sqrt(float(x*x+y*y));
    }
    for(int row=rowBegin;row<rowEnd;row++)for(int col=0;col<width;col++){
        int x=x0+step*col,y=y0+step*row,i=y*stride+x;
        int dst=(row*width+col)*3;
        float road=range[(y/2)*(stride/2)+x/2];
        if(step==1 && road>94)continue;
        // Below 3 m at a road edge, returns commonly come from railing,
        // parked cars or service equipment. The rails cast real-time shadows.
        auto object=[&](int q){
            float c=cover[q]*.2f;
            if(c<.6f)return 0.f;
            if((road<15 || c<3.7f)&&c<4.f){
                int py=q/stride;
                int px=q-py*stride;
                if(range[(py/2)*(stride/2)+px/2]<11 && !built[q])return 0.f;
            }
            return c;
        };
        float beam=1.f;
        auto opacity=[&](int k,float line,float soft){
            float h=(ground[k]-ground[i])*.01f;
            float base=h-line;
            if(base>.1f)return 1.f;
            float foliage=object(k);
            if(foliage<.5f)return 0.f;
            float top=base+foliage;
            float gate=saturate(.55f+top*soft);
            if(built[k])return gate;
            float crown=saturate((-base-.12f*foliage)*.28f);
            return gate*(.115f+.36f*crown);
        };
        for(int j=1;j<depth && beam>.009f;j++){
            int k=i+offset[j];
            float soft=1.f/(.5f+.018f*j);
            float absorb=opacity(k,dz[j]+.045f,soft)*(1-dx[j])+opacity(k+1,dz[j]+.045f,soft)*dx[j];
            beam*=1.f-absorb;
        }
        float sky=0.f,contact=0.f;
        for(int j=0;j<rays;j++){
            float horizon=0.f,nearH=0.f;
            for(int k=0;k<levels;k++){
                int index=i+side[j][k];
                float h=(ground[index]-ground[i])*.01f;
                float c=object(index);
                float r=radius[j][k];
                float solid=std::max(0.f,(h-.055f)/r);
                float trees=(h+c-.17f)/r;
                float atten=built[index]?1.f:.79f;
                horizon=std::max({horizon,solid,trees*atten});
                if(k<3){
                    float shortObject=(c<2.4f||built[index])?c:std::min(.42f,c*.11f);
                    nearH=std::max({nearH,solid,(h+shortObject-.07f)/r});
                }
            }
            sky+=1.f/(1.f+.81f*horizon*horizon);
            contact+=1.f/(1.f+2.2f*nearH*nearH);
        }
        float skyLight=sky/rays;
        if(cover[i]>=13 && road>12)skyLight*=.72f;
        pixels[dst]=byte(tone(.017f+.983f*beam));
        pixels[dst+1]=byte(tone(.13f+.87f*skyLight));
        pixels[dst+2]=byte(tone(.31f+.69f*contact/rays));
    }
}
