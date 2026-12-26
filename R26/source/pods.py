# Sidepod skins are swept around the actual mouth of the duct.
section('04   /   Cooling   ·   open side ducts')
# Perimeter control nets running around the inlet. Each curve grows from
# the upper inside corner, through the Coke-bottle flank, to the tunnel.
mouth=[(.252,.554,-.794),(.313,.564,-.793),(.39,.574,-.785),(.498,.58,-.763),(.564,.583,-.737),(.612,.572,-.681),(.633,.543,-.605),(.626,.501,-.554),(.594,.464,-.527),(.534,.431,-.542),(.458,.404,-.569),(.372,.378,-.598),(.304,.357,-.616),(.261,.368,-.638),(.242,.398,-.655),(.233,.45,-.694),(.235,.51,-.756)]
# Stations have matching splines so that the red shoulder and the
# double undercut share normals and a single paint boundary.
podnet=[
(-.464,[(.231,.668),(.299,.636),(.385,.616),(.52,.622),(.61,.612),(.667,.585),(.69,.544),(.691,.494),(.68,.449),(.646,.404),(.575,.344),(.48,.302),(.355,.274),(.267,.25),(.215,.281),(.198,.413),(.205,.567)]),
(-.267,[(.227,.708),(.326,.658),(.409,.624),(.546,.633),(.646,.624),(.699,.591),(.72,.541),(.721,.473),(.707,.413),(.678,.355),(.623,.295),(.515,.255),(.39,.244),(.284,.226),(.20,.246),(.177,.399),(.18,.617)]),
(.0,[(.16,.769),(.309,.701),(.407,.628),(.555,.635),(.648,.62),(.707,.579),(.724,.528),(.721,.455),(.697,.377),(.675,.312),(.603,.26),(.532,.246),(.382,.236),(.27,.21),(.18,.22),(.129,.406),(.134,.674)]),
(.207,[(.117,.796),(.293,.734),(.397,.634),(.54,.627),(.631,.604),(.688,.571),(.708,.51),(.706,.442),(.681,.371),(.654,.303),(.601,.26),(.519,.244),(.371,.23),(.269,.195),(.174,.208),(.11,.4),(.096,.704)]),
(.395,[(.105,.796),(.272,.733),(.371,.643),(.514,.616),(.61,.593),(.665,.551),(.683,.495),(.672,.432),(.653,.363),(.62,.299),(.576,.259),(.49,.24),(.362,.219),(.25,.182),(.16,.191),(.091,.393),(.081,.699)]),
(.56,[(.101,.76),(.23,.711),(.357,.634),(.488,.596),(.574,.569),(.627,.526),(.64,.472),(.624,.419),(.606,.363),(.577,.298),(.53,.263),(.455,.239),(.34,.208),(.241,.18),(.155,.184),(.087,.388),(.083,.69)]),
(.74,[(.096,.744),(.216,.69),(.33,.61),(.442,.566),(.516,.538),(.559,.503),(.575,.458),(.568,.41),(.546,.347),(.518,.291),(.472,.261),(.416,.234),(.309,.209),(.236,.181),(.147,.18),(.09,.385),(.084,.673)]),
(.951,[(.091,.721),(.198,.667),(.304,.578),(.377,.541),(.432,.512),(.465,.48),(.473,.431),(.462,.389),(.44,.336),(.409,.288),(.371,.258),(.331,.232),(.272,.21),(.213,.178),(.137,.174),(.084,.375),(.077,.655)]),
(1.097,[(.083,.698),(.174,.649),(.269,.553),(.332,.515),(.375,.489),(.393,.45),(.391,.413),(.38,.382),(.361,.334),(.339,.291),(.307,.258),(.283,.236),(.248,.215),(.205,.177),(.125,.17),(.083,.362),(.07,.644)]),
(1.275,[(.076,.676),(.157,.625),(.225,.548),(.271,.508),(.299,.481),(.308,.437),(.304,.408),(.296,.371),(.286,.334),(.267,.301),(.25,.277),(.232,.248),(.212,.224),(.18,.18),(.122,.168),(.077,.35),(.065,.628)]),
(1.484,[(.065,.656),(.144,.608),(.192,.549),(.215,.511),(.23,.48),(.236,.441),(.236,.407),(.222,.371),(.212,.34),(.199,.308),(.186,.283),(.178,.249),(.166,.22),(.15,.181),(.111,.17),(.062,.352),(.057,.606)]),
(1.708,[(.054,.632),(.123,.594),(.166,.552),(.189,.52),(.202,.484),(.205,.453),(.201,.414),(.195,.392),(.19,.376),(.175,.369),(.143,.365),(.094,.368),(.067,.374),(.054,.388),(.043,.401),(.035,.47),(.04,.568)])]
@lru_cache(None)
def podrail(t):
    x,y,z=closed_cat(mouth,t/17)
    data=[(z,x,y)]
    for depth,prof in podnet:
        q=closed_cat(prof,t/17)
        data.append((depth,q.x,q.y))
    return data
