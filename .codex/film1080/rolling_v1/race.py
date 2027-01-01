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
def film_time(t):
    # 利用平滑阶跃积分模拟升格，曝光时长、车轮角位移、流体时钟一起变慢。
    return (t-49/fps)*.05-.95*integral(.98-t,0,.79)+.95*integral(t-3.58,0,.79)
def water(i,t):
    st=pool-.493+velocity*film_time(t)-1.900
    x=tire_x-.845
    return st,x+.36*sm(t,3.81,5.58)-.33*(1-sm(t,-.34,.76))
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
def selfie(t):
    # 尺寸为米，原点位于车轴中部。镜头贴着右翼片扫向轮胎，再沿车侧掠向后方。
    entry=sm(t,-.16,1.23)
    side=sm(t,.97,2.45)
    chase=sm(t,2.1,3.64)
    leave=sm(t,3.34,5.36)
    up=sm(t,2.92,4.6)
    x=3.88-1.27*entry+.12*side+.59*chase+1.44*leave
    y=4.08-1.81*entry-2.16*side-3.13*chase-4.96*leave
    z=.71-.388*entry-.059*side+.031*chase+.607*up
    target=(.24+.629*entry-.122*chase-.52*leave,
             1.17+.65*entry-.55*side+(-2.97)*sm(t,2.1,2.994)+.46*leave,
             .44-.179*entry-.027*side+.029*chase+.30*up)
    mm=26.6+5.65*entry-1.77*side+.87*chase+8.61*leave
    roll=-1.5+.7*entry+2.23*side-2.18*leave
    return (x,y,z),target,mm,roll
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
