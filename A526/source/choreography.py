"""2026-12-27 · Codex。A526 补充摄影；沿用工作室的车手坐标，单位米、角度、帧。"""
from math import sin, cos, pi, radians, dist
from dataclasses import dataclass

FPS = 24

@dataclass(frozen=True)
class Cut:
    name: str
    seconds: float
    rig: str
    setup: str = 'Hero'
    fps: int = FPS
    @property
    def count(self):
        return round(self.fps*self.seconds)

# 以 120 BPM 的乐段为节拍。车手视角和方向盘近景连续读数。
FILM = [
    Cut('Spark',4,'eclipse'),
    Cut('Monogram',1.5,'indigo'),
    Cut('Numeral',2.5,'indigo'),
    Cut('Reveal',4.5,'aurora'),
    Cut('Inlet',3,'ink'),
    Cut('Hoop',2.5,'indigo'),
    Cut('Lock',2,'ink'),
    Cut('Pit',2.5,'ice','Section'),
    Cut('Rotor',1.5,'ink','Service'),
    Cut('Cell',1.5,'ink','Cockpit'),
    Cut('Paddles',2.5,'ink','Paddles'),
    Cut('Panel',4,'ink','Panel'),
    Cut('Pilot',4,'indigo','Pilot'),
    Cut('Front',2.5,'ink'),
    Cut('Flap',3,'indigo'),
    Cut('Cylinder',2,'ink'),
    Cut('Pulse',2.5,'eclipse'),
    Cut('Tail',2,'ink'),
    Cut('Revolve',4,'aurora'),
    Cut('Spine',3,'ice'),
    Cut('Finale',5,'indigo'),
    Cut('Profile',4,'eclipse')
]
# 独立竖画幅，限制横向运动，避免裁切横屏资料。
VERTICAL = [
    Cut('VFace',3,'aurora'),
    Cut('VBlade',2,'indigo'),
    Cut('VPod',2.5,'ink'),
    Cut('VTen',2.5,'indigo'),
    Cut('VTop',3,'ice'),
    Cut('VCap',2,'ink','Cockpit'),
    Cut('VWheel',2,'ink','Panel'),
    Cut('VBack',2,'aurora'),
    Cut('VSignature',3,'indigo')
]
SPIN = Cut('Orbit',24,'silk')
# 高帧率版本在同一圆轨道上逐帧采样，项目帧率独立于 24 fps 的主片。
SPIN4K = Cut('Orbit4K',24,'silk',fps=48)
ORBITS = (SPIN.name,SPIN4K.name)
UNDERBODY = [Cut('FloorAngle',1,'silk','Tray'),Cut('FloorPlan',1,'silk','Tray')]
ALL = {c.name:c for c in FILM+VERTICAL+[SPIN,SPIN4K]+UNDERBODY}

def mix(a,b,t):
    if isinstance(a,(list,tuple)):
        return tuple(mix(x,y,t) for x,y in zip(a,b))
    return a+(b-a)*t

def smooth(t,a=0.,b=1.):
    t=max(0.,min(1.,(t-a)/(b-a)))
    return t*t*(3.-2.*t)

def ease(t,amount=.47):
    return mix(t,smooth(t),amount)

def pulse(t,a,b,c,d):
    return smooth(t,a,b)*(1.-smooth(t,c,d))

@dataclass
class Lens:
    eye: tuple
    target: tuple
    mm: float
    stop: float=5.6
    focus: tuple=None
    roll: float=0.
    up: tuple=None
    defocus: float=0.
    shift: float=0.
    ortho: float=0.

def arc(deg,r,h,aim=(0,.51,-.24),mm=52,stop=8.,focus=None,z=-.24,**kwargs):
    a=radians(deg)
    return Lens((r*sin(a),h,z-r*cos(a)),aim,mm,stop,focus,**kwargs)