def outerpoint(s,z,t):
    curve=podrail(t)
    z0=curve[0][0]
    if z<-.464:z=lerp(z0,-.464,(z+.8)/.336)
    x,y=sample(curve,z)
    # The pod return must sit in the narrow strip between the cockpit
    # aperture and the exterior. Keep a smooth 10 mm radial margin.
    if -.865<z<.106:
        g=cellrow(z)[5]+.010
        if x<g+.016:
            a=sat((x-g+.016)/.032)
            x=g+.016*a*a
    return V((s*x,y,z))
def lip(s,d,t):
    x,y,z=podrail(t)[0][1:]+(podrail(t)[0][0],)
    # Two principal radii at the edge of the inlet, then a continuous
    # tunnel towards a recessed fin matrix. The underside sweeps aft.
    r=d*pi*.5
    return V((s*(x-.015*sin(r)*(x-.399)/.23),y-.015*sin(r)*(y-.487)/.119,z-.006*sin(r)+.009*(1-cos(r))))
def podcoat(s,z,t):
    if z>1.097 or t>11.42 and z>-.31:return 'Carbon',lambda p,u,v:(p[2]*8.22,v*.675)
    if z>.395:
        if t<1.0:return 'Carbon',lambda p,u,v:(p[2]*8.22,v*.675)
        return 'Fire',None
    if 4.18<t<9.85:return 'Alloy',lambda p,u,v:tile('Sidepod',((p[2] if s<0 else .032-p[2])+.85)/1.25,(p[1]-.18)/.497)
    if z<-.46 and 1.22<t<5.26:
        return 'Alloy',lambda p,u,v:tile('Camozzi',.5-(abs(p[0])-.424)*s/.207,(p[2]+.728)/.117)
    if z>-.267 and t<2.84:
        return 'Alloy',lambda p,u,v:tile('Shoulder',.5-s*(p[2]-.064)/.328,(2.508-v)/1.513)
    return 'Titanium',None
pzs=knots([-.8,-.731,-.61]+[v[0] for v in podnet],steps(8,5,3))
pts=knots(sorted(set(list(range(18))+[1.22,2.23,4.18,5.26,9.85,11.42])),steps(6,4,2))
for s in sides:
    def podpos(z,t):
        # Warp the parametric seam itself, preserving continuous topology.
        if z>.395:
            slope=1.34*sat((z-.395)/.702)
            t+=slope*max(0,(t if t<=1 else (5.4-t)/4.4))
        return outerpoint(s,z,t)
    skin('Sculpted sidepod   /   '+side(s),pzs,pts,podpos,lambda z,t:podcoat(s,z,t),flip=s<0,close_v=True)
    skin('Rolled edge   /   high voltage orange',lin(12),pts,lambda d,t:lip(s,d,t),lambda u,v:('Fire',None),flip=s>0,close_v=True)
    def bore(d,t):
        a=lip(s,1,t)
        b=V((a.x*.84+.052*s,.466+(a.y-.487)*.775,-.429))
        return a.lerp(b,d)+V((-.013*s*sin(pi*d),.006*sin(pi*d),0))
    skin('Inlet wall   /   '+side(s),lin(21),pts,bore,lambda d,t:('Fire' if d<.259 else 'Rosso' if d<.46 else 'Carbon',lambda p,u,v:(u*2.23,v*.46)),flip=s>0,close_v=True)
    rr=[bore(1,t) for t in pts[:-1]]
    mesh('Heat exchanger   /   backing','Duct',rr,[tuple(range(len(rr)))],smooth=False,flip=s<0)
    if DETAIL:
        for j in range(49):
            x=.285+j*.00625
            h=max(.01,.065-.102*abs(x-.425))
            block('Radiator   /   vertical fin','Graphite',(s*x,.477,-.43),(.0017,h*2,.002))
        for k in range(14):
            block('Radiator   /   core','Black',(s*.433,.423+k*.008,-.4315),(.3,.002,.0017))
        for z in (-.316,.383,1.101):
            rails('Skin split',lambda t:podpos(z,t),.22,11.95,86,.00078,'Graphite')
        for t in (1.06,2.84,4.31,6.62,8.4,9.62):
            q=podpos(-.3,t)
            bolt(q,(s*sin(t*.265),cos(t*.265),0),.0033,'Titanium')
    # A short carbon return on the open cooling exhaust.
    def outlet(u,v):
        a=podpos(1.708,v)
        return a.lerp(V((s*.11,.474,1.08)),u*.34)
    skin('Cooling exit   /   carbon return',lin(12),pts,outlet,lambda u,v:('Duct',None),flip=s<0,close_v=True)
