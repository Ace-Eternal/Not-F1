"""制作程序材质。原车的网格、品牌图和贴花文件只读，输出到独立的纹理名称。"""
from pathlib import Path
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT/'textures'
BLACK, DARK, CYAN, ICE, WHITE = '#101417','#1e2328','#02d5be','#89dcff','#edf3f6'


def font(size, italic=False):
    for p in ['C:/Windows/Fonts/'+('arialbi.ttf' if italic else 'arialbd.ttf'),
              '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if Path(p).is_file():return ImageFont.truetype(p,size)
    return ImageFont.load_default(size=size)


def text(draw,p,s,size,color=WHITE,italic=False):
    draw.text(p,s,font=font(size,italic),fill=color,anchor='mm')


def star(draw,x,y,r):
    draw.ellipse((x-r,y-r,x+r,y+r),outline=WHITE,width=max(1,int(.07*r)))
    for a in (0,2*np.pi/3,-2*np.pi/3):
        draw.polygon([(x+t*np.sin(a)+w*np.cos(a),y-t*np.cos(a)+w*np.sin(a))
                      for t,w in [(0,-r*.104),(r*.98,0),(0,r*.104)]],fill=WHITE)
    draw.ellipse((x-.09*r,y-.09*r,x+.09*r,y+.09*r),fill=WHITE)


def relief(key,height,rough,power):
    dy,dx=np.gradient(height.astype('f'))
    n=np.stack([-power*dx,power*dy,np.ones_like(dx)],2)
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    Image.fromarray(np.uint8(np.clip(127.5*(1+n),0,255))).save(TEX/(key+'_N.png'))
    Image.fromarray(np.uint8(np.clip(rough,0,255))).save(TEX/(key+'_R.png'))


def fabric(key):
    # 同一块裁片的左右手分别定位。指部胶条、袖口和刺绣独立于其它车型的图集。
    im=Image.new('RGB',(2048,2048),BLACK)
    d=ImageDraw.Draw(im)
    if key=='Nomex1':
        for x in (512,1536):
            for s in (-1,1):
                for dx,col,w in [(281,CYAN,13),(305,WHITE,5),(333,DARK,21)]:
                    d.line([(x+s*dx,0),(x+s*(dx-60),685),(x+s*dx,2047)],fill=col,width=w)
            for y in (395,1065):
                star(d,x,y-52,92)
                text(d,(x,y+102),'AMG',76,WHITE,True)
                text(d,(x,y+178),'PETRONAS',52,CYAN)
            for y in (670,1300):
                d.rectangle((x-512,y,x+511,y+49),fill=DARK)
                d.line((x-512,y+10,x+511,y+10),fill=CYAN,width=11)
                d.line((x-512,y+39,x+511,y+39),fill=WHITE,width=4)
            text(d,(x,1530),'63',91,WHITE,True)
    else:
        for x in (512,1536):
            for s in (-1,1):
                for off,color in [(0,CYAN),(18,WHITE),(31,DARK)]:
                    d.line([(x+s*(226+off),859),(x+s*(169+off),544),
                            (x+s*(199+off),323),(x+s*(307+off),179)],fill=color,width=10 if not off else 5,joint='curve')
            star(d,x,478,111)
            text(d,(x,651),'63',115,ICE,True)
            for j in range(4):
                y=225+j*19
                d.line((x-123,y,x+124,y),fill=CYAN if j==3 else DARK,width=10)
        for x in range(20,2038,36):
            d.line((x,1154,x+9,1271),fill=DARK,width=8)
        for x in range(14,2038,22):
            for y in range(1820,2040,23):d.ellipse((x,y,x+8,y+10),fill='#3e4145')
    im.save(TEX/(key+'.png'))
    y,x=np.indices((2048,2048),dtype='f')
    weave=np.sin(x*1.47+y*.33)*np.sin(y*1.5-x*.28)
    bright=np.asarray(im)[:,:,1].astype('f')/255
    relief(key, .12*weave+.82*bright, 185-37*bright+8*weave,.74)


def instrument():
    im=Image.new('RGB',(1024,600),'#070e12')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,1024,69),fill='#10282c')
    for x,t in ((154,'W17   /   63'),(508,'BOX'),(831,'0:00.000')):text(d,(x,36),t,41,CYAN)
    for x in (360,664):d.line((x,91,x,460),fill='#446466',width=4)
    for y,l,r in [(144,'BBAL   55.8','SOC   100%'),(267,'STRAT   4','OIL   102'),(390,'MODE   RACE','HPP   8')]:
        for x,t in ((181,l),(839,r)):text(d,(x,y),t,43,WHITE if y==144 else '#ffce65')
    text(d,(512,236),'1',262)
    text(d,(512,409),'0  KM/H',45,CYAN)
    d.rounded_rectangle((42,490,982,519),8,fill=CYAN)
    text(d,(512,562),'ENERGY   /   100%             AMG              4 000  RPM',33)
    im.save(TEX/'Telemetry.png')
    im=Image.new('RGB',(1024,1024),'#0c1d28')
    d=ImageDraw.Draw(im)
    for r,w,c in [(498,20,ICE),(461,6,WHITE),(443,5,CYAN)]:d.ellipse((512-r,512-r,512+r,512+r),outline=c,width=w)
    text(d,(486,536),'63',510,ICE,True)
    im.save(TEX/'Roundel.png')
    im=Image.new('RGB',(2048,168),ICE)
    d=ImageDraw.Draw(im)
    text(d,(1024,85),'PETRONAS',152,BLACK)
    for x in (231,1817):text(d,(x,86),'AMG',90,BLACK,True)
    im.save(TEX/'VisorBand.png')


