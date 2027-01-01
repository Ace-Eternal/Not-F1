"""Survey-frame furniture shared by the realtime and Blender builds.

The file contains procedural geometry only. Input elevations and buildings:
© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0. Section names and barrier
references: © OpenStreetMap contributors, ODbL 1.0. Signs, colour schemes,
architectural openings and all small engineering details are interpretations.

Reference dates, checked against non-game sources:
  - 2023 DOP20 orthophotos, 2025 DGM1/DOM1/laser and LoD2 for placement.
  - 2025 Aremberg bridge (dark Xiaomi SU7 Ultra sponsor panel):
    https://nuerburgring.de/news/xiaomi-erster-industriepartner-bei-neuausrichtung-des-ring-werk?locale=en
    https://news.mydrivers.com/1/1046/1046526.htm
  - 2025 black Falken section signs. The exact section list and locations
    are inferred from the mapped segments, not a survey of each fixture:
    https://www.falkentyre.com/en/press/article/falken-to-become-an-official-sponsor-of-the-section-signs-at-the-nordschleife-from-2025
  - 2025 T13 PV conversion (510 modules and two fast chargers), 2026 name:
    https://nuerburgring.de/news/photovoltaik-und-schnelllader-bringen-gruene-energie-an-die-nordschleife?locale=en
    https://www.nuerburgring.de/news/ehemalige-tribuene-wird-zum-test-performance-center-t13?locale=en
  - 2024–25 digital monitoring was installed on the Nordschleife:
    https://nuerburgring.de/news/24h-nuerburgring-nutzen-erstmals-volle-digitale-power-an-der-nordschleife?locale=en
  - Döttinger Höhe Audi Sport gantry and Antoniusbuche Bilstein bridge:
    https://oversteer48.com/how-long-is-the-nurburgring-nordschleife/
    https://www.petrolart.de/70-doettingerhoehe.html?language=en
All lettering is ordinary type. No photographs, logos or game assets are
embedded. Layouts, sponsor colours and sign spacing remain approximations.

Tables consist of [record, offset, length, attributes] groups and a separate
flat float buffer in ENU coordinates. No object or material names are needed
to interpret them. Coordinates are always metres relative to the Ring origin.
"""
from __future__ import annotations
import math
from collections import Counter
from xml.etree import ElementTree
import numpy as np

from route import unit, stories, to_q, origin, raw, work
from rails import reference_q, wrap, BEAM, CONCRETE, DATA, TOTAL, HAND, logger

BOX, TRI, TEXT, NET, RETURN, BOUNDS, GRID = 1, 2, 3, 4, 5, 6, 7
METAL, PAVED, LIT, LOCAL = (1<<24),(2<<24),(3<<24),(1<<27)
UP = np.array([0.,0.,1.])
WHITE, IRON, ZINC, BLACK = 0xeeeae3,0x485153|METAL,0x9ca4a6|METAL,0x222626
RED, YELLOW, CEMENT, TAR = 0xb92025,0xeeb729,0x96948d,0x625f5e|PAVED


def v3(p,h=0.):
    return np.array([p[0],p[1],h])


def colour(rgb):
    a = np.clip(np.rint(rgb),0,255).astype(int)
    return int(a[0]*65536+a[1]*256+a[2])


class Kit:
    def __init__(self,road,rails):
        self.road,self.rails = road,rails
        self.index,self.data = [],[]
        self.size=0
        self.numbers=Counter()
        self.q = lambda u: reference_q(road,u)

    def add(self,kind,pts,style):
        p = np.asarray(pts,dtype='f').ravel()
        self.index.append([kind,self.size,len(p),int(style)])
        self.data.append(p)
        self.numbers[kind]+=1
        self.size+=len(p)

    def box(self,c,u,v,w,material):
        self.add(BOX,(c,u,v,w),material)

    def post(self,p,q,width,material,depth=None):
        w=q-p
        if np.linalg.norm(w)<1.e-4:return
        t = unit(w)
        u = unit(np.cross(t,UP if abs(t[2])<.97 else np.array([0.,1.,0.])))
        self.box((p+q)*.5, u*width, np.cross(t,u)*(depth or width),w,material)

    def triangle(self,p,q,r,material):
        self.add(TRI,(p,q,r),material)

    def label(self,c,u,v,title,paint=WHITE):
        # The local outward normal is U cross V. Source lettering is simple
        # text, rendered into an atlas in WebGL and editable type in Blender.
        self.add(TEXT,np.r_[c,u,v,[ord(a) for a in title]],paint)

    def board(self,p,u,w,h,txt,paint=BLACK,letters=WHITE,margin=.84):
        normal = unit(np.cross(u,UP))
        self.box(p,u*w,-normal*.075,UP*h,paint)
        self.label(p+normal*.061,u*w*margin,UP*h*.67,txt,letters)

    def frame(self,s):
        r = self.road
        xy = r.at(s,r.xy)
        R = v3(unit(r.at(s,r.n)))
        T = np.cross(UP,R)
        return v3(xy,r.at(s,r.z)),T,R

    def site(self,q):
        return self.frame(self.q(q))

    def width(self,s):
        p,t,n = self.frame(s)
        return tuple((self.road.at(s,self.rails[k])-p).dot(n) for k,_ in HAND)

    def result(self):
        table = np.asarray(self.index,'u4').ravel()
        return np.concatenate(self.data).astype('f'), table