def camera(name,t):
    u=ease(t)
    def ab(x,y):
        return mix(x,y,u)
    def dolly(p,q,a,b,f,ap=5.6,focus=None,roll=0.,up=None,shift=0.):
        return Lens(ab(p,q),ab(a,b),f,ap,focus,roll,up,0,shift)
    if name=='Spark':
        return dolly((.003,.373,-6.06),(.001,.84,-7.68),(0,.458,-1.43),(0,.456,-.73),
                     ab(58.8,72.),7.1,(0,.393,-2.19))
    if name=='Monogram':
        return dolly((-.735,.754,-3.347),(-.349,.932,-3.199),(-.041,.358,-2.705),(.031,.353,-2.664),
                     74,4.1,(0,.372,-2.681),ab(-3,-.8))
    if name=='Numeral':
        return dolly((-1.045,1.51,1.913),(-.742,1.226,2.019),(-.164,.567,1.526),(-.154,.568,1.662),
                     ab(58,61.7),5.6,(-.156,.592,1.681),ab(2,0))
    if name=='Reveal':
        return arc(ab(-23,-55.8),ab(9.21,9.79),ab(1.34,2.38),ab((.201,.422,-.641),(.013,.397,-.395)),
                   ab(66.7,58.2),9.5,(0,.486,-.94))
    if name=='Inlet':
        # 从进气唇前方横移，依次经过 MSC 标、侧箱转角和 BWT 字标。
        return dolly((-1.45,.768,-1.655),(-2.194,.619,-.386),(-.494,.527,-.554),(-.581,.432,.324),
                     ab(51.2,54.5),4.8,ab((-.586,.532,-.662),(-.667,.437,.319)),ab(-1.46,.13))
    if name=='Hoop':
        return dolly((.875,.838,-.925),(1.187,.751,-.429),(.226,.845,-.328),(.194,.758,.149),
                     ab(49.5,57),2.71,ab((.289,.836,-.436),(.204,.733,.148)),ab(-2,1))
    if name=='Lock':
        return dolly((-1.646,.58,-2.109),(-1.685,.376,-1.507),(-.921,.407,-1.756),(-.921,.354,-1.701),
                     ab(52,58),6.4,(-.934,.357,-1.7))
    if name=='Pit':
        return arc(ab(-43,-55.5),9.77,ab(4.14,4.88),ab((.045,.341,-.508),(-.14,.326,-.273)),ab(58.,54.),11.)
    if name=='Rotor':
        return dolly((-1.366,.562,-1.998),(-1.485,.371,-1.674),(-.805,.383,-1.739),(-.813,.362,-1.692),
                     ab(51.7,56.2),6.7,(-.833,.376,-1.702))
    if name=='Cell':
        # 推近时同时保留方向盘上沿和六点式安全带的旋转锁扣。
        return dolly((-.436,1.425,.121),(-.291,1.266,.108),(-.042,.50,-.432),(0,.546,-.511),
                     ab(38.6,34.6),6.3,(0,.61,-.643),shift=ab(.074,-.018))
    if name=='Paddles':
        return dolly((.268,.517,-1.094),(.061,.594,-1.104),(.031,.594,-.696),(.011,.60,-.702),
                     ab(45.,41.),9.,(.066,.579,-.700))
    if name=='Panel':
        return dolly((-.031,.742,-.182),(.005,.713,-.24),(-.002,.597,-.663),(.001,.598,-.663),
                     ab(44.,39.5),10,(0,.613,-.639))
    if name=='Pilot':
        return dolly((-.012,.768,-.164),(.006,.808,-.139),(-.008,.611,-1.168),(.012,.657,-1.225),
                     ab(17.4,16.64),12,(0,.61,-.683),.65*sin(t*2*pi))
    if name=='Front':
        return dolly((-1.298,.449,-3.041),(-.954,.587,-3.365),(-.484,.193,-2.48),(-.372,.177,-2.542),
                     ab(49.,55),6.7,(-.479,.209,-2.481),ab(1.4,-.5))
    if name=='Flap':
        # 升高时收短焦距，给两端板和后罩的完整车号留出画面余量。
        return dolly((1.776,1.569,1.006),(1.29,1.969,.722),(.077,.827,2.068),(-.028,.774,2.101),
                     ab(43.8,39.6),6.3,(0,.829,2.184),ab(1.2,-1),shift=ab(-.057,-.033))
    if name=='Cylinder':
        return dolly((-.559,.663,2.51),(-.301,.643,2.681),(-.003,.799,2.122),(.009,.813,2.145),
                     ab(74.,78.),9.7,(0,.79,2.139))
    if name=='Pulse':
        # 保持完整灯环与尾管在画幅内，焦面随首次亮灯从焊缝移到透镜。
        return dolly((-.374,.546,3.11),(-.124,.489,2.981),(-.024,.476,2.265),(0,.463,2.347),
                     ab(48.,39.8),4.8,mix((-.029,.559,2.22),(0,.396,2.373),smooth(t,.161,.543)))
    if name=='Tail':
        return dolly((-.046,.379,4.624),(.012,.696,7.312),(-.006,.57,2.05),(0,.53,1.318),
                     ab(42.1,78.5),8.4,(0,.538,2.282))
    if name=='Revolve':
        return arc(ab(149.,111.),ab(9.77,9.29),ab(2.123,3.347),ab((-.181,.354,.024),(.013,.357,-.056)),ab(62,54.1),9.1)
    if name=='Spine':
        return dolly((-.73,8.692,1.06),(.242,9.227,-.734),(.002,.309,.016),(.031,.346,-.087),
                     47.3,11.,None,ab(-10.1,10.),(1,0,0))
    if name=='Finale':
        return arc(ab(-63.2,-31.3),ab(9.636,8.811),ab(2.513,1.591),
                   ab((-.017,.411,-.364),(.15,.397,-.641)),ab(54.1,59.38),9.4,(0,.59,-.803))
    if name=='Profile':
        return dolly((-10.24,1.07,-.335),(-10.448,1.116,-.634),(0,.942,-.161),(0,1.021,-.173),57.4,10.)
    if name=='FloorAngle':
        return Lens((-4.385,-2.91,3.13),(0,.41,.083),36.1,10.,(0,.107,.078),shift=.054)
    if name=='FloorPlan':
        return Lens((0,-7.2,-.238),(0,.2,-.238),64,0,up=(-1,0,0),ortho=6.04)
    if name in ORBITS:
        # 闭合路径不重复末帧，角速度恒定。长轴接近视线时缓慢收窄视角。
        a=-40.-360.*t
        q=cos(radians(a))
        f=53.25+15.4*q**6
        h=.439-.103*q*q+.023*q
        return arc(a,9.85,2.76,(-.34*sin(radians(a))*q**4,h,-.158-.455*q),f,11.)
    if name=='VFace':
        return dolly((0,.618,-6.64),(0,3.061,-7.55),(0,.479,-1.285),(0,.369,-.553),
                     ab(66.2,83.),8.1,(0,.393,-1.721),shift=.014)
    if name=='VBlade':
        return dolly((-.471,1.55,-3.695),(.191,2.594,-3.33),(.017,.295,-2.062),(.01,.433,-1.526),
                     ab(30.44,37.64),7.,(0,.27,-2.462),shift=.024)
    if name=='VPod':
        return dolly((-1.329,.755,-1.477),(-1.507,1.544,-.862),(-.519,.479,-.255),(-.43,.562,.148),
                     ab(43.,39.),5.8,(-.49,.548,-.143))
    if name=='VTen':
        return dolly((-.896,1.325,2.363),(-1.177,1.82,1.317),(-.164,.58,1.607),(-.106,.546,1.505),
                     ab(67.,68.),6.7,(-.156,.592,1.681),ab(-5,1))
    if name=='VTop':
        return dolly((-.189,7.909,.82),(.251,8.138,-1.283),(0,.37,-.148),(0,.355,-.319),
                     74.,11.,None,ab(-6.1,6.1),(0,0,1))
    if name=='VCap':
        return dolly((-.262,1.366,.054),(.138,1.28,.049),(-.052,.52,-.409),(0,.492,-.461),ab(33.,37.),8.,(0,.59,-.632))
    if name=='VWheel':
        return dolly((-.037,.775,-.079),(.015,.742,-.168),(-.015,.616,-.661),(.006,.612,-.66),
                     ab(50.,53.),10.,(0,.597,-.64))
    if name=='VBack':
        return dolly((.47,.898,5.723),(.042,2.808,6.14),(.017,.528,1.655),(.004,.327,1.064),
                     ab(59.,75.),8.,(0,.559,2.221))
    if name=='VSignature':
        return arc(ab(-15.2,-3.79),ab(7.99,8.266),ab(5.816,4.816),(.185,.357,-.435),ab(87.,99.),10)
    raise KeyError(name)

def controls(name,t):
    # 使用 .blend 中的真实轴心和插销约束，翼片动作保持机械闭合。
    if name=='Lock':
        return {'Steer':-7.4*smooth(t,.29,.937)}
    if name=='Pit':
        return {'Service':smooth(t,.188,.851)}
    if name=='Front':
        return {'Aero':smooth(t,.207,.662)}
    if name=='Flap':
        return {'Aero':smooth(t,.274,.604)}
    if name=='Cylinder':
        return {'Aero':1.-smooth(t,.231,.754)}
    if name=='Pulse':
        return {'Brake':pulse(t,.344,.363,.507,.542)+pulse(t,.612,.637,.806,.857)}
    if name in ('Tail','Revolve','VBack'):
        return {'Brake':.87*pulse(t,.016,.081,.301,.321)+pulse(t,.351,.381,.471,.493)}
    if name=='VBlade':
        return {'Aero':smooth(t,.321,.773)}
    if name=='VWheel':
        return {'Steer':3.2*sin(2*pi*t),'Upshift':pulse(t,.46,.49,.52,.6)}
    return {}
