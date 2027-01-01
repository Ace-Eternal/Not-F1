# 2026-12-26 Codex，五个连续运动镜头共 23 秒。局部时间以原片每秒 48 帧为准。
from blocking import *
pool=898.58
tire_x=3.80
velocity=41
def onboard(i,t):
    a,x=launch(i,23.)
    speed=(a-launch(i,22.999)[0])*1000
    s=a+speed*t+1.38*t*t-5*integral(t,3.14,4.35)
    sway=sm(t,.35,3.18)
    x+=sway*[.32,.24,.29,-.1,.88,.97,0,0,.47,0,0,0][i]
    if i==8:s+=3.92*sm(t,.8,4.35)
    if i==5:s-=1.6*sm(t,1.11,3.84)
    return s,x
def w11_readings():
    # 同一组遥测帧供方向盘液晶、换挡灯和驾驶舱近场引擎声使用。加速升挡后留出收油段。
    high=0
    for f in range(-2,195):
        t=f/fps
        vel=(onboard(8,t+.01)[0]-onboard(8,t-.01)[0])*180
        j=max(0,min(17,int((vel-202.5)/2.14+.49)))
        if t<3.33:high=max(high,j)
        ix=high if t<3.33 else j
        rpm=10342+ix*135-(1680 if ix>=11 else 0)
        yield f,ix,rpm
def film_time(t):
    # 实速驶近积水，前轴压水时每帧推进一个 960 Hz 流体步。后轴撞水前已经恢复实速。
    return (t-74/fps)*.05-.95*integral(72/fps-t,0,31/fps)+.95*integral(t-121/fps,0,3.5/fps)
# 2026-12-27 Codex。仅延长前轮掀水的过程，原有五秒轨道为物理位置基准。
extra_water=48
def splash_clock(f):
    # 两侧各 15 帧缓入缓出。中间每个画面对应 1/2880 秒，叶片状水膜和细滴共用时钟。
    if f<=82:return f
    if f>=169:return f-extra_water
    return f-(2./3.)*(integral(f,82,97)-integral(f,154,169))
def splash_frame(f):
    if f<=82:return f
    if f>=121:return f+extra_water
    lo,hi=82.,169.
    for j in range(32):
        mid=.5*(lo+hi)
        if splash_clock(mid)<f:lo=mid
        else:hi=mid
    return .5*(lo+hi)
def spray_shutter(f):
    return .468-.24*sm(f,39,74)+.097*sm(f,118,124)+.137*sm(f,131,149)
def water(i,t):
    st=pool-.493+velocity*film_time(t)-1.900
    x=tire_x-.845
    return st,x-.32*(1-sm(t,.08,1.26))+.43*sm(t,3.64,5.22)
def battle(i,t):
    # 两车并行，银色赛车从红车右后侧进入画面。三辆车制动入弯。
    y=1727+51.4*t+1.44*t*t-16.4*integral(t,2.42,4.52)-7.7*integral(t,3.51,5.91)
    a=sm(t,.48,3.68)
    x=1.31*sm(t,.11,2.12)-3.41*sm(t,2.58,5.82)
    if i==6:return y-3.69+6.24*a,x+1.02
    if i==1:return y-1.25*sm(t,3.37,5.96),x-1.87
    return y+10.91-1.67*sm(t,.46,5.56),x-.62
def mirror(i,t):
    y=2841.3+46.8*t+2.1*t*t
    if i==4:return y,.24+1.52*sm(t,.24,3.8)
    return y-10.75+2.17*t+.102*t*t,-3.32+2.38*sm(t,.81,2.79)-.45*sm(t,2.92,4.13)
def win(i,t):
    # 同一对赛车由最后一弯冲过计时线。先在车侧同速滑行，再松开跟焦。
    s,x=mirror(i,4)
    u=t-.876*integral(t,0,.392)+.916*integral(t,2.986,3.82)
    y=s+63.6*u+1.24*u*u
    if i==0:return y+3.71*u+.54*sm(t,.48,3.53),x+.61*sm(t,2.29,4.16)
    return y,x+.24*sm(t,1.22,3.92)
routes=dict(onboard=onboard,water=water,battle=battle,mirror=mirror,win=win)
cars_for=dict(onboard=[8,5,4,2,3,1,0],water=[7],battle=[6,1,2],mirror=[4,0],win=[0,4])
duration=dict(onboard=4,water=5,battle=6,mirror=4,win=4)
def waterside(t):
    # 沿赛道单向前行。机架先伴跑，贴近后停留在积水边，再顺着车尾摇向出弯方向。
    f=t*fps
    p=velocity*film_time(t)-.493
    close=sm(f,3,73)
    open_up=sm(f,112,131)
    follow=sm(f,131,161)
    release=sm(f,175,233)
    rail=p+2.43-1.63*close-.78*integral(p,-1,.6)-.22*integral(p,2,4.2)
    rail+=.973*(integral(p,6.61,14.1)-integral(p,46.71,67.34))
    dx=3.26-1.14*close-.68*sm(f,98,130)+.47*follow-2.45*sm(f,160,222)
    h=.679-.472*close+.035*open_up+.482*follow+.751*release
    eye=pool+rail,tire_x+dx,h
    # 从前胎接触线移向侧箱，不再二次对准前轮。向前的摇摄在后轮冲起的水雾中完成。
    point=p-1.41+1.365*close-.68*integral(p,-.165,.521)
    y=pool+mix(point,rail-.446*(dx-.1),sm(f,101,119))
    x=tire_x-.54+.64*close
    z=.443-.25*close+.077*open_up
    near=(y,x,z)
    # 先预瞄弯道，再接回后方跟焦，避免车尾刚刚越过机位时视线来回摆动。
    lead=pool+mix(rail+6.86,p-2.48-.21*follow,sm(f,132,142))
    far=(lead,water(7,t)[1],.429+.31*release)
    mm=26.75+21.95*close-29.65*open_up+23.27*follow+5.3*release
    return eye,near,far,mm
def trackside(t):
    st,x=battle(6,t)
    h=1.26-.76*sm(t,-.48,2.23)+.82*sm(t,3.55,6.68)
    pull=sm(t,1.22,4.42)
    y=st+4.85-17.74*pull
    profile=math.exp(-((t-2.01)/.72)**2)
    eye=(y,6.04+.232*profile-5.18*sm(t,2.78,5.79),h)
    ref=(st-.35*pull+.29*profile,x-1.76*sm(t,1.5,4.15),.495+.186*pull)
    mm=25.21-7.63*sm(t,.48,1.85)+19.77*sm(t,2.62,4.83)
    return eye,ref,mm,1.83-4.46*pull+3.07*sm(t,4.3,6.22)
def chequered(t):
    y,x=win(0,t)
    # 视角随冲刺几乎平移，在终点附近留住冲线位置。
    swing=sm(t,.08,3.08)
    lift=sm(t,1.59,3.781)
    release=integral(y,3128,3142)
    e=(y+4.36-5.16*swing-release,-6.12-.51*swing,.41+.24*swing+1.71*lift)
    r=(y-.23-.32*swing-release,-.07-.42*swing,.54+.041*swing)
    return e,r,28.2-5.12*swing-2.5*sm(t,3.1,4),1.6-1.46*swing