def survey_bridge(kit,ref,kind):
    """Fit a straight deck or tubular gantry to the DOM ridge across the lane."""
    road = kit.road
    at = kit.q(ref)
    p,t,n = kit.frame(at)
    forward = np.linspace(-5.5,5.5,45)
    side = np.linspace(-4.,4.,17)
    sample = p + t*forward[:,None,None]+n*side[None,:,None]
    rise = road.cover(sample[:,:,:2])
    signal = np.clip((rise-3.5)*.72,0.,1.)
    along = (forward[:,None]*signal).sum(axis=0)/signal.sum(axis=0).clip(.1)
    yaw, shift = np.polyfit(side,along,1)
    if abs(yaw)<.38 and abs(shift)<3.5:
        p += t*shift
        n=unit(n+t*yaw)
        t=np.cross(UP,n)
    width = float(np.median(np.sum(signal,axis=0))*.25)
    crown = np.percentile(np.max(rise,axis=0),55)
    left,right = kit.width(at)
    if kind in ('Aremberg','Antoniusbuche'):
        # Two forest roads cross over the track. The eastern bridge also
        # carries a local road across the parallel B258 carriageway.
        blue = kind=='Antoniusbuche'
        a,b = (-46.,23.) if blue else (-18.,18.)
        w = np.clip(width,5.6,7.2)
        # Top surface is below the fence and mandatory clearance is kept
        # through the entire drivable width, including the corner cambers.
        h = np.clip(crown-1.17,6.35,7.25)
        deck = p+n*((a+b)/2)+UP*h
        span = b-a
        kit.box(deck-UP*.53,t*w,n*span,UP*1.06,0x898980)
        kit.box(deck+UP*.04,t*(w-.33),n*span,UP*.1,0x615e56|PAVED)
        for x in np.linspace(-w*.38,w*.38,4):
            kit.box(deck+t*x-UP*1.13,t*.44,n*(span-.22),UP*.24,0x62625b)
        for d in [min(left-1.85,-10.4),max(right+1.85,11.4)]:
            c = p+n*d
            kit.box(c+UP*(h/2-1.46),t*(w-.86),n*1.12,UP*(h+.72),0x777570)
            kit.box(c+UP*(h-1.62),t*(w-.45),n*1.92,UP*.62,0x8a8882)
            for lateral in [-1,1]:
                run = unit(t*lateral + n*np.sign(d)*.52)
                across = np.cross(run,UP)
                kit.box(c+t*(w*.42*lateral)+run*2.23+UP*(h*.22),
                        run*5.14,across*.52,UP*(h+.96),0x787771)
        for sgn in [-1,1]:
            rim = deck+t*sgn*(w/2-.065)
            kit.box(rim+UP*.12,t*.28,n*span,UP*.33,0xb0afa8)
            for dh in [.43,.82,1.28]:
                kit.box(rim+UP*dh,t*.059,n*span,UP*.076,IRON)
            for step in np.linspace(-span/2,span/2,int(span/2.)+2):
                kit.box(rim+n*step+UP*.75,t*.069,n*.075,UP*1.19,IRON)
        # Original typographic sponsor panels, placed on the measured deck.
        c = p-t*(w*.5+.24)+UP*(h+.25)
        if blue:
            kit.board(c,n,22.6,2.12,'BILSTEIN',0x1a568d,0xf3f3ee,.53)
            for d in [-8.55,8.55]:
                kit.box(c+n*d-t*.046,n*2.25,t*.052,UP*2.04,0xf0c72c)
                for x in [-.39,.39]:
                    kit.box(c+n*(d+x)-t*.083,n*.13,t*.043,UP*1.24,0x17528c)
        else:
            # The 2025 Aremberg installation is a dark SU7 Ultra banner.
            kit.box(c,n*19.8,t*.116,UP*1.98,0x161718)
            kit.label(c-t*.096-n*1.34,n*6.52,UP*1.173,'Xiaomi SU7',0xf5f4f0)
            kit.label(c-t*.096+n*3.41,n*2.5,UP*1.168,'Ultra',0xe6cb81)
        kit.board(p+t*(w*.5+.24)+UP*(h+.23),-n,16.0,1.46,'NORDSCHLEIFE',0x484c49)
    else:
        # Steel space truss. Two depth planes, crossed diagonals, foot plates
        # and collars are visible when approaching the gantry from below.
        finish = kind=='T13'
        a,b = min(-10.6,left-1.72),max(13.4,right+2.14)
        a,b = (min(a,-12.6),max(b,19.)) if finish else (a,max(b,20.2))
        bottom = float(np.clip(crown-1.96,5.49,6.37))
        top = bottom+1.68
        span=b-a
        c = p+n*(a+b)*.5
        waist = .51 if finish else .64
        for lateral in [a,b]:
            xy = p+n*lateral
            foot_z = min(-.2,road.height(xy[:2])-xy[2]-.31)
            kit.box(xy+UP*foot_z,n*1.87,t*2.12,UP*.97,CEMENT)
            for e in [-1,1]:
                rail = xy+t*(e*waist)
                kit.box(rail+UP*((bottom+foot_z)/2),t*.225,n*.26,UP*(bottom-foot_z),ZINC)
                kit.box(rail+UP*(foot_z+.54),t*.45,n*.46,UP*.19,IRON)
                for h in [bottom,top]:
                    kit.box(c+t*waist*e+UP*h, t*.156,n*span,UP*.17,ZINC)
            for level in np.linspace(foot_z+1,bottom-.85,6):
                kit.post(xy-t*waist+UP*level,xy+t*waist+UP*(level+.84),.084,ZINC)
        panels = int(round(span/1.45))
        for x in np.linspace(a,b,panels+1):
            kit.box(p+n*x+UP*bottom,t*(2*waist),n*.12,UP*.12,IRON)
            kit.box(p+n*x+UP*top,t*(2*waist),n*.12,UP*.12,ZINC)
            for e in [-1,1]:
                base=p+n*x+t*e*waist
                kit.box(base+UP*((bottom+top)*.5),t*.087,n*.084,UP*(top-bottom),ZINC)
                if x<b-.01:
                    kit.post(base+UP*bottom,base+n*(span/panels)+UP*top,.073,ZINC)
        mid=p-t*(waist+.13)+UP*((bottom+top)*.5)
        if finish:
            kit.board(mid,n,17.9,1.45,'NÜRBURGRING',0x303537,0xf1efea,.58)
            kit.box(mid+n*7.6-t*.058,n*1.9,t*.063,UP*1.37,RED)
            kit.label(mid+n*7.6-t*.101,n*1.4,UP*.77,'T13')
            for d in (-3.12,3.12):
                kit.box(p+n*d+UP*(bottom-.18),t*.49,n*.53,UP*.33,BLACK)
        else:
            kit.board(mid,n,21.8,1.94,'Audi Sport',0xeae9e3,0xb32027,.37)
            for d in [-8.65,8.65]:
                kit.box(mid+n*d-t*.045,n*2.93,t*.057,UP*1.83,0xb92429)
            kit.board(p+t*(waist+.13)+UP*((bottom+top)*.5),-n,20.,1.68,
                      'DÖTTINGER HÖHE',0x373c3d,0xf7f2e9,.62)
    logger(kind,'s',round(at,1),'DOM height',round(crown,2),'m','quadrature width',round(width,2))


