# 2026-12-26 Codex。以 Blender 的原生 AgX 解释 EXR，将炫光和尾流等叠加在线性光域。
import os,sys,cv2,numpy as np,OpenEXR,PyOpenColorIO as ocio
from data import *
from functools import lru_cache
cv2.setNumThreads(3)
ocio_path='D:/professional_software/blender/5.3/datafiles/colormanagement/config.ocio'
cfg=ocio.Config.CreateFromFile(ocio_path)
space=cfg.getColorSpace('scene_linear').getName()
def look(name='AgX - Medium High Contrast'):
    lt=ocio.LookTransform(src=space,dst=space,looks=name)
    dv=ocio.DisplayViewTransform(src=space,display='sRGB',view='AgX')
    gp=ocio.GroupTransform();gp.appendTransform(lt);gp.appendTransform(dv)
    return cfg.getProcessor(gp).getDefaultCPUProcessor()
agx=look()
def read(src):
    source=OpenEXR.File(str(src))
    ch={key:item for j in range(len(source.parts)) for key,item in source.channels(j).items()}
    key=next(k for k in ch if k in ('RGB','RGBA') or 'Combined' in k)
    zkey=next((k for k in ch if 'Depth' in k),None)
    a=ch[key].pixels
    z=ch[zkey].pixels.astype('float32') if zkey else None
    return np.ascontiguousarray(a[:,:,:3],dtype=np.float32),z
H,W=804,1920
yy,xx=np.ogrid[-1:1:complex(0,H),-1:1:complex(0,W)]
radius=(.71*xx**2+.49*yy**2).astype('float32')[:,:,None]
falloff=1-.155*radius**1.56
lens_edge=.101*radius**1.52
def glow(a,strength):
    # 高亮溢光以真实发光区域为源，保留漆面暗部和细小的纹理。
    small=cv2.resize(a,(480,201),interpolation=cv2.INTER_AREA)
    bright=np.maximum(small-.77,0)
    np.minimum(bright,14,out=bright)
    tight=cv2.GaussianBlur(bright,(0,0),1.95)
    broad=cv2.GaussianBlur(bright,(0,0),11.5)
    smear=cv2.GaussianBlur(bright,(0,0),36,sigmaY=.93)
    out=(tight*.035+broad*.059+smear*.027)*np.array([1.08,1.0,.972],np.float32)
    a+=cv2.resize(out*strength,(W,H),interpolation=cv2.INTER_LINEAR)
@lru_cache(maxsize=4)
def outlines(tag):
    return json.loads((D/('canopy-'+tag+'.json')).read_text(encoding='utf8'))
def canopy(a,tag,n):
    # 透明层与折射层混合处有少量蒙特卡洛噪点。在三维舱罩投影内部按局部噪声量做保边过滤。
    corners=outlines(tag).get(str(n))
    if not corners:return
    pts=np.rint(corners).astype(np.int32)
    x,y,w,h=cv2.boundingRect(pts)
    left,top=max(0,x-10),max(0,y-10)
    crop=a[top:min(H,y+h+10),left:min(W,x+w+10)]
    if not crop.size:return
    mask=np.zeros(crop.shape[:2],np.float32)
    cv2.fillConvexPoly(mask,pts-np.array([left,top],np.int32),1.)
    mask=cv2.GaussianBlur(mask,(0,0),2.26)
    gray=cv2.cvtColor(crop,cv2.COLOR_RGB2GRAY)
    residual=np.minimum(np.abs(gray-cv2.medianBlur(gray,3)),.062)
    strength=np.clip((cv2.GaussianBlur(residual,(0,0),4.3)-.0034)/.016,0.,1.)
    blend=mask*strength*(2.-strength)*.938
    median=cv2.medianBlur(crop,3)
    clipped=median+np.clip(crop-median,-.059,.099)
    filtered=cv2.bilateralFilter(clipped,7,.195,1.77)
    crop+=(filtered-crop)*blend[:,:,None]
# 2026-12-27 Codex。新版本保留原来的 AgX 色彩管理，在线性光下加镜头扩散，再做分场景印片。
def film_exposure(tag,n):
    # 变曝光取自摄影机的时轴，避免车身反光或轮胎经过时自动测光抽动。
    if tag=='studio':return .075 if n<2016 else -.015
    if tag=='fly':return -.118+.28*sm(n,352,475)
    if tag=='start':return .113-.177*sm(n,50,350)
    if tag=='water':return .074+.25*sm(n,32,78)-.433*sm(n,151,190)
    if tag=='battle':return .08+.182*sm(n,66,134)-.186*sm(n,203,274)
    if tag=='win':return .134
    if tag=='onboard':return .033
    if tag=='mirror':return .061
    return .01

