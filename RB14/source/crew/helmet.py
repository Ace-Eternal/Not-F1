"""HANS-ready helmet shell with a separate visor, fasteners, vents and edge trim.
Dimensions are in mm against the crown and visor elevations. The visor is opaque
in the game and the interior is padded; no driver likeness is modelled.
"""
section("16  •  Arai  /  "+("D. Ricciardo" if number=="03" else "M. Verstappen"))
material("RB14 helmet","ffffff",.075,.271,coat=.35)
texture("RB14 helmet",art/f"Arai-{number}.png")
setp("RB14 helmet",Specular_IOR_Level=.355,Coat_Roughness=.18)
material("RB14 shield","282c3f" if number=="03" else "313849",.72,.112,coat=.44)
material("RB14 clear edge","647181",.66,.161,coat=.53)
material("Helmet seals","10111a",.12,.46)
# h, half-width, front radius, back radius
lid_sections=[
  (0,87,143,111),(3,97,158,119),(8,104,163,129),(14,108,166,135),
  (22,111,169,139),(35,115,173,145),(49,117,175,151),
  (63,120,169,155),(79,123,165,158),(95,125,158,160),
  (108,125,152,162),(126,126,147,162),(151,125,144,159),
  (172,122,139,154),(188,118,136,149),(200,114,128.5,143),
  (214,108,121,136),(223,103,116,130),(232,95,109,122),
  (245,82,94,105),(257,64,73,83),(266,42,47,53),(270,23,25,29),
  (271.92,3.1,3.35,3.88),(272,.1,.1,.1)]
def helmet(a,h,pad=0):
    rx,front,back=sample(lid_sections,h)
    c=cos(a);s=sin(a)
    # A narrower jaw and slight overhang above the neck roll.
    bulge=max(0,1-h/106)*ease((.68-abs(a))/.47)
    jaw=6.4*ease((83-h)/69)*ease((abs(a)-.58)/.83)
    x=(rx+pad)*s*(1-.078*bulge)
    z=-(front+pad if c>0 else back+pad)*c
    y=h+jaw
    return V((x*.001,.6+y*.001,-.536+z*.001))

def wrap_point(u,v):
    return helmet((.5-u)*tau,lerp(.25,231,v))
def wrap_uv(p,u,v):
    h=lerp(.25,231,v)
    return (u,1-(1160-5*h)/2048)
def crown(u,v):
    # Uniform polar spacing prevents a pinched apex.
    return helmet((.5-u)*tau,231+40.999*(2*v-v*v))
def crown_uv(p,u,v):
    x,z=p.x*1000,(p.z+.536)*1000
    return ((480+x*4.04)/4096,1-(1612+(z-6)*3.02)/2048)