def underpasses(kit):
    for way in stories:
        if not way['bridge']: continue
        a,b=to_q([way['begin'],way['end']])
        x=kit.q((a+b)/2)
        p,t,n=kit.frame(x)
        side=kit.width(x)
        # Include the parallel pit lane over the two T13 access roads.
        left = min(side[0]-.29,-6.9)
        right = max(side[1]+.29,10.66 if min(x,TOTAL-x)<250 else 6.93)
        deck=right-left
        stations=np.linspace(a-1.,b+1.,math.ceil((b-a)/3.)+2)
        for u,v in zip(stations[:-1],stations[1:]):
            one,_,_ = kit.site(u)
            two,_,_ = kit.site(v)
            base,tan,across = kit.site((u+v)/2)
            delta=two-one
            pivot = base + (left+right)*.5*across
            kit.box(pivot-UP*.89,delta*1.025,across*deck,UP*1.21,0x81837d)
            for d in (left,right):
                kit.box(base+across*d-UP*.53,delta*1.02,across*.26,UP*.94,0xb0aca4)
        for u in (a+.8,b-.8):
            base,tan,across = kit.site(u)
            kit.box(base+across*(left+right)*.5-UP*4.9,tan*1.4,across*deck,UP*6.9,0x777773)


def t13_centre(kit):
    # The 2023 orthophoto and 2025 DOM show five circulation openings in
    # the historic T13 stand, 116 m from gable to gable. Its top rises by
    # about three metres along the straight. The fascia reflects later test
    # centre use rather than bringing back historic grandstand spectators.
    center = np.array([-849.715,-1739.164,145.84])
    t = unit(np.array([-.70459,.70961,.0295]))
    n = unit(np.cross(t,UP))
    cream,steel,glass = 0xc5bfb6,0x686f73|METAL,0x364447|METAL
    center -= n*1.5
    for bay,x in enumerate(np.linspace(-46.,46.,5)):
        mid = center+t*x
        kit.box(mid-UP*4.1,t*23.,n*11.81,UP*7.2,0x858078)
        kit.box(mid-n*5.6-UP*2.3,t*22.94,n*.91,UP*4.1,cream)
        for i in range(15):
            base = mid + n*(i*.805-5.63) + UP*(i*.38+.08)
            # Five recessed circulation portals interrupt the lower tiers.
            if i<5:
                for e in [-1,1]:
                    kit.box(base+t*6.9*e,t*9.18,n*.848,UP*.425,0xb3a8a1)
            else:
                kit.box(base,t*22.95,n*.84,UP*.421,0xb6aea3)
            for e in [-1,1]:
                # Aisles break up the long rows, with painted step noses.
                kit.box(base+t*e*10.91+UP*.23-n*.366,t*.96,n*.115,UP*.06,0xd4c7a0)
        # The 2025 conversion removed the seats. The original sloping stands
        # support 510 modules. The five surveyed blocks receive a plausible
        # 17 by 6 rack layout each; the precise arrangement is an estimate.
        slope=unit(n+UP*.472)
        normal=unit(np.cross(slope,t))
        pivot=mid+UP*3.265
        kit.box(pivot-normal*.162,t*19.96,slope*10.96,normal*.196,0x323638|METAL)
        for j in range(6):
            for i in range(17):
                at=pivot+t*((i-8)*1.161)+slope*((j-2.5)*1.814)
                blue=[0x222c3a,0x1e2937,0x202b38,0x232e3a][(17*i+3*j+bay)%4]
                kit.box(at,t*1.14,slope*1.775,normal*.074,blue|METAL)
        for j in range(7):
            at=pivot+slope*((j-3.)*1.814)+normal*.031
            kit.box(at,t*19.84,slope*.027,normal*.055,0x9ca1a2|METAL)
        for i in range(18):
            at=pivot+t*((i-8.5)*1.161)+normal*.025
            kit.box(at,t*.024,slope*10.91,normal*.047,0x687071|METAL)
        # Fascia-return panels and maintenance stair rails at both gables.
        for e in [-1,1]:
            lower=mid+t*(e*11.46)-n*5.86
            high=mid+t*(e*11.46)+n*6.01+UP*5.69
            kit.triangle(lower,high,high-UP*5.72,0x8b8580)
            kit.post(lower+UP*.18,high+UP*.21,.143,0x82817e|METAL)
        kit.box(mid-n*3.68+UP*.63,t*4.55,n*4.71,UP*1.98,0x444748)
        kit.box(mid-n*5.94+UP*.67,t*4.42,n*.255,UP*2.0,glass)
        for j in [-2.19,-.08,2.19]:
            kit.box(mid-n*6.05+t*j+UP*.64,t*.13,n*.19,UP*2.18,steel)
        edge=mid-n*6.19-UP*.57
        kit.box(edge,t*22.98,n*.28,UP*1.69,0x293033)
        kit.box(edge-UP*.77,t*22.98,n*.308,UP*.125,RED)
        if bay in (0,4):
            kit.label(edge-n*.153,-t*8.2,UP*.97,'T13',0xe1dfd6)
        elif bay==2:
            kit.label(edge-n*.153,-t*19.7,UP*.81,'TEST & PERFORMANCE CENTER',0xf1efea)
        else:
            kit.label(edge-n*.153,-t*13.2,UP*.81,'NÜRBURGRING',0xe0dfda)
        # External supports and guard rail along the back of the structure.
        for dx in np.linspace(-11.,11.,6):
            high = mid+t*dx+n*5.86+UP*5.95
            low = high.copy()
            low[2] = kit.road.height(low[:2])-.45
            kit.post(low,high,.36,0x77746c)
            kit.post(high,high+UP*.85,.07,ZINC)
        kit.box(mid+n*5.86+UP*6.77,t*23.,n*.073,UP*.094,ZINC)
        for dx in [-10.34,10.34]:
            lo = mid+t*dx-n*5.74+UP*.87
            hi = mid+t*dx+n*5.83+UP*6.41
            kit.post(lo,hi,.065,ZINC)
            for u in [0.,.3,.6,1.]:
                pivot = lo*(1-u)+hi*u
                kit.post(pivot-UP*.82,pivot,.056,ZINC)



    for q in (55.,59.4):
        p,t,n=kit.site(q)
        at=p+n*17.91
        at[2]=kit.road.height(at[:2])+.05
        kit.box(at+UP*.078,t*2.1,n*1.59,UP*.185,0x91908a)
        kit.box(at+UP*1.38,t*1.12,n*.67,UP*2.48,0xd2cfca)
        kit.box(at+UP*1.52-n*.361,t*.996,n*.079,UP*1.93,0x222b2e)
        kit.box(at+UP*1.69-n*.411,t*.365,n*.036,UP*.558,0x576974|METAL)
        kit.box(at+UP*2.44-n*.412,t*1.02,n*.045,UP*.081,RED)
        for e in (-1,1):
            previous=at+t*(e*.44)-n*.35+UP*2.2
            for dx,h in [(.69,2.1),(.73,1.28),(.62,.64),(.49,.46),(.39,.58),(.37,1.28)]:
                point=at+t*(e*dx)-n*.49+UP*h
                kit.post(previous,point,.044,BLACK)
                previous=point