def film_light(a,amount):
    # 由真实高光激发窄幅暖色光晕，限制最亮的灯和极少量异常采样，暗部不加泛白的底雾。
    half=cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA)
    src=cv2.transform(half,np.array([[.26,.66,.08]],np.float32))
    hot=np.maximum(src-.89,0.)
    hot=hot/(1.+hot*.112)
    red=np.clip(half[:,:,0]-np.maximum(half[:,:,1],half[:,:,2])*1.36-.63,0,3.2)
    inner=cv2.GaussianBlur(hot+red*.75,(0,0),1.83)
    outer=cv2.GaussianBlur(hot+red*.32,(0,0),6.65)
    spill=inner[:,:,None]*np.array([.029,.0072,.0038],'f4')
    spill+=outer[:,:,None]*np.array([.012,.0045,.0026],'f4')
    a+=cv2.resize(spill,(W,H),interpolation=cv2.INTER_LINEAR)*amount

@lru_cache(maxsize=12)
def film_print(scene,amount):
    # 四面体插值的 65 级三维表。色彩浓度与亮度分开控制，柔化明暗极限并保留车队识别色。
    from scipy.interpolate import PchipInterpolator
    table=ocio.Lut3DTransform(gridSize=65,interpolation=ocio.INTERP_TETRAHEDRAL)
    rgb=table.getData().reshape(-1,3).astype('f8')
    r,g,b=rgb.T
    l=rgb@np.array([.2126,.7152,.0722])
    chroma=rgb-l[:,None]
    def ease(x,a,b):
        t=np.clip((x-a)/(b-a),0,1)
        return t*t*(3-2*t)
    track=scene=='road'
    studio=scene=='studio'
    xs=[0,.040,.095,.185,.33,.47,.62,.77,.89,.96,1.]
    if studio:ys=[.012,.043,.094,.172,.320,.483,.656,.806,.904,.952,.972]
    elif track:ys=[.018,.047,.092,.162,.309,.469,.648,.804,.902,.949,.968]
    else:ys=[.010,.043,.094,.171,.316,.475,.651,.803,.903,.955,.976]
    density=PchipInterpolator(xs,ys)(l)
    green=ease(g-np.maximum(.89*r,b),.008,.15)*ease(g-r,-.043,.06)
    blue=ease(b-r,.015,.18)*ease(b-g,.0,.081)
    red=ease(r-np.maximum(g,b),.065,.38)
    sat=np.ptp(rgb,axis=1)
    # 日光下让路面回到冷灰，收敛荧绿色。车漆红和轮胎标识的明度单独保留。
    saturation=1.092+.042*ease(sat,.5,.12)-.12*ease(l,.76,.98)
    saturation-=green*(.39 if track else .11)+blue*(.236 if track else .067)
    saturation+=red*.049
    density-=green*(.026 if track else .005)*ease(l,.045,.30)
    density-=red*.009
    if studio:
        cold=(-.023,.008,.023);warm=(.024,.009,-.021)
    elif track:
        cold=(-.029,.013,.022);warm=(.048,.014,-.043)
    else:
        cold=(-.018,.006,.017);warm=(.022,.006,-.017)
    shade=ease(l,0,.134)*ease(l,.62,.166)
    # 中高光留下太阳或暖灯的色温，最亮的中性标识与银漆逐步回到白点。
    white=ease(l,.58,.94)*ease(sat,.22,.028)
    lights=ease(l,.31,.76)*(1.-.89*ease(l,.78,1.))*(1.-.68*white)
    tone=shade[:,None]*cold+lights[:,None]*warm
    tone*=1.-.66*ease(sat,.085,.44)[:,None]
    if track:
        tone+=green[:,None]*np.array([.002,.001,.006])
        tone+=blue[:,None]*np.array([.001,.008,-.002])
    result=density[:,None]+chroma*saturation[:,None]+tone
    base=l[:,None]+chroma*(1.087 if track else 1.064)
    result=base+(result-base)*amount
    # 极饱和色按通道缓慢收肩，避免红灯或前翼高光硬切成一块纯色。
    bottom=.046;top=.937
    low=np.minimum(result-bottom,0)
    high=np.maximum(result-top,0)
    result=np.where(low<0,bottom+.043*np.expm1(low/.043),result)
    result=np.where(high>0,top-.055*np.expm1(-high/.055),result)
    table.setData(np.ascontiguousarray(result,dtype='f4').ravel())
    return cfg.getProcessor(table).getDefaultCPUProcessor()