def rubber():
    # 将左前胎壁三角形的原始 UV 烘焙至新胎壁的极坐标域，保持条码和红色转印方向。
    d=np.load(ROOT/'work/13.npz')
    p=d['pos']-[-.77888018,.31964815,-1.6153157]
    y=.99872*p[:,1]+.050588*p[:,0]
    rad=np.hypot(y,p[:,2])
    new=.246+(rad-.238)*1.30
    size=2048
    coords=size*(.5+np.stack([p[:,2],-y],axis=1)*new[:,None]/rad[:,None]/.706)
    src=np.asarray(Image.open(TEX/'sidewall_13.png').convert('RGB'))
    im=np.zeros((size,size,3),'f')
    for face in d['tri'][d['index']==0]:
        pt=coords[face]
        (x0,y0),(x1,y1)=np.floor(pt.min(0)).astype(int),np.ceil(pt.max(0)).astype(int)
        A=np.c_[pt,np.ones(3)]
        if abs(np.linalg.det(A))<1e-8:continue
        y,x=np.mgrid[y0:y1+1,x0:x1+1]
        bary=np.c_[x.ravel()+.5,y.ravel()+.5,np.ones(x.size)]@np.linalg.inv(A)
        good=bary.min(1)>=-1e-6
        uv=bary[good]@d['uv'][face]
        ix=np.array([1-uv[:,1],uv[:,0]])*src.shape[0]-.5
        im[y.ravel()[good],x.ravel()[good]]=np.stack([map_coordinates(src[:,:,j],ix,order=1,mode='grid-wrap') for j in range(3)],1)
    y,x=np.indices((size,size),dtype='f')-size/2
    r=np.hypot(x,y)
    grain=np.random.default_rng(63).normal(0,1.8,r.shape).astype('f')
    ink=np.clip((im.max(2)-37)/47,0,1)
    base=34+grain+1.4*np.sin(r*.79)+.8*np.sin(158*np.arctan2(x,y))
    color=base[:,:,None]*[.97,.985,1.02]*(1-ink[:,:,None])+ink[:,:,None]*im
    Image.fromarray(np.uint8(color.clip(0,255))).save(TEX/'Sidewall.png')
    relief('Sidewall',.62*ink+.038*grain+.064*np.sin(r*1.22),148-32*ink+2*grain,.69)


def paint(key):
    # 银灰区域提高金属度，黑漆和青绿色使用独立清漆响应；底色不写入任何高光。
    im=np.asarray(Image.open(TEX/(key+'.png')).convert('RGB'))
    mr=np.empty_like(im)
    for row in range(0,len(im),128):
        part=im[row:row+128].astype('f')/255
        silver=np.clip((part.min(2)-.11)*2.55,0,1)*np.clip(1.4-5*np.ptp(part,axis=2),0,1)
        block=mr[row:row+128]
        block[:,:,0]=255
        block[:,:,1]=65+21*silver
        block[:,:,2]=39+137*silver
    Image.fromarray(mr).save(TEX/(key+'_MR.png'))


if __name__=='__main__':
    for key in ('Carbon','Microfibre','Slick'):
        for suffix in ('','_N','_R'):
            name=key+suffix+'.png'
            shared=ROOT.parent/'RB22/textures'/name
            if shared.is_file():shutil.copyfile(shared,TEX/name)
            elif not (TEX/name).is_file():raise FileNotFoundError(name)
    for key in ('Nomex1','Glove1'):fabric(key)
    instrument()
    rubber()
    for key in ('mercedes_paint_08','mercedes_paint2_09'):paint(key)
    print('W17 / 63   textile, rubber, controls and metallic masks ready')