def apron_meshes(kit):
    """Extend the pit and visitor lanes across the same terrain as the verge."""
    from landscape import Margin
    margin = Margin({'v':kit.road.v.copy()},kit.rails)
    r = kit.road
    outlines = {}
    def patch(name,sign,profile,material,inner=None,step=1.25,across=7,raise_by=.037):
        q,d = np.array(profile).T
        cols = np.linspace(0.,1.,across+1)
        target = np.linspace(q[0],q[-1],int(np.ceil((q[-1]-q[0])/step))+1)
        u = kit.q(target)
        edge = r.at(u,r.d[:,0 if sign<0 else -1])
        lo = edge-sign*.008 if inner is None else sign*np.interp(target,*np.array(inner).T)
        if name=='T13_East':
            wall=r.at(u,kit.rails['outer'])[:,:2]-r.at(u,r.xy)
            wall_d=np.sum(wall*r.at(u,r.n),axis=1)
            enter=np.clip(np.minimum(target+196.,100.-target)/4.,0.,1.)
            lo+=(wall_d+.086-lo)*enter
        hi = sign*np.interp(target,q,d)
        hi = sign*np.maximum(hi*sign,lo*sign+.072)
        offsets = lo[:,None]*(1-cols)+hi[:,None]*cols
        xy = r.at(u,r.xy)[:,None]+offsets[:,:,None]*r.at(u,r.n)[:,None]
        h = margin.surface(xy.reshape(-1,2),r)[0].reshape(offsets.shape)
        # The DGM is the road below a bridge. Keep both bridge lanes at
        # deck level, including the outer apron behind the pit separator.
        if name.startswith('T13'):
            on = ((target>=-119.)&(target<=-96.))|((target>=99.)&(target<=133.))
            h[on] = np.maximum(h[on],r.at(u[on],r.z)[:,None]-.12)
        if inner is None:
            h[:,0] = r.at(u,r.v[:,0 if sign<0 else -1,2])
        h += raise_by
        if inner is None:
            h[:,0] -= raise_by-.007
        pos = np.dstack((xy,h))
        kit.add(GRID,np.r_[len(cols),pos.ravel()],material)
        if across>1:
            outlines[name]=np.vstack((xy[:,0],xy[::-1,-1]))
    # At T13 the pavement and the separate wall footing can be less than
    # 60 cm apart. Pin a dedicated apron to every single corresponding row
    # and to the exact survey cap. A coarse grid spanning the entire pit
    # would bridge over the intervening crest or expose triangular grass.
    station=wrap(r.q[:-1])
    selected=np.flatnonzero((station>=-197.)&(station<=101.))
    selected=selected[np.argsort(station[selected])]
    edge=r.v[selected,-1].copy()
    post=kit.rails['outer'][selected].copy()
    post[:,2]=kit.rails['outerBase'][selected]
    normal=np.column_stack((r.n[selected],np.zeros(len(selected))))
    gutter=np.stack((edge-normal*.011+UP*.004,
                     .76*edge+.24*post+UP*.014,
                     .38*edge+.62*post+UP*.021,
                     post+UP*.025,post+normal*.276+UP*.025),axis=1)
    kit.add(GRID,np.r_[5,gutter.ravel()],0x626063|PAVED)
    outlines['T13_Gutter']=np.vstack((gutter[:,0,:2],gutter[::-1,-1,:2]))
    # A narrow rubber-darkened drainage fillet under the concrete face.
    centre=post-normal*.139+UP*.029
    fillet=np.stack((centre-normal*.11,centre+normal*.12),axis=1)
    kit.add(GRID,np.r_[2,fillet.ravel()],0x4d4b48|PAVED)
    patch('T13_West',-1,[(-94.,7.),(-91.4,11.),(-86.,25.),(-75.,24.),
                        (-74.8,8.8),(-51.,8.5),(-12.,8.3),(-6.,8.4),(-5.6,23.),
                        (9.,23.),(17.,19.5),(25.,14.),(34.,10.),(44.,7.)],0x686668|PAVED)
    patch('T13_East',1,[(-204.,5.),(-189.,9.),(-148.,10.4),(-95.,10.2),(-88.,15.3),
                       (-67.,20.),(-35.,23.1),(-5.,25.8),(23.,27.2),(50.,27.3),(62.,26.5),(80.,18.6),(103.,9.6),(153.,8.35),(175.,5.)],
          0x777475|PAVED,across=13)
    # Concrete service slab in front of the old grandstand.
    patch('T13_Apron',1,[(-34.,19.2),(44.,20.4),(73.,20.)],0xa59f96|PAVED,
          [(-34.,9.65),(35.,10.2),(73.,10.4)],raise_by=.056)
    patch('Visitors',1,[(19135.,6.4),(19154.,11.),(19173.,14.1),(19260.,14.7),
                        (19341.,14.2),(19369.,8.6),(19391.,6.2)],0x636268|PAVED)
    patch('Entry',1,[(19236.,13.),(19254.,21.),(19269.,22.),(19285.,14.)],
          0x7d7a7a|PAVED,[(19236.,11.),(19285.,11.)],raise_by=.057)
    # Thin broken stripes remain behind the main timing line.
    for target in list(np.arange(-55.,33.,8.))+list(np.arange(19169.,19330.,10.)):
        d=8.8 if target<100. else 11.22
        patch('Lane',1,[(target,d+.07),(target+3.55,d+.07)],0xd5d1c6,
              [(target,d-.07),(target+3.55,d-.07)],across=1,raise_by=.075)
    np.savez(DATA/'aprons.npz',**outlines)