def film_texture(a,tag,n,amount,grain,seed):
    # 控制单像素硬边，突出碳纤维、电镀边与水面等中等尺度的明暗。细颗粒随曝光衰减。
    light=cv2.transform(a,np.array([[.2126,.7152,.0722]],np.float32))
    edge=light-cv2.GaussianBlur(light,(5,5),.76)
    coarse=cv2.resize(light,(W//3,H//3),interpolation=cv2.INTER_AREA)
    broad=cv2.resize(cv2.GaussianBlur(coarse,(0,0),3.2),(W,H))
    mids=np.clip(4*light*(1.-light),0.,1.)
    detail=(.117*amount)*np.clip(light-broad,-.128,.128)*mids
    detail+=np.clip(edge,-.14,.14)*(.09-.116*amount)
    if grain:
        rng=np.random.default_rng(913176+seed)
        noise=rng.standard_normal((H,W),dtype=np.float32)
        noise=cv2.GaussianBlur(noise,(5,5),.62)
        noise-=cv2.GaussianBlur(noise,(7,7),1.64)*.29
        detail+=noise*(.005+.0127*mids)*(.77+.23*amount)
    a+=detail[:,:,None]
    if tag=='studio' and n<52:a*=sm(n,0,50)
    return np.clip(a,0,1)

def grade(a,tag,n,exp=0,grain=True,film=0.,serial=None):
    road=tag not in ['studio','hall']
    bloom=1.
    if tag=='studio':
        ev=-.045
        if n<156:ev=.05
        # 亮漆与镀铬表面收窄高光扩散，保留扫光边缘、前翼刻线和头盔字样。
        if 576<=n<720 or 840<=n<912 or 1440<=n<2016:
            ev=-.137;bloom=.64
        if 2016<=n<2136:ev=-.40;bloom=.72
        if 2136<=n<2256:ev=-.39;bloom=.64
        wb=(1.009,1.0,.984)
    elif tag=='hall':
        ev=.0;wb=(1.005,1,.98)
    else:
        ev=.27;wb=(1.035,1.005,.957)
        if tag=='battle':
            # 从阳光照亮的水面切进树荫，保留深色车身轮廓。出弯重见天空时逐步收光。
            ev+=.54-.17*sm(n,65,151)-.14*sm(n,218,283)
    if film:
        ev+=film*film_exposure(tag,n)
    a*=np.array(wb,dtype='float32')*2**(exp+ev)
    a*=falloff
    if film:
        a*=1.-film*lens_edge
        film_light(a,film*bloom)
    glow(a,bloom*(1.+film*.148))
    # 单色发车灯在 AgX 高亮压缩后容易褪成粉红，只处理出光面及其邻近的一圈红色散射。
    lamps=None
    if tag=='start' and 672<=n<864:
        row=a[56:271,630:1282]
        red=row[:,:,0]-2.56*np.maximum(row[:,:,1],row[:,:,2])
        lamps=np.clip((red-.68)/1.31,0,1)
    agx.applyRGB(a)
    if lamps is not None:
        row=a[56:271,630:1282]
        spill=cv2.GaussianBlur(lamps,(0,0),9.7)
        row[:,:,1]*=1.-.68*lamps
        row[:,:,2]*=1.-.69*lamps
        row[:,:,0]+=spill*.153
    if film:
        film_print('road' if road else tag,film).applyRGB(a)
        if tag in ('studio','win','start','mirror','hall'):canopy(a,tag,n)
        return film_texture(a,tag,n,film,grain,n if serial is None else serial)
    light=cv2.transform(a,np.array([[.2126,.7152,.0722]],np.float32))
    dark=np.maximum(.0,.45-light)
    # 适量冷影暖光分离，保持红、银和碳纤维本色。
    a+=(a-light[:,:,None])*(.087 if road else .064)
    a[:,:,0]-=dark*.008
    a[:,:,2]+=dark*.012
    if tag in ('studio','win','start','mirror','hall'):canopy(a,tag,n)
    a+=(a-cv2.GaussianBlur(a,(5,5),.91))*.22
    if tag=='studio' and n<52:a*=sm(n,0,50)
    if grain:
        rng=np.random.default_rng(48000+n)
        noise=rng.standard_normal((H,W),dtype=np.float32)
        a+=((.0011+.0031*np.minimum(1,light*2.4))*noise)[:,:,None]
    return np.clip(a,0,1)
def save(path,a):
    cv2.imwrite(str(path),np.ascontiguousarray((np.clip(a,0,1)[:,:,::-1]*255+.5).astype(np.uint8)))
if __name__=='__main__':
    tag=sys.argv[1]
    for f in map(int,sys.argv[2:]):
        src=D/'render'/tag/f'{f:05d}.exr'
        a,z=read(src)
        print(src.name,'Z',None if z is None else (z.shape,z.min(),z.max()),flush=True)
        save(D/'tests'/f'look-{tag}-{f}.png',grade(a,tag,f))

