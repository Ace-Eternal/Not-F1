# 2026-12-26 Codex。直道向前为 +s，车手右边为 +x。摄影机与所有车共用秒表。
from data import *
ids=[0,7,6,10,11,8,4,5,3,9,2,1]
xs=[0,1.72,-1.72,3.44,0,-3.44,5.10,1.7,-1.7,-5.10,3.4,-3.4]
lag=[0,7,7,14,14,14,21,21,21,21,28,28]
rank=[0,1,2,3,5,4,9,7,6,8,11,10]
def slot(i):
    j=rank[i]
    return -16.06-4.5*j,(2.57 if j%2 else -2.57)
def integral(t,a,b):
    # 三次平滑阶跃的积分，变速交界处的位移、速度和加速度都连续。
    if t<=a:return 0
    if t>=b:return t-(a+b)*.5
    u=(t-a)/(b-a)
    return (b-a)*u**3*(1-.5*u)
def extractor(frame):
    # 原车两组各 13 片叶。32.56 秒接通电机，先低速转动，再平滑升至空载转速。
    # 满速曝光覆盖三个叶片间距，避免高速旋转的叶片看起来反向或停滞。
    t=frame/fps-32.5
    high=3*fps/(13*.55)
    turns=1.42*integral(t,.06,.88)+(high-1.42)*integral(t,1.02,2.50)
    return 2*pi*turns
def leader(t):
    return 132+53*(t-6)-26*integral(t,5.9,6.44)+29*integral(t,6.84,7.55)
def rise(i,t):
    return leader(t)-lag[i],xs[i]
def flycam(t):
    st=leader(t)
    # 起点线前约 132 米开始摇摄，越过最近的 W14 后把速度追平，走弯道线。
    chase=integral(st,151,175)
    drift=sm(t,7.41,10.65)
    wide=sm(t,7.36,10.85)
    slide=sm(t,10.15,13.75)
    near=sm(t,5.28,6.51)
    lift=sm(t,6.12,6.91)
    q=sm(t,6.76,7.85)
    kick=math.exp(-((t-6.62)/.46)**2)
    sc=132+chase-16.1*wide+3.8*slide
    x=6.29+1.12*near-1.52*q-7.49*drift-2.72*slide
    h=.142+.024*near+.27*lift+.61*q+6.8*drift+2.53*wide-3.48*slide
    a=sm(t,4.88,6.39)
    base=min(177,132-st+8)
    ref=mix(132-base,st-21,a)+.85*wide-1.62*slide
    side=2.055*sm(t,5.61,6.46)+2.91*sm(t,6.65,7.57)-4.965*drift
    height=-.28+.79*sm(t,2.75,5.86)+.024*lift-.018*wide
    # 几何变焦在广角端自然衔接，进入摇摄时保留侧面参照。
    mm=240/(1+math.exp((t-5.24)*3.14))+13.6
    mm+=9.55*sm(t,6.69,7.86)+6.25*sm(t,9.18,11.62)+.7*slide
    roll=-2.55*math.exp(-((t-6.34)/.31)**2)+3.45*math.exp(-((t-6.92)/.46)**2)+.48*q-2.3*slide
    # 轮胎近掠时气浪激起的微振，车队开远后逐渐平息。
    x+=kick*(.006*sin(86*t)+.004*sin(56*t))
    h+=kick*(.008*sin(93*t)+.004*cos(74*t))
    roll+=kick*(.22*sin(74*t)+.08*sin(25*t))
    return (sc,x,h),(ref,side,height),mm,roll
def lineup(i,t):
    j=rank[i];end,d=slot(i);begin=3.3;stop=10.35+j*.235
    start=-198-lag[i];v=24;S=start+v*begin;T=7.5-begin;u=clamp((t-begin)/T)
    left=22;arrival=stop-7.5
    if t<=begin:st=start+t*v
    elif t<7.5:st=S+(end-left-S)*sm(u)+v*T*u*(1-u)**2-10*T*u*u*(1-u)
    else:st=end-max(0,(stop-t)/arrival)**2*(left+(2*left-10*arrival)*clamp((t-7.5)/arrival))
    change=5.12+j*.095-(.58 if i==0 else 0)-(.91 if i==4 else .9 if i==8 else 0)
    q=sm(t,change,change+2.1)
    gap=(1.15 if i==3 else -.55 if i==8 else 0)*sm(t,3.5,5.45)*(1-sm(t,6,7.55))
    return st+gap,mix(xs[i],d,q)
def lineupcam(t):
    lead=lineup(0,t)[0]
    sweep=sm(t,-1,8.35);settle=sm(t,6,12.65)
    # 从斜前方跟随发车阵列；在分列过程中降到横梁下方，停在发车线前。
    sc=lead+21.75+2.6*sm(t,1.7,5.8)-10.28*sm(t,5.85,9.32)
    h=12.45+2.55*sm(t,1.2,5.62)-10.82*sm(t,5.82,10.58)+1.32*sm(t,10.58,14)
    x=5.69-10.38*sweep+5.15*settle
    ref=lead-10.45-1.1*sweep+4.48*settle
    mm=26.2-3.05*sm(t,1.6,8.24)-1.27*settle
    return (sc,x,h),(ref,0,.38+.24*settle),mm,-1.65+2.6*sweep-.95*settle