def circuit_signs(kit):
    # Section markers are referenced to the mapped segment, while distance
    # markers use the official 20,832 m loop starting at the T13 stripe.
    r = kit.road
    def install(s,side,label,mode):
        name='inner' if side<0 else 'outer'
        ix=int(np.searchsorted(r.s,s))
        if not kit.rails[name+'Flags'][ix]&BEAM:return
        cap=r.at(s,kit.rails[name])
        p,t,n=kit.frame(s)
        d=abs(n.dot(cap-p))
        if d>18.:return
        u=unit(n-side*t*.21)
        normal=unit(np.cross(u,UP))
        top=cap+n*side*.74
        ground=r.height(top[:2])
        ground=max(cap[2]-1.62,min(cap[2]-.53,ground))
        if mode=='section':
            w=np.clip(.19*len(label)+.72,2.52,4.36)
            h=.674
            high=top+UP*.975
            for offset in [-.36,.36]:
                foot=top+u*w*offset-normal*.088
                kit.box(v3(foot,ground+.084),u*.239,normal*.267,UP*.328,0x93948f)
                kit.post(v3(foot,ground-.078),v3(foot,high[2]+h*.45),.072,ZINC)
            kit.board(high,u,w,h,label,0x303431,0xf2f1e9,.874)
            kit.box(high+normal*.043+UP*(h*.454),u*w,normal*.025,UP*.069,0xa82024)
            kit.box(high-UP*.452,u*w,normal*.088,UP*.315,0x272b2b)
            kit.label(high-UP*.45+normal*.052,u*1.09,UP*.21,'FALKEN',0xebece9)
            kit.box(high-UP*.602,u*w,normal*.097,UP*.026,0xa62327)
        elif mode=='km':
            high=top+UP*.796
            foot=top-normal*.094
            kit.post(v3(foot,ground-.16),v3(foot,high[2]+.336),.079,ZINC)
            kit.box(high,u*.704,normal*.097,UP*.876,0xecebe4)
            kit.box(high+normal*.052+UP*.306,u*.668,normal*.026,UP*.211,0x285677)
            kit.label(high+normal*.074+UP*.304,u*.431,UP*.144,'km')
            kit.label(high+normal*.057-UP*.108,u*.468,UP*.435,label,0x252b2c)
        else:
            high=top+UP*1.29+normal*.132
            kit.post(v3(top,ground-.23),v3(top,high[2]+.72),.112,IRON)
            kit.board(high,u,1.23,1.28,'T13',0x282928,WHITE,.815)
            kit.box(high+normal*.044-UP*.56,u*1.19,normal*.037,UP*.1,RED)
            kit.board(high+UP*1.02,u,1.83,.515,'START / ZIEL',0xeeece3,0x252625,.9)
            for dh in [2.12,2.29]:
                kit.box(high+n*side*.067+UP*dh,u*.298,normal*.29,UP*.12,IRON)
            kit.post(high-normal*.132+UP*.51,high-normal*.132+UP*2.43,.044,ZINC)
    # The published partner agreement covers 31 boards. Use the prominent
    # mapped sections in driving order; a clean support location can be up
    # to 45 m from the nominal section boundary at a marshal opening.
    sections={'Sabine-Schmitz-Kurve','Hatzenbach','Hocheichen','Quiddelbacher Höhe',
              'Flugplatz','Schwedenkreuz','Aremberg','Fuchsröhre','Adenauer Forst',
              'Metzgesfeld','Kallenhard','Wehrseifen','Breidscheid','Exmühle','Bergwerk',
              'Kesselchen','Klostertal','Karussell','Hohe Acht','Hedwigshöhe','Wippermann',
              'Eschbach','Brünnchen','Pflanzgarten','Stefan-Bellof-S','Schwalbenschwanz',
              'Galgenkopf','Döttinger Höhe','Antoniusbuche','Tiergarten','Hohenrain'}
    seen=set()
    for seg in stories:
        name=seg['name']
        if name not in sections or seg['bridge'] or name in seen:continue
        seen.add(name)
        q=to_q(seg['begin'])+6.
        choices=[]
        for shift in (0.,8.,-9.,16.,27.,-22.,41.):
            s=kit.q(q+shift)
            for side,key in [(-1,'inner'),(1,'outer')]:
                cap=r.at(s,kit.rails[key])
                dist=np.linalg.norm(cap[:2]-r.at(s,r.xy))
                if dist>=17.8:continue
                if not kit.rails[key+'Flags'][np.searchsorted(r.s,s)]&BEAM:continue
                choices.append((dist+(1.3 if side<0 else 0)+abs(shift)*.24,side,s))
        if choices:
            _,side,s=min(choices)
            shown={'Karussell':'Caracciola-Karussell','Exmühle':'Ex-Mühle'}.get(name,name)
            install(s,side,shown,'section')
    for km in range(1,21):
        install(float(km*1000),1,str(km),'km')
    install(0.,1,'T13','timing')


