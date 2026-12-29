// Orthographic, alpha-tested rasterisation of the supplied Poly Haven meshes.
// This runs only while preparing the local texture cache. Positions are Y up.
// Output colours are sRGB, normals are in the (right, up, observer) frame.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

struct Vertex {
    float x, y, z, nx, ny, nz, u, v, ao;
};

static std::uint8_t byte(float f) {
    return static_cast<std::uint8_t>(std::clamp(f + .5f, 0.f, 255.f));
}

extern "C" void raster(std::uint8_t *dst, std::uint8_t *normals, int w, int h,
                       const Vertex *src, int triangles, int wood, const std::uint8_t *tex,
                       int tw, int th, float azimuth) {
    float s=std::sin(azimuth), c=std::cos(azimuth);
    std::vector<float> depth(w*h, -100.f);
    auto screen=[=](const Vertex &p){
        Vertex v=p;
        v.x=(.5f+(p.x*c-p.z*s)/1.84f)*w-.5f;
        v.y=(.5f-(p.y-.5f)/1.16f)*h-.5f;
        v.z=p.x*s+p.z*c;
        v.nx=p.nx*c-p.nz*s;
        v.nz=p.nx*s+p.nz*c;
        return v;
    };
    for (int k=0;k<triangles;k++){
        Vertex a=screen(src[3*k]),b=screen(src[3*k+1]),d=screen(src[3*k+2]);
        float x1=b.x-a.x,y1=b.y-a.y,x2=d.x-a.x,y2=d.y-a.y;
        float det=x1*y2-x2*y1;
        if(std::abs(det)<1.e-5f)continue;
        int lx=std::max(0,(int)std::ceil(std::min({a.x,b.x,d.x})));
        int ly=std::max(0,(int)std::ceil(std::min({a.y,b.y,d.y})));
        int hx=std::min(w-1,(int)std::floor(std::max({a.x,b.x,d.x})));
        int hy=std::min(h-1,(int)std::floor(std::max({a.y,b.y,d.y})));
        for(int j=ly;j<=hy;j++)for(int i=lx;i<=hx;i++){
            float dx=i-a.x,dy=j-a.y;
            float v=(dx*y2-dy*x2)/det,r=(dy*x1-dx*y1)/det,u=1-v-r;
            if(u<-.0001f||v<-.0001f||r<-.0001f)continue;
            float z=u*a.z+v*b.z+r*d.z;
            int at=j*w+i;
            if(z<=depth[at])continue;
            float red=87.f,green=69.f,blue=53.f;
            if(k>=wood){
                int x=std::clamp((int)(tw*(u*a.u+v*b.u+r*d.u)),0,tw-1);
                int y=std::clamp((int)(th*(1-u*a.v-v*b.v-r*d.v)),0,th-1);
                auto sample=&tex[(y*tw+x)*4];
                if(sample[3]<117)continue;
                red=sample[0];green=sample[1];blue=sample[2];
            }
            depth[at]=z;
            float scale=std::sqrt(std::max(.08f,u*a.ao+v*b.ao+r*d.ao));
            dst[at*4]=byte(red*scale);dst[at*4+1]=byte(green*scale);
            dst[at*4+2]=byte(blue*scale);dst[at*4+3]=255;
            float nx=u*a.nx+v*b.nx+r*d.nx;
            float ny=u*a.ny+v*b.ny+r*d.ny;
            float nz=u*a.nz+v*b.nz+r*d.nz;
            float len=127.f/std::sqrt(nx*nx+ny*ny+nz*nz+1.e-7f);
            normals[at*3]=byte(nx*len+128);
            normals[at*3+1]=byte(ny*len+128);
            normals[at*3+2]=byte(nz*len+128);
        }
    }
}
