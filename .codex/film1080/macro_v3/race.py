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
    # 固定机位按等效每秒 960 帧拍摄。车、水面和轮速始终共用同一时钟。
    return (t-49/fps)*.05
def water(i,t):
    st=pool-.493+velocity*film_time(t)-1.900
    x=tire_x-.845
    return st,x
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
def tripod():
    # 机位和注视点仅依赖赛道里程与积水边缘，不使用车辆的位置或朝向。
    # 低机位侧拍，将胎肩与水膜交界留在画面下方，允许轮胎上沿出画。
    return (pool+.99,tire_x+2.21,.205),(pool+.375,tire_x+.115,.193),50.6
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