def equipment(kit,mesh):
    # Exact fence positions at the Karussell gate. Align hinges and braces
    # to the two bays in the preserved infield survey.
    for line,side,local in mesh:
        if not local:continue
        t = np.c_[unit(np.gradient(line[:,:2],axis=0)),np.zeros(len(line))]
        n = np.cross(t,UP)
        def at(i,x,h,d=0):
            return line[i]+n[i]*x+UP*h+t[i]*d
        start=len(kit.index)
        for index in (61,87):
            a,b=at(index,-.065,.1),at(index+1,-.065,.1)
            c,d=at(index,-.065,2.33),at(index+1,-.065,2.33)
            for A,B in ((a,b),(c,d),(a,c),(b,d),(a,d),(a+UP,b+UP)):
                kit.post(A,B,.052,ZINC)
            for z in [.28,1.89]:
                kit.box(at(index,-.046,z),t[index]*.187,n[index]*.099,UP*.079,IRON)
            kit.box(at(index+1,-.081,1.10,-.054),t[index+1]*.19,n[index+1]*.072,UP*.12,IRON)
        for x,h,w,v,z,m in [(-.65,.035,.83,.67,.29,CEMENT),(-.65,.61,.71,.433,.89,ZINC),
                            (-.65,1.086,.765,.505,.058,0xa6a69d),(-.89,.62,.65,.04,.81,0x898e8b)]:
            kit.box(at(63,x,h),t[63]*w,n[63]*v,UP*z,m)
        for i in range(5):
            kit.box(at(63,-.916,.362+i*.036,-.12),t[63]*.25,n[63]*.017,UP*.014,BLACK)
        for row in kit.index[start:]:
            row[3]|=LOCAL



def city_surfaces(road):
    """Preserve the actual planar LoD2 roof and wall polygons near the road."""
    import hashlib
    files=sorted(raw.glob('LoD2_*.gml'))
    signature=hashlib.sha256(str([(f.name,f.stat().st_size) for f in files]).encode()).hexdigest()[:12]
    cache=DATA/f'buildings-{signature}.npz'
    if cache.exists():
        with np.load(cache) as saved:
            source=saved['coordinates']
            rows=saved['directory']
    else:
        rows=[]
        points=[]
        offset=0
        index=0
        for file in files:
            for _,obj in ElementTree.iterparse(file,events=('end',)):
                if not obj.tag.endswith('}Building'):continue
                kind=obj.findtext('{*}function',default='0')
                category=int(kind.split('_')[-1]) if kind.split('_')[-1].isdigit() else 0
                faces=[]
                for tag,role in [('RoofSurface',1),('WallSurface',2)]:
                    for ring in obj.findall('.//{*}'+tag+'//{*}exterior//{*}posList'):
                        p=np.fromstring(ring.text,sep=' ').reshape(-1,3)-origin
                        if len(p)>3 and np.linalg.norm(p[0]-p[-1])<.01:p=p[:-1]
                        if len(p)>=3:faces.append((role,p))
                obj.clear()
                if not faces:continue
                all_points=np.vstack([xyz for _,xyz in faces])
                center=all_points.mean(axis=0)
                radius=np.linalg.norm(all_points[:,:2]-center[:2],axis=1).max()
                if road.tree.query(center[:2])[0]>240+radius:continue
                index+=1
                for role,p in faces:
                    rows.append((index,category,role,offset,len(p)))
                    points.append(p)
                    offset+=len(p)
        source=np.vstack(points).astype('f') if points else np.empty((0,3),'f')
        rows=np.asarray(rows,'i')
        np.savez(cache,directory=rows,coordinates=source)
    buildings={}
    for number,category,role,offset,count in rows:
        buildings.setdefault((number,category),[]).append((role,source[offset:offset+count].astype('d')))
    return buildings


def polygon_triangles(points):
    """Triangulate in the dominant face plane, preserving the 3D boundary."""
    if len(points)==3:return [points]
    centered=points-points[0]
    n=np.cross(centered,np.roll(centered,-1,axis=0)).sum(axis=0)
    if np.linalg.norm(n)<.0001:return []
    drop=np.argmax(np.abs(n))
    pair=np.delete(points,drop,axis=1)
    if len(points)==4:
        a=np.cross(points[1]-points[0],points[2]-points[0])
        b=np.cross(points[2]-points[0],points[3]-points[0])
        if a.dot(n)>0 and b.dot(n)>0:
            return [points[[0,1,2]],points[[2,3,0]]]
    import shapely
    shape=shapely.Polygon(pair)
    if not shape.is_valid:shape=shape.buffer(0)
    if shape.is_empty:return []
    faces=shapely.constrained_delaunay_triangles(shape)
    output=[]
    for tri in faces.geoms:
        coords=np.asarray(tri.exterior.coords)[:-1]
        idx=np.argmin(np.sum((coords[:,None]-pair[None])**2,axis=2),axis=1)
        if len(np.unique(idx))==3:
            pt=points[idx]
            if np.cross(pt[1]-pt[0],pt[2]-pt[0]).dot(n)<0:pt=pt[::-1]
            output.append(pt)
    return output


