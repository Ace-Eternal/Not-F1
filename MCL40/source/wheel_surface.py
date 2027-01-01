"""2026-12-26 · Codex。将本车原胎标按 UV 投到新胎侧，生成橡胶和制动盘的 PBR 贴图。"""
from pathlib import Path
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates


ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / 'textures'


def raster(values):
    return Image.fromarray(np.asarray(np.clip(np.rint(values), 0, 255), dtype='uint8'))


def relief(key, h, pitch_x, pitch_y, rough):
    # 切线空间使用 glTF 的 +V 朝上约定，h 与像素间距均以毫米计。
    x = (np.roll(h,1,1)-np.roll(h,-1,1))/(2*pitch_x)
    y = (np.roll(h,-1,0)-np.roll(h,1,0))/(2*pitch_y)
    d = 127.5 / np.sqrt(1+x*x+y*y)
    raster(np.stack((127.5+x*d,127.5+y*d,127.5+d),axis=2)).save(TEX/f'{key}_N.png')
    r = raster(rough)
    r.resize((r.width//2, r.height//2), Image.Resampling.LANCZOS).save(TEX/f'{key}_R.png')


def sidewall_ink(n):
    # 沿用 W17/source/materials.py 的重投影。这里以实测左前轴代替其他车型数值。
    wheel = json.loads((ROOT/'checks/wheels.json').read_text())['corners']['FL']
    d = np.load(ROOT/'work/05.npz')
    p = d['pos'] - wheel['source_centre']
    ax = np.array(wheel['axis'])
    up = np.cross([0,0,-1], ax)
    up /= np.linalg.norm(up)
    y = p @ up
    z = p @ np.cross(up,ax)
    rad = np.hypot(y,z)
    new = .242 + (rad-.238)*1.17
    coords = n*(.5+np.stack([z,-y],axis=1)*new[:,None]/rad[:,None]/.706)
    src = np.asarray(Image.open(TEX/'Source05.png').convert('RGB'))
    ink = np.zeros((n,n,3),'f')
    for face in d['tri'][d['index']==0]:
        pt = coords[face]
        x0,y0 = np.floor(pt.min(0)).astype(int)
        x1,y1 = np.ceil(pt.max(0)).astype(int)
        a = np.c_[pt,np.ones(3)]
        if abs(np.linalg.det(a)) < 1e-8:
            continue
        yy,xx = np.mgrid[y0:y1+1,x0:x1+1]
        bary = np.c_[xx.ravel()+.5,yy.ravel()+.5,np.ones(xx.size)] @ np.linalg.inv(a)
        good = bary.min(1)>=-1e-6
        uv = bary[good] @ d['uv'][face]
        at = np.array([1-uv[:,1],uv[:,0]])*np.array(src.shape[:2])[:,None]-.5
        ink[yy.ravel()[good],xx.ravel()[good]] = np.stack([
            map_coordinates(src[:,:,j],at,order=1,mode='grid-wrap') for j in range(3)
        ],1)
    return ink


def stamp(theta, r):
    # 模压的通用字和散气孔只影响表面起伏，不覆盖转印图，不假设出厂序列号。
    n = r.shape[0]
    height = np.zeros_like(r)
    files = ['C:/Windows/Fonts/arialbd.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
             '/System/Library/Fonts/Supplemental/Arial Bold.ttf']
    path = next((f for f in files if Path(f).exists()), None)
    font = ImageFont.truetype(path,20) if path else ImageFont.load_default(size=20)
    for text, phase in [('P ZERO    •    RADIAL   /   TUBELESS',0.),
                        ('MOTORSPORT    •    18',1.46),
                        ('P I R E L L I',3.02),
                        ('TYRE FOR   COMPETITION   USE ONLY',-1.67)]:
        w = int(font.getlength(text)) + 8
        im = Image.new('L',(w,36))
        ImageDraw.Draw(im).text((w/2,18),text,font=font,fill=255,anchor='mm')
        a = (theta - phase + np.pi)%(2*np.pi) - np.pi
        v = 267.2-r
        mask = (abs(a)<w/1530)&(abs(v)<6.)
        coord = np.array([v[mask]*n/706+18, a[mask]*768+w/2])
        height[mask] += map_coordinates(np.asarray(im),coord,order=1)/255.*.275
    hatch = (np.cos(theta*468+.7*r)>.12) & (abs(r-256.)<1.86)
    height[hatch] += .084
    nib = (np.cos(theta*72)>.967)&(abs(r-326.7)<.83)
    height[nib] += .14
    # 轮胎外肩的分模痕跨过两圈细线，长短不同的排气标记交错排列。
    distance = np.abs((theta+.0034+np.pi/22.)%(np.pi/11.)-np.pi/22.)*r
    length = np.clip((r-318.)/3.,0,1)*np.clip((338.-r)/3.,0,1)
    height += .265*np.exp(-(distance/.55)**2)*length
    dimples = (np.cos(theta*66-.13)>.978)&(np.abs(r-317.6)<.69)
    height[dimples] -= .126
    return gaussian_filter(height,.56)


def sidewall():
    n = 2048
    rng = np.random.default_rng(4001)
    ink = sidewall_ink(n)
    y,x = np.indices((n,n),dtype='f')-n/2
    r = np.hypot(x,y)*(706/n)
    theta = np.arctan2(x,-y)
    zone = np.clip((r-236.)/4.,0,1) * np.clip((343.-r)/10.,0,1)
    grain = rng.standard_normal(r.shape,dtype='f')
    field = gaussian_filter(grain,5.) * 17.
    ring = np.sin(r*4.21+.13*field) + .62*np.cos(r*5.14)
    raised = stamp(theta,r)
    alpha = np.clip((ink.max(2)-37)/66,0,1)
    # 低频轧纹、细砂、模压凸字与不完全转印在法线和粗糙度上同时响应。
    base = 31.8+1.37*grain+.96*field+.83*ring+1.05*np.sin(theta*168)+14.*raised
    base += .95*np.sin(r*.21)-3.1*np.exp(-((r-252)/3.)**2)
    # 橡胶卷屑的局部灰痕只出现在肩侧。中央转印、条码和 FSC 图保留原 UV。
    flakes = np.maximum(field-1.61,0.)*np.exp(-((r-306.)/25.)**2)
    base += (17.7+7.*grain)*flakes
    base = 31.8 + zone*(base-31.8)
    tint = base[:,:,None]*np.array([.973,.98,1.04],'f')
    binder = alpha*np.clip(.993+.013*grain+.011*field,.85,1)
    pigment = ink*.97+np.array([0.,10.,17.],'f')
    # 原件发白的标签压到略暖的灰膜亮度，避免在侧面灯下形成整块过曝白斑。
    label = (ink.min(2)>33)&(ink.max(2)-ink.min(2)<22)
    pigment[label] *= np.array([.827,.718,.562],'f')
    raster(tint+(pigment-tint)*binder[:,:,None]).save(TEX/'Sidewall.png')
    h = zone*(.0131*grain+.016*field+.009*ring+.054*alpha+raised)
    rough = 146. + zone*(-23.*alpha+4.6*grain+4.2*field+3.1*ring-36.*raised)
    relief('Sidewall',h,706/n,706/n,rough)
    assert np.count_nonzero(alpha>.7)>120000


def dish_ink(colour):
    # 近摄时原图只有约 23 像素宽的弧带，直接插值会放大边缘阶梯。
    # 对 08.004 和 08.005 外层岛分别量得圆心，以原图的多条同心采样恢复环向色序。
    scale=3
    enlarged=np.asarray(raster(colour).resize((512*scale,)*2,Image.Resampling.BICUBIC)).copy()
    assert colour.shape==(512,512,3)
    for cx,cy in [(145.681,146.055),(364.130,364.299)]:
        angles=np.arange(4096)*2*np.pi/4096.
        radius=np.linspace(80.,95.,9)[:,None]
        coords=np.array([cy+radius*np.sin(angles)-.5,cx+radius*np.cos(angles)-.5])
        sample=np.stack([map_coordinates(colour[:,:,j],coords,order=1) for j in range(3)],2)
        gradient=gaussian_filter(np.median(sample,axis=0),(3.4,0),mode='wrap')
        start_x,start_y=round(cx*scale)-318,round(cy*scale)-318
        y,x=np.indices((636,636),dtype='f')+.5
        dx=(x+start_x)/scale-cx
        dy=(y+start_y)/scale-cy
        r=np.hypot(dx,dy)
        plate=(r>=72.2)&(r<=102.7)
        angle=(np.arctan2(dy[plate],dx[plate])*4096/(2*np.pi))%4096
        paint=np.stack([map_coordinates(gradient[:,j],angle[None,:],order=1,mode='grid-wrap')
                        for j in range(3)],1)
        fade=np.clip((r[plate]-75.73)*3.2,0,1)*np.clip((99.17-r[plate])*3.2,0,1)
        base=np.array([29.,29.,31.],'f')
        livery=base+(paint-base)*fade[:,None]
        enlarged[start_y:start_y+636,start_x:start_x+636][plate]=np.clip(livery,0,255).astype('uint8')
    Image.fromarray(enlarged).save(TEX/'WheelDish.png')


def wheel_face():
    # 原外罩图中的色带在金属反射下易褪成灰蓝，按实拍提升蓝、青色区的色差。
    # 只给轮罩的 PBR 材质使用该校色版本，铸件、锁母、孔位仍取 Source08。
    c = np.asarray(Image.open(TEX/'Source08.png').convert('RGB'),dtype='f')
    mask = np.clip((c.max(2)-c.min(2)-19.)/47.,0.,1.)
    blue = np.clip((c[:,:,2]-c[:,:,0]-6.)/92.,0.,1.)
    adjusted = c*1.245-c.mean(2,keepdims=True)*.245
    adjusted += blue[:,:,None]*np.array([-36.,8.,21.],'f')
    dish_ink(np.clip(c*.72+(adjusted-c*.72)*mask[:,:,None],0.,255.))
    # 轴端的车削纹在圆周上连续，细微机加工纹理只参与反射与法线。
    w,h = 768,320
    rng = np.random.default_rng(260333)
    v,u = np.indices((h,w),dtype='f')
    turn = np.sin(v*2.09+.16*np.sin(u*2*np.pi/w))+rng.standard_normal((h,1),dtype='f')*.64
    grain = rng.standard_normal((h,w),dtype='f')
    scrub = gaussian_filter(grain,(.8,9.),mode='wrap')*9.
    relief('WheelCut',.00185*turn+.00141*grain+.00176*scrub,123./w,58./h,
           62.4+3.4*turn+4.6*scrub+2.3*grain)
    # 锁母的 UV 岛较对应轮圈圆心偏高约 15 像素。锻造处添加车削细纹，彩环保留清漆微橘皮。
    n=1536
    h=np.zeros((n,n),'f')
    rough=np.full((n,n),65.,'f')
    for u,v in ((.71167,.68188),(.28498,.25547)):
        a,b=round(u*n)-360,round(v*n)-360
        yy,xx=np.indices((720,720),dtype='f')-359.5
        r=np.hypot(xx,yy)/n
        dish_radius=np.hypot(xx,yy-.0299*n)/n
        grit=rng.standard_normal(r.shape,dtype='f')
        pits=gaussian_filter(grit,1.1)*3.98
        mottled=gaussian_filter(grit,6.6)*22.69
        tooling=np.sin(r*3144.+.77*mottled)+.65*np.sin(r*1410.)
        h0=np.where(r<.061,.0135*tooling+.0091*grit+.0042*pits,.0072*pits+.0028*grit)
        finish=np.where(r<.061,64.+4.7*tooling+5.5*pits+5.4*grit,64.+4.1*pits+3.9*mottled)
        mask=(r<.064)|((dish_radius>.133)&(dish_radius<.201))
        h[b:b+720,a:a+720][mask]=h0[mask]
        rough[b:b+720,a:a+720][mask]=finish[mask]
    relief('WheelPolish',h,.633,.633,rough)


def indicator():
    # 荧光环围绕套筒有几段擦碰弧和斜向浅划痕，左右轮相位错开。
    rng=np.random.default_rng(180401)
    w,h=1024,96
    y,x=np.indices((h,w),dtype='f')
    u,v=x/w,y/h
    grain=rng.standard_normal((h,w),dtype='f')
    wipe=gaussian_filter(grain,(.57,11.3),mode='wrap')*8.7
    marks=np.zeros_like(u)
    for q,r,l,s in [(.051,.49,.047,.17),(.247,.229,.079,.08),(.382,.38,.042,.19),
                    (.655,.33,.072,.122),(.756,.551,.043,.164),(.916,.256,.039,.14)]:
        du=(u-q+.5)%1.-.5
        groove=(v-r+du*1.3+.027*np.sin(du*70.))
        wear=np.exp(-((du/l)**2+(groove/s)**2))
        marks+=wear*np.clip(.15+.25*wipe+.3*grain,0,1.)
    for i in range(15):
        tilt=rng.uniform(-.006,.008)
        a,b=rng.uniform(.0,1.),rng.uniform(.23,.69)
        width=rng.uniform(.0005,.0016)
        hit=abs((u-a+tilt*(v-b)+.5)%1.-.5)
        marks+=.58*np.exp(-((hit/width)**2+((v-b)/.09)**2))
    marks=np.clip(gaussian_filter(marks,.42,mode='wrap'),0,1)
    pigment=np.array([192.,232.,22.],'f')
    exposed=np.array([35.,35.,39.],'f')
    raster(pigment+(exposed-pigment)*marks[:,:,None]+(grain+wipe)[:,:,None]*2.7).save(TEX/'WheelLime.png')
    relief('WheelLime',.0044*grain+.0091*wipe-.046*marks,417./w,23./h,
           82.+8.1*wipe+6.2*grain+47.*marks)


def wheel_marks():
    # 静态轮组照片中 O 字下方可见 LF、LR。按相同行车方向标出四个角位，无序号推测。
    w,h=256,192
    mask=Image.new('L',(w*2,h*2))
    draw=ImageDraw.Draw(mask)
    lines={
        'L':[[(0,0),(0,1),(.64,1)]],
        'F':[[(0,1),(0,0),(.67,0)],[(0,.457),(.53,.457)]],
        'R':[[(0,1),(0,0),(.397,0),(.536,.033),(.618,.129),(.618,.304),(.573,.389),
              (.487,.458),(.361,.48),(0,.48)],[(.324,.48),(.64,1)]]}
    for k,letters in enumerate(('LF','RF','LR','RR')):
        for index,c in enumerate(letters):
            x0=w*(k%2)+27+108*index
            y0=h*(k//2)+21
            for path in lines[c]:
                draw.line([(x0+q*135,y0+r*149) for q,r in path],fill=255,width=11,joint='curve')
    rng=np.random.default_rng(121)
    noise=rng.standard_normal((2*h,2*w),dtype='f')
    coverage=np.clip(224+18*noise+16*gaussian_filter(noise,2.)*7,65,255)
    ink=(np.asarray(mask,dtype='f')/255)*coverage
    layer=Image.new('RGBA',mask.size,(219,209,178,255))
    layer.putalpha(raster(gaussian_filter(ink,.81)))
    layer.save(TEX/'TyrePosition.png')


def rotor():
    # 实际接触带由两侧刹车片最外、最内缘决定。盘心和外缘保留粗糙的非接触区。
    w,h = 2048,512
    rng = np.random.default_rng(202640)
    y,x = np.indices((h,w),dtype='f')
    f=(y+.5)/h
    patch=np.clip((f-.061)/.013,0,1)*np.clip((.724-f)/.014,0,1)
    witness=np.exp(-((f-.084)/.012)**2)+.7*np.exp(-((f-.691)/.016)**2)
    fine = rng.standard_normal((h,w),dtype='f')
    grit=gaussian_filter(fine,(1.05,.83),mode='wrap')*3.3
    nap=gaussian_filter(fine,(.6,3.1),mode='wrap')*4.7
    pores=np.clip(np.abs(nap)-1.47,0,2)
    sweep=gaussian_filter(fine,(.62,37),mode='wrap')*16.7
    ring=rng.standard_normal((h,1),dtype='f')
    bloom=gaussian_filter(fine,(6.7,23.1),mode='wrap')*43.
    haze=np.sin(y*.046+.17*np.cos(x*4*np.pi/w))+.54*np.sin(y*.115)+.16*np.cos(y*.24)
    # 只让周向擦纹贯穿摩擦带。非接触面以短碳束、孔隙和细微烧结斑为主。
    contact=patch*(14.7+2.8*sweep+2.85*ring+2.13*haze+3.6*witness)
    fibre=(1.-.57*patch)*(4.8*grit+3.7*nap+7.2*pores)
    tone=57.3+2.6*fine+fibre+1.55*bloom+contact
    raster(tone[:,:,None]*np.array([1.,.986,.984],'f')).save(TEX/'RotorFace.png')
    depth=(.013*grit+.008*fine+.012*nap-.019*pores)*(1.-.43*patch)
    depth+=patch*(.0038*sweep+.0034*ring)
    rough=157.-45.6*patch+4.7*grit+2.9*nap+2.65*bloom+patch*(4.8*ring+3.8*sweep-4.*haze)
    relief('RotorFace',depth,2*np.pi*115/w,68/h,rough)
    # 铝坯切削刀纹和低频反射变化都烘在 PBR 贴图里，装配及 glTF 共用。
    w,h=1024,512
    v,u=np.indices((h,w),dtype='f')
    fine=rng.standard_normal((h,w),dtype='f')
    passline=gaussian_filter(fine,(.5,12.1),mode='wrap')*8.3
    oil=gaussian_filter(fine,(7.,17.),mode='wrap')*39.
    feed=np.sin((v*163/h+.29*np.sin(u*2*np.pi/w))*2*np.pi)
    relief('RotorBillet',.00174*passline+.00206*fine+.00296*feed,
           167./w,124./h,76.3+3.06*feed+3.1*passline+4.21*oil+3.5*fine)


def slick():
    # 本项目 RB22 与 W17 同源程序材质。当前包已有完整地图时也支持独立重建。
    for ending in ('.png','_R.png','_N.png'):
        filename = 'Slick'+ending
        source = ROOT.parent/'RB22/textures'/filename
        if (TEX/filename).is_file():
            continue
        if source.is_file():
            shutil.copyfile(source,TEX/filename)
        else:
            raise FileNotFoundError(filename)


if __name__=='__main__':
    slick()
    rotor()
    sidewall()
    wheel_face()
    indicator()
    wheel_marks()
    print('MCL40 / Sidewall, Slick, RotorFace, RotorBillet, WheelDish, WheelCut, WheelPolish, WheelLime, TyrePosition ready')