section('05   /   Power unit   ·   spine & roll hoop')
# Continuously changing airbox sections, with a narrow fin extension
# supported by two contoured overhangs at the cooling outlet.
cow=[
 (.072,.934,.853,.093,.703),(.086,.938,.851,.101,.69),(.115,.94,.849,.105,.68),
 (.17,.94,.848,.109,.686),(.225,.941,.841,.115,.688),(.295,.941,.829,.122,.68),
 (.395,.94,.808,.131,.668),(.576,.94,.79,.127,.624),(.744,.931,.764,.12,.594),
 (.919,.912,.737,.114,.561),(1.086,.879,.71,.106,.54),(1.275,.785,.683,.095,.516),
 (1.476,.745,.663,.086,.503),(1.697,.737,.617,.075,.487),(1.813,.702,.586,.059,.477),
 (1.922,.653,.554,.034,.474),(1.979,.599,.54,.012,.483)]
# Intake upper edge sits about a metre off the road.
cow=[(z,hi+.079*(1-ease((z-.401)/1.4)),mid+.048*(1-ease((z-.35)/1.08)),w,low) for z,hi,mid,w,low in cow]
@lru_cache(None)
def cstats(z):return sample(cow,z)
def hoodpt(s,z,t):
    top,mid,w,base=cstats(z);radius=(top-mid)
    if t<=1:
        a=pi/2*t
        return (s*w*sp(sin(a),.848),mid+radius*sp(cos(a),.896),z)
    f=t-1
    d=.32*(1-ease((z-.18)/.19))
    return (s*w*(1+f*f*(.3-d)-.095*sin(f*pi)),lerp(mid,base,f),z)
def enginepaint(s,z,t):
    if z<.395:
        return 'Alloy',panel('Visit',s,.202,.39,.857,1.006)
    if z<1.09 and t<1.71:return 'Deco',lambda p,u,v:tile('Fin',((p[2] if s<0 else 1.254-p[2])-.395)/1.565,(p[1]-.615)/.52)
    return 'Carbon',lambda p,u,v:(u*8.22,v*1.11)
cz=knots([a[0] for a in cow],steps(7,4,2))
ct=knots([0,.33,.66,1,1.39,1.71,2],steps(9,6,3))
for s in sides:
    skin('Audi AFR   /   cover '+side(s),cz,ct,lambda u,v:hoodpt(s,u,v),lambda u,v:enginepaint(s,u,v),flip=s<0)
    rails('Access hatch boundary',lambda t:hoodpt(s,.395,t),0,2,50,.001,'Black')
    rails('Ridge joint',lambda z:hoodpt(s,z,1.667),.398,1.806,70,.0011,'Black')
    for z in (.378,.595,.913,1.352,1.728):bolt(hoodpt(s,z,1.57),(s,.1,0),.0026,'Graphite')
