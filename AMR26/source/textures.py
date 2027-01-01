"""Codex 2026-12-26 · 按原色板区分金属底漆、丝印及荧光膜，生成切线空间织物法线。"""
from inspect_asset import *
from scipy.ndimage import gaussian_filter
j,view,_=load('work/base.glb')
def image(i):
    return Image.open(io.BytesIO(view(j['images'][i]['bufferView'])))
def write(name,data):
    Image.fromarray(np.clip(data,0,255).astype('uint8')).save('work/'+name+'.png',compress_level=4)
def normal(name,h,gain):
    y,x=np.gradient(h)
    n=np.stack((-x*gain,y*gain,np.ones_like(y)),axis=-1)
    n/=np.linalg.norm(n,axis=-1,keepdims=True)
    write(name,127.5+127.5*n)
rng=np.random.default_rng(14)
a=np.array(image(11).convert('RGB'),dtype='f')
r,g,b=a.transpose(2,0,1)
green=(g>r+25)&(b>r+20)&(g<154)
lime=(r>b+24)&(g>b+32)&(g>125)
a[green]=a[green]*[.91,1.10,1.015]+[1,0,0]
a[lime]=a[lime]*[.96,1.085,.32]
write('Silverstone',a)
orm=np.empty_like(a)
# R 为清漆权重，G 为粗糙度，B 为金属度。黑色防眩膜和黄绿色膜不继承车漆镜面。
orm[:]=[14,122,18]
orm[green]=[189,61,169]
orm[lime]=[58,84,9]
write('Lacquer',orm)
no=rng.normal(size=(512,512))
normal('Mica',gaussian_filter(no,.48,mode='wrap'),.052)
num=np.array(image(8),dtype='f')
r,g,b=num[:,:,:3].transpose(2,0,1)
sel=(g>b+12)&(r>b+12)
num[sel]*=[.96,1.085,.32,1]
write('Fernando',num)
# 后端板下缘在一练及排位均为暗色丝印。只改原图集的该字样，保留透明度及其余区域。
decal=np.array(image(14).convert('RGBA'))
ink=decal[1830:2610,3762:3921,:3]
ink[:]=np.rint(ink*[.322,.366,.368]).astype('uint8')
write('Shanghai',decal)
y,x=np.mgrid[0:512,0:512]/32
# 二上二下斜纹，模拟纤维束的横截面与树脂包覆。
over=(np.floor(x)-np.floor(y))%4<2
u=np.where(over,x,y)
v=np.where(over,y,x)
warp=np.where(over,(v-np.floor(x))%4,(v-np.floor(y)-1)%4)
h=(.6+.4*np.sin(np.pi*(u%1))**.35)*(.7+.3*np.sin(np.pi*warp/2))
h+=.035*np.cos(2*np.pi*u*7)+.018*no
h=gaussian_filter(h,.66,mode='wrap')
normal('TwillNormal',h,.76)
v=17+15*h+over*4.8+no*1.25
write('Twill',np.stack((v*.91,v*.97,v*1.04),2))
rough=105-24*h+over*10+no*2
write('Resin',np.stack((v*0+255,rough,v*0+44),2))
# 单独保留标准红色软胎字样，加周向橡胶磨痕。
tire=np.array(image(18).convert('RGB'))
h,w=tire.shape[:2]
for k in range(0,h,128):
    band=tire[k:k+128]
    sel=band.max(2)<64
    noise=rng.normal(0,2.5,sel.shape)
    wear=gaussian_filter(noise,(.5,6))*2.4+rng.normal(0,1.25,(128,1))
    band[sel]=np.clip(band[sel]*[1.03,1.10,1.15]+(noise+wear)[sel,None],9,72)
write('Soft',tire)