def architecture(kit):
    road=kit.road
    structures=city_surfaces(road)
    count=0
    atlas=road.ortho
    draft=work/'landscape/ortho-partial.npy'
    if atlas is None and draft.is_file():atlas=np.load(draft,mmap_mode='r')
    for (number,category),panels in structures.items():
        cloud=np.vstack([p for _,p in panels])
        distances,near=road.tree.query(cloud[:,:2])
        edge=distances.min()
        if edge>192. or edge<6.:continue
        roof=[p for role,p in panels if role==1]
        footprint=cloud[:,:2].mean(axis=0)
        if np.ptp(cloud[:,2])<1.5:continue
        # Window layout, wall tint and roof finish are inferred details, not
        # part of the cadastre. Compute finish per building, not per facet.
        house=category==1000
        walls=[0xbeb8ad,0xc7c4b9,0xaca396,0xc1bdb1,0xbab9b5,0xd1cdba,0xafaca3][number%7]
        tin=(0x676d70,0x7b7870,0x545755,0x6d7272,0x685445)[number%5]
        if category==2463:walls=0x999488
        if atlas is not None and roof:
            centres=np.array([p[:,:2].mean(axis=0) for p in roof])
            rgb=road.sample(atlas,centres).astype('d')
            ok=np.min(rgb,axis=1)>16
            if np.any(ok):
                sample=np.median(rgb[ok],axis=0)
                if sample[1]<sample[0]+12. or sample[1]<sample[2]+13.:
                    tin=colour(np.clip(sample*.91+10.,42.,180.))
        count+=1
        for role,p in panels:
            if role==1:
                for tri in polygon_triangles(p):
                    kit.triangle(*tri,tin)
                if edge<93.:
                    for a,b in zip(p,np.roll(p,-1,axis=0)):
                        if abs(a[2]-b[2])<.11 and np.linalg.norm(a-b)>2.55:
                            kit.post(a-UP*.045,b-UP*.045,.098,0x5e605d|METAL)
                continue
            z=np.min(p[:,2])
            below=p.copy()
            below[below[:,2]<z+.18,2]-=1.52
            for tri in polygon_triangles(below):
                kit.triangle(*tri,walls)
            if edge>104.:continue
            # The outward vector is obtained from the building centre. Keep
            # inferred fenestration only on the facades facing the circuit.
            lo=p[np.argmin(p[:,2])]
            other=p[np.linalg.norm(p[:,:2]-lo[:2],axis=1).argmax()]
            line=v3(other[:2]-lo[:2])
            width=np.linalg.norm(line)
            if width<2.45:continue
            t=unit(line)
            n=np.cross(t,UP)
            mid=v3(lo[:2],z)+.5*line
            if n[:2].dot(mid[:2]-footprint)<0:n=-n
            if n[:2].dot(road.xy[near[distances.argmin()]]-mid[:2])<-3.:continue
            upper=p[:,2][p[:,2]>z+1.84]
            if len(upper)==0:continue
            eave=upper.min()
            height=eave-z
            if height<2.20:continue
            kit.box(mid+UP*.21+n*.027,t*width,n*.072,UP*.44,0x7a7770)
            levels=max(1,min(4,round(height/3.02)))
            rows=max(1,min(13,round(width/(3.1 if house else 5.55))))
            for level in range(levels):
                size=height/levels
                door=(not house and level==0 and height>2.72 and width>5.45)
                w=min(3.65 if door else 1.34,width/rows*.7)
                h=min(size*.71,3.05) if door else min(size*.465,1.29)
                for j in range(rows):
                    base=mid+t*width*((j+.5)/rows-.5)
                    q=base+UP*(level*size+(h/2.+.04 if door else size*.55))
                    kit.box(q+n*.047,t*(w+.13),n*.094,UP*(h+.136),0x646866)
                    kit.box(q+n*.099,t*w,n*.048,UP*h,0x838481 if door else (0x414c4f,0x495253,0x566364)[(j+level)%3])
                    if edge<68.:
                        if door:
                            for z0 in [-.29,-.075,.14,.36]:
                                kit.box(q+n*.128+UP*(z0*h),t*w,n*.026,UP*.026,0x676b69)
                        else:
                            kit.box(q+n*.132,t*.054,n*.044,UP*h,0xc3c0b8)
                            kit.box(q+n*.115-UP*(h*.5),t*(w+.28),n*.22,UP*.074,0xb5aea1)
    logger(count,'LoD2 buildings within 192 m of the road')



def wall_fittings(kit):
    """T13 wall dowels, expansion strips, shallow wheel scuffs and cabinets."""
    cap=kit.rails['outer']
    mask=kit.rails['outerFlags']&CONCRETE
    # A second linear crest sits approximately 2.1 m above the track from
    # q -51 m through +79 m in the 2025 returns. Connect it with upright
    # stanchions and a narrow intermediate safety cable.
    st=kit.q(np.linspace(-50.6,79.05,45))
    pivots=kit.road.at(st,cap)
    axes=kit.road.at(st,kit.road.n)
    rail=pivots+UP*1.014
    rail[:,:2]-=.089*axes
    for j,(a,b) in enumerate(zip(pivots,rail)):
        n=v3(axes[j]);t=np.cross(UP,n)
        kit.post(a-UP*.04,b,.059,ZINC)
        kit.box(a+UP*.076,t*.117,n*.102,UP*.218,IRON)
        kit.box(a+UP*.159,n*.168,t*.16,UP*.038,ZINC)
        if j:
            kit.post(rail[j-1],b,.087,0x727a7a|METAL)
            kit.post(rail[j-1]-UP*.112,b-UP*.112,.041,IRON)
            kit.post(rail[j-1]-UP*.517,b-UP*.517,.014,0x454c4a|METAL)
    mark=kit.q(24.1)
    p=kit.road.at(mark,cap);n=v3(kit.road.at(mark,kit.road.n));t=np.cross(UP,n)
    kit.post(p,p+UP*1.934,.077,ZINC)
    kit.box(p+n*.014+UP*1.776,t*.281,n*.267,UP*.42,IRON)
    kit.box(p-t*.154+UP*1.779,t*.07,n*.208,UP*.286,BLACK)
    rng=np.random.default_rng(685131)
    for i in np.flatnonzero(mask[:-1]):
        a,b=cap[i].astype('d'),cap[i+1].astype('d')
        length=np.linalg.norm(b-a)
        if length<.15:continue
        t=(b-a)/length
        n=unit(np.cross(t,UP))
        mid=(a+b)*.5
        front=mid-n*.063
        if i%3==0:
            for j in (-1,1):
                for level in (-.256,-.744):
                    c=front+t*(j*.083)+UP*level
                    kit.box(c,t*.049,n*.023,UP*.054,0x53524e)
                    kit.box(c-n*.014,t*.031,n*.015,UP*.031,0x8a8c88|METAL)
        if rng.random()<.245:
            # Scratches read as shallow scars rather than a repeated band.
            x0=front+UP*rng.uniform(-.78,-.392)
            for k in range(int(rng.integers(3,8))):
                length0=rng.uniform(.12,.69)*length
                pitch=rng.uniform(.008,.077)
                u=t*length0+UP*pitch
                o=x0+UP*rng.uniform(-.082,.11)+t*length*rng.uniform(-.117,.11)
                kit.box(o-n*(.0018*k),u,n*.005,UP*rng.uniform(.004,.018),
                        [0x55554d,0x736e65,0x686458,0x7c7b72][k%4])
        if i%17==0:
            # Timing conduit and its bolted backing, behind the separator.
            kit.box(mid+n*.238-UP*.308,t*.442,n*.237,UP*.592,0x767c7a|METAL)
            kit.box(mid+n*.237-UP*.049,t*.486,n*.274,UP*.084,0x9da09b|METAL)
            kit.post(mid+n*.297-UP*.55,mid+n*.297-UP*1.13,.039,IRON)