# 发车灯架的车手一侧已存在于原赛道。摄影机由桥下倒退，在背面拍摄与正面同步的五组信号。
def launch(i,t):
    if t<=18:return lineup(i,t)
    j=rank[i];s,x=slot(i)
    reaction=.086+.012*j+.016*sin(j*3.2)
    u=max(0,t-18-reaction)
    st=s+(7.55*u*u-.226*u**3)*(1+.012*sin(1.81*j)-.0016*j)
    x+=sm(u,1.27+.057*j,4.3+.028*j)*[1.75,-.64,-.89,1.33,.47,-.34,1.2,-1.25,-1.1,1.21,1.2,.05][j]
    return st,x
def tower_reading(f):
    # 沿用项目计时塔的 10 Hz 刷新。以头车轨迹为测速依据，熄灯时起表。
    stamp=math.floor(f*10/fps+1.e-7)
    t=stamp*.1
    kmh=round((launch(0,t+.002)[0]-launch(0,t-.002)[0])*900)
    tenths=max(0,stamp-180)
    return max(0,kmh),tenths
def tower_atlas():
    # 只更新计时塔的数字。原图中的标签、点阵、原点时间和熄灯前的零位留在原处。
    from PIL import Image,ImageFont,ImageDraw,ImageFilter
    import numpy as np
    p=np.load(D/'tests/tower_pixels.npy')[:,:,:3]
    base=np.rint(p*255).astype(np.uint8)
    font=ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',304)
    def digit(k,height):
        shape=Image.new('L',(250,420))
        ImageDraw.Draw(shape).text((2,0),str(k),255,font=font)
        w=round(height*(.64 if k in [1,3,5] else .71 if k==4 else .661))
        mask=shape.crop(shape.getbbox()).resize((w,height),Image.Resampling.LANCZOS)
        full=Image.new('L',(w+14,height+14));full.paste(mask,(7,7))
        return full,full.filter(ImageFilter.GaussianBlur(height*.019))
    cache={(k,h):digit(k,h) for h in (85,134) for k in range(1,10)}
    color=np.array([255,165,49])
    grid=np.array([7,9,13])
    back=np.array([18,24,27])
    def text(im,k,x,y,h):
        if k=='0':return
        alpha,sh=cache[int(k),h]
        top,left=round(y-alpha.height*.5),round(x-alpha.width*.5)
        label=back+np.asarray(sh)[:,:,None]/255.*(np.array([236,91,29])-back)
        label+=(color-label)*(np.asarray(alpha)[:,:,None]/255.)
        ys,xs=np.ogrid[top:top+alpha.height,left:left+alpha.width]
        transmission=(1.-.3843*(ys%5==0))*(1.-.3843*(xs%5==0))
        im[top:top+alpha.height,left:left+alpha.width]=np.rint(grid+transmission[:,:,None]*(label-grid))
    keys=sorted({tower_reading(f) for f in range(-2,1106)})
    assert len(keys)<=104
    out=Image.new('RGB',(520*13,840*8))
    for j,(speed,clock) in enumerate(keys):
        image=base.copy()
        for c,x in zip(f'{speed:03d}',(146,255.5,365.5)):text(image,c,x,425,134)
        for c,x in zip(f'{clock:03d}',(189.5,256,389.5)):text(image,c,x,707.5,85)
        out.paste(Image.fromarray(np.pad(image,((4,4),(4,4),(0,0)),mode='edge')),(j%13*520,j//13*840))
    out.save(D/'models/tower.png',compress_level=3)
def startcam(t):
    (sc,x,h),(ref,side,h2),mm,r=lineupcam(t)
    # 镜头先从灯架下方穿出，保留前排的参照，继而随红灯依次点亮收紧。
    v=sm(t,11.12,14.1)
    descend=sm(t,8.67,11.55)
    reveal=sm(t,11.85,14.52)
    creep=sm(t,14.18,17.9)
    sc=mix(sc,12.81,v)-.58*creep
    x=mix(x,.085,v)-.084*creep
    h=mix(h,2.037,descend)+1.33*reveal-.12*creep
    ref=mix(ref,-13,reveal)
    h2=mix(h2,.48,descend)+2.26*reveal-.019*creep
    mm=mix(mm,40.8,reveal)+2.64*creep
    r*=1-v
    if t<=18:return (sc,x,h),(ref,side,h2),mm,r
    # 熄灯后摄影车由等候到同步加速，平顺地贴近一号车侧前方。
    u=t-18;lead,lx=launch(0,t);start=sm(u,.035,1.66);pan=sm(u,2.31,5.6)
    sc=lead+28.29-19.86*sm(u,.36,3.35)-6.42*pan
    x=.001-.75*sm(u,.07,1.8)-4.57*pan
    h=3.247-2.592*sm(u,.06,1.96)+.408*pan+.004*sin(69*u)*start
    ref=lead+3.06-3.41*start+.64*pan
    side=lx*(.13*start+.87*pan)
    h2=2.721-2.248*sm(u,.015,.868)+.021*pan
    mm=43.44-14.31*sm(u,.05,2.11)-4.16*pan
    return (sc,x,h),(ref,side,h2),mm,-1.19*start+2.39*pan