# Dorsal fin – distinct from the rounded plenum underneath.
fin=[(.276,1.006),(.482,1.018),(.665,1.015),(.797,1.003),(1.043,.966),(1.285,.928),(1.564,.896),(1.693,.886),(1.834,.486),(1.585,.523),(.956,.72),(.58,.849)]
spine=slab('Spine   /   shark fin','Deco',fillet('',fin,.011,5),0,.009,0,panel('Fin',-1,.425,1.985,.632,1.152),.0022)
spine.data.materials.append(mats['Black'])
for face in spine.data.polygons:
    if abs(face.normal.x)<.8:
        face.material_index=1
    else:
        for corner in face.loop_indices:
            a=spine.data.vertices[spine.data.loops[corner].vertex_index].co
            spine.data.uv_layers[0].uv[corner].vector=tile('Fin',((a.y+2*1.488 if a.x>0 else -a.y)-.425)/1.56,(a.z-.634)/.52)

# Deep rounded air intake with flared shoulders and a triangular splitter.
def trumpet(t):
    a=t*tau
    return V((.104*sp(sin(a),.792)*(1-.095*cos(a)),.926+.091*sp(cos(a),.81),.063-.01*cos(a)))
def collar(d,t):
    p=trumpet(t);ax=V((0,.926,p.z));v=p-ax
    sc,offset=sample([(-1,1.066,.089),(-.6,1.048,.042),(-.2,1.03,.008),(0,1,0),(.245,.954,-.002),(.582,.903,.005),(1,.873,.024),(2,.806,.18)],d)
    return ax+v*sc+V((0,0,offset))
skin('Induction   /   machined lip',knots([-1,-.6,-.2,0,.245,.582,1,2],5),lin(108),collar,lambda d,t:('Titanium' if d<0 else 'Fire' if d<1 else 'Duct',None),flip=True,close_v=True)
# Looking rearwards at the intake the visible face is -Z.
back=[collar(1.98,t) for t in lin(100)[:-1]]
mesh('Induction   /   inlet shadow','Duct',back,[tuple(range(len(back)))],smooth=False)
for s in sides:
    slab('Induction   /   divider '+side(s),'Rosso',fillet('',[(s*.066,.841),(s*.046,.841),(0,1.006),(s*.017,1.008)],.005),.149,.154,2,chamfer=.0037)
    shaft('Rollover extrusion   /   foot','Titanium',[(s*.072,.873,.11),(s*.077,.836,.099),(s*.086,.787,.079),(s*.112,.742,.052)],[.031,.018,.017,.026],1.56,24,ref=(0,0,1))
    # Small lateral FIA camera mount
    loft('Ear   /   mirror pod','Graphite',[(.098,.892,.049,.002,.65,s*.148),(.106,.893,.073,.008,.53,s*.148),(.143,.894,.074,.0145,.64,s*.148),(.171,.892,.073,.014,.62,s*.148),(.213,.891,.071,.004,.61,s*.148),(.227,.888,.066,.0006,.64,s*.148)],32,24)
    disk('Ear   /   optics','Lens',(s*.193,.892,.101),.0054,2,sign=-1)
    if s>0:oval('T-bar   /   landing','Black',(0,1.018,.205),(.041,.012,.065))
rod('FIA   /   T-bar support','Graphite',(0,1.015,.201),(0,1.108,.213),.018,24,flat=1.43,ref=(0,0,1))
loft('FIA   /   overhead camera','Black gloss',[(.104,1.095,.145,.002,.54),(.121,1.096,.17,.016,.54),(.158,1.096,.172,.021,.45),(.209,1.094,.171,.019,.42),(.274,1.095,.165,.012,.52),(.308,1.095,.162,.003,.55)],44,32)
for s in sides:
    block('Camera   /   lens seat','Black',(s*.123,1.095,.118),(.062,.025,.019),.005)
    disk('Camera   /   glass','Lens',(s*.129,1.094,.107),.009,2,sign=-1)
    for z in (.186,.242):
        rod('Camera   /   aerial','Graphite',(s*.04,1.102,z),(s*.04,1.132,z+.003),.004,12)
    bolt((s*.108,1.116,.152),r=.0027)