def raised_fixtures(kit):
    """Measured T13 lighting heads, plus isolated slender roadside masts.

    The 2025 laser scan contains the five rectangular tops on the pit wall.
    The other poles are filtered by height, narrow profile, clearance and
    spacing. Their equipment and orientation are inferred, and this is not
    intended to be a complete inventory of the circuit's camera network.
    """
    r=kit.road
    heads=np.array([[-835.07,-1788.01,147.38],[-853.08,-1773.24,148.49],
                    [-869.98,-1758.385,149.585],[-886.82,-1742.61,150.79],
                    [-902.87,-1726.75,151.73]])
    at,_=r.project(heads[:,:2],refine=3)
    for location,s in zip(heads,at):
        _,t,n=kit.frame(s)
        base=v3(location,r.at(s,kit.rails['outerBase']))
        kit.box(base+UP*.19,t*.315,n*.315,UP*.424,0x555a5b|METAL)
        kit.post(base,location-UP*.12,.133,0x747c7c|METAL)
        kit.post(base+UP*.23,base+UP*1.43,.174,ZINC)
        for h in [.65,1.35,2.22,5.83]:
            kit.box(base+UP*h,t*.194,n*.194,UP*.055,IRON)
        kit.box(location-UP*.111,t*1.64,n*.143,UP*.112,IRON)
        for e in [-1,1]:
            c=location+t*e*.429
            kit.box(c,t*.731,n*.62,UP*.239,0x737979|METAL)
            kit.box(c+UP*.138,t*.773,n*.654,UP*.064,ZINC)
            kit.box(c-UP*.124,t*.659,n*.541,UP*.051,0x323937|METAL)
            for j in [-.165,0,.165]:
                kit.box(c+n*j-UP*.154,t*.594,n*.141,UP*.016,0xc9cdc4|METAL)
    masts=getattr(r,'equipment',[])
    if not len(masts):return
    st,off=r.project(masts[:,:2],refine=2)
    accepted=[]
    priority=np.abs(masts[:,3]-7.47)+masts[:,4]*.5-masts[:,5]*.035
    for i in np.argsort(priority):
        x,y,h,extent,*_=masts[i]
        s,side=st[i],np.sign(off[i])
        p,t,n=kit.frame(s)
        index=np.searchsorted(r.s,s)
        key='inner' if side<0 else 'outer'
        if not kit.rails[key+'Flags'][index]&BEAM:continue
        distance=abs(off[i])-np.linalg.norm(r.at(s,kit.rails[key])[:2]-p[:2])
        if not (.58<distance<6.68 and 6.89<extent<8.29):continue
        if accepted and np.min(np.abs(wrap(s-np.asarray(accepted))))<45.:continue
        accepted.append(s)
        base=np.array([x,y,h])
        axis=unit(t*.94-n*side*.34)
        cross=np.cross(axis,UP)
        top=base+UP*(extent-.28)
        kit.box(base+UP*.043,t*.39,n*.39,UP*.7,CEMENT)
        kit.post(base-UP*.157,top,.112,ZINC)
        kit.post(base,base+UP*.97,.174,IRON)
        for ht in (1.27,3.46,extent-.82):
            kit.box(base+UP*ht,t*.162,n*.162,UP*.063,IRON)
        kit.box(base+UP*.826+n*side*.162,t*.375,n*.227,UP*.57,0x8b9595|METAL)
        for e in [-1,1]:
            head=top+e*axis*.324
            kit.post(top-UP*.36,head,.052,IRON)
            kit.box(head,axis*.34,cross*.21,UP*.187,0xc7c9c0|METAL)
            kit.box(head+UP*.104,axis*.43,cross*.237,UP*.042,0x697173|METAL)
            kit.box(head+e*axis*.169,axis*.027,cross*.173,UP*.141,BLACK)
    logger(len(accepted),'slender mast candidates behind the steel')


def structures(road,fields,steel,mesh):
    kit = Kit(road,fields)
    kit.add(BOUNDS,road.extent,0)
    for points,side,flags in steel:
        belongs = bool(np.linalg.norm(points[0,:2]-road.old['entry'][-1,:2])<11)
        kit.add(RETURN,points,int(side<0)|(flags<<1)|(LOCAL if belongs else 0))
    for points,side,old in mesh:
        kit.add(NET,points,int(side<0)|(LOCAL if old else 0))
    for q,name in [(4004.,'Aremberg'),(18060.,'Döttinger Höhe'),(19794.,'Antoniusbuche'),(20739.,'T13')]:
        survey_bridge(kit,q,name)
    underpasses(kit)
    t13_centre(kit)
    apron_meshes(kit)
    equipment(kit,mesh)
    circuit_signs(kit)
    wall_fittings(kit)
    raised_fixtures(kit)
    architecture(kit)
    logger('Furniture records',dict(kit.numbers))
    return kit.result()