groups["Helmet"].location+=V(convert((0,.018,.035)))
with attach("Helmet"):
    grid("Arai • shell","RB14 helmet",steps(148,82,34),steps(56,32,18),wrap_point,wrap_uv,aim=(0,0,-1))
    grid("Arai • crown","RB14 helmet",steps(148,82,34),steps(32,21,12),crown,crown_uv,aim=(0,1,0))
    # Dark wraparound lower rubber trim. The liner is independent of the paint.
    for h,r,mat in [(7,4.6,"Helmet seals"),(11,1.16,"Black")]:
        pipe("Arai • base welt",mat,[helmet(a*tau/112,h,.1) for a in range(-56,56)],
             r*.001,steps(10,7,5),closed=True)
    oval("Arai • inner liner","Duct",(0,.61,-.556),(.101,.022,.108),steps(32,18,12))

    def shield(u,v,clearance):
        a=(u-.5)*2.83
        q=abs(a)/1.415
        low=101-5.4*cos(pi*q)+20*q**5
        high=198-27*q*q-18*q**4
        # Shorten the outer edge and wrap back around the pivot screw.
        aa=a*(1-.067*(2*v-1)**2*q**3)
        return helmet(aa,lerp(low,high,v),clearance+2.8*(1-q**2)*sin(v*pi))
    grid("Visor • gasket","Helmet seals",steps(78,44,24),16,
         lambda u,v:shield(u,v,4.72),aim=(0,0,-1))
    grid("Visor • smoked polycarbonate","RB14 shield",steps(97,58,30),steps(28,16,10),
         lambda u,v:shield(.009+.982*u,.038+.939*v,6.08),aim=(0,0,-1))
    for h,delta in [(.063,0),(.625,.8),(.945,.16)]:
        pipe("Visor • edge laminate","RB14 clear edge" if h<.1 else "Helmet seals",
             [shield(.021+.958*j/87,h,6.26+delta) for j in range(88)],.00081,steps(8,6,4))
    grid("Visor • sponsor strip","RB14 helmet",steps(97,58,30),12,
         lambda u,v:shield(.884-.768*u,.608+.342*v,6.97),
         lambda p,u,v:((1051+u*2998)/4096,1-(1635-428*v)/2048),aim=(0,0,-1))
    grid("Visor • timing strip","RB14 helmet",steps(84,54,24),6,
         lambda u,v:shield(.869-.738*u,.064+.094*v,6.94),
         lambda p,u,v:((1051+u*2998)/4096,1-(1825-144*v)/2048),aim=(0,0,-1))
    # The crown intake surrounds taper towards the rear. Metallic spines
    # and black openings give a separate readable outline under highlights.
    for s in (-1,0,1):
        a=s*.66;h0=212 if s else 232
        def hood(t,v):
            aa=a+(t-.5)*(.177 if s else .163)*(1-v*.45)
            h=h0+v*(24 if s else 20)
            p=helmet(aa,h)
            n=V((sin(aa)*.71,.67,-cos(aa)*.71)).normalized()
            crown_h=.0064*(1-v**1.55)*sin(pi*t)**.58+.00049
            return p+n*crown_h
        grid("Arai • inlet blister","RB14 clear edge",steps(18,10,6),10,hood,aim=(0,1,-1))
        grid("Arai • inlet throat","Duct",steps(18,10,6),2,
             lambda u,v:helmet(a+(u-.5)*(.177 if s else .163),h0,.38).lerp(hood(u,0),v),aim=(0,0,-1))
        pipe("Arai • duct lip","Black",[hood(j/19,0) for j in range(20)],.00054,6)
    for s in sides:
        # Corner pivot and raised tear-off post with washer and slotted pin.
        for a,h,r,base in [(1.401,155,14.2,1.1),(1.179,153,7.1,7.5),
                           (1.189,101,4.6,1.8),(1.885,49,15.2,1.6)]:
            p=helmet(a*s,h,base)
            n=V((s*sin(a),-.32 if h<70 else .097,-cos(a))).normalized()
            radial=.001*r
            rod("Arai • pivot recess","Helmet seals",p-n*.003,p+n*.0014,radial*1.08,steps(30,18,10))
            rod("Arai • tear-off post" if r<10 else "Arai • metal keeper","Steel",p+n*.0006,p+n*.0048,radial,steps(32,16,8))
            rod("Arai • machined ring","Aluminium",p+n*.00472,p+n*.00545,radial*.819,steps(30,16,8))
            rod("Arai • screw seat","Graphite",p+n*.00543,p+n*.00563,radial*.613,steps(28,14,8))
            rod("Arai • slotted fastener","Steel",p+n*.00557,p+n*.00591,radial*.534,steps(26,14,8))
            if h<70:
                rod("HANS • anchor","Steel",p+n*.0056,p+n*.011,radial*.29,20)
                rod("HANS • tether button","Aluminium",p+n*.0108,p+n*.0127,radial*.44,24)
                rod("HANS • internal hex","Duct",p+n*.01264,p+n*.0128,radial*.16,6)
            else:
                d=V((.3*s,.44,.83)).normalized()
                d=(d-n*n.dot(d)).normalized()*radial*.408
                rod("Arai • coin slot","Black",p+n*.00598-d,p+n*.00598+d,.00066,6)
        p=helmet(s*1.18,153,8);n=V((s*.91,0,-.41))
        a=p-n*.003
        b=helmet(s*1.24,127,7.32)
        pipe("Visor • hinge latch","Black",[a,a+(b-a)*.26,b],[.0084,.0073,.0061],16,flat=.54,ref=(s,0,0))
        rod("Visor • hinge pin","Graphite",b,b+n*.0023,.0049,14)
        # Inset twin chin vents with curved rubber surrounds.
        for h,w,mat in [(74,3.23,"Black"),(74,2.21,"Duct")]:
            path_v=[helmet(s*(.031+j*.019),h+1.67*(j/12)**2,(1.05 if mat=="Black" else 2.44)) for j in range(13)]
            pipe("Arai • chin inlet",mat,path_v,w*.001,10,flat=.81)
            if mat=="Duct" and DETAIL:
                for j in range(1,12,2):
                    p=path_v[j]
                    rod("Arai • vent mesh","Graphite",p+V((0,-.0016,-.0022)),p+V((0,.0016,-.0022)),.00019,5)
        # Low-profile clear aero lip ahead of the chin opening.
        pipe("Arai • lower moulding","RB14 clear edge",
             [helmet(s*.455*j/32,25+4.5*sin(j*pi/34),.274) for j in range(33)],.00147,8,flat=.87)
    # The flat transparent brow clip remains dark at the exposed fastener.
    p=helmet(-.715,98,6.29)
    n=V((-.66,0,-.75))
    rod("Visor • lock","Satin",p-n*.005,p+n*.004,.0074,22)
    rod("Visor • brass catch","Ti oxide",p+n*.0039,p+n*.0047,.00327,12)

