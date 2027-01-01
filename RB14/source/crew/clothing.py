"""Racewear built around the project two-link arm rig. The articulated hands are
24 mm inboard of the generic fixture on each side to meet the RB14 hand grips.
The control wheel, helmet, backing shells and harness are independent modules.
"""
for key,file in [("Nomex1","Suit-"+number),("Glove1","Glove")]:
    material_tree=mats[key].node_tree
    for node in list(material_tree.nodes):
        if node.type in ("TEX_IMAGE","NORMAL_MAP"):material_tree.nodes.remove(node)
    texture(key,art/(file+".png"),normal=art/(file+"_N.png"),rough=art/(file+"_R.png"),gain=.75)
    setp(key,Specular_IOR_Level=.16,Sheen_Weight=.022,Sheen_Roughness=.74)

def seat_glove(points,s):
    """Ease the underside of the glove off the actual curved RB14 grip.
    Project cloth only within the contact patch, keeping the exposed side
    and the two paddle reaches in the driver's original local frame.
    """
    from mathutils.bvhtree import BVHTree
    import numpy as np
    surfaces=[]
    for obj in groups["Rack"].children:
        if obj.name not in ("Grip • "+side(s),"RB14 • carbon housing"):continue
        surfaces.append(BVHTree.FromPolygons([q.co for q in obj.data.vertices],
                       [tuple(p.vertices) for p in obj.data.polygons]))
    out=points.copy()
    for j,(x,y,z) in enumerate(points):
        if z< -22 or z>42 or x<106:continue
        p=V(convert((s*(x-24)*.001,y*.001,z*.001)))
        for surface in surfaces:
            for _ in range(3):
                q,n,idx,d=surface.find_nearest(p,.007)
                if q is None:break
                h=n.dot(p-q)
                if h>=.00066:break
                p+=n*(.00071-h)
        # Bridge the tiny seam between the two trim shells at the root
        # of the thumb. A nearest-normal test alone can oscillate there.
        px,py,pz=p.x*s*1000+24,p.z*1000,-p.y*1000
        area=ease((7.5-abs(px-123.8))/4.3)*ease((8.7-abs(py-7.3))/4.9)
        if pz>16:pz+=max(0,25.48-pz)*area
        out[j]=[px,py,pz]
    if os.getenv("REPORT") and s>0:
        hand=BVHTree.FromPolygons([convert((s*(x-24)*.001,y*.001,z*.001)) for x,y,z in out],
             grip.sculpt(LOD)[1].tolist())
        for screen in surfaces:
            q=screen.overlap(hand)
            if not q:continue
            indices=np.unique(grip.sculpt(LOD)[1][[j for i,j in q]].ravel())
            print("CONTACT",len(q),len(indices),"bounds",out[indices].min(0),out[indices].max(0))
            for i in indices[::max(1,len(indices)//9)]:
                x,y,z=out[i]
                pos=V(convert((s*(x-24)*.001,y*.001,z*.001)))
                near,n,idx,dist=screen.find_nearest(pos)
                print(" vertex",np.round(points[i],2),"to",np.round(out[i],2),"signed",round((pos-near).dot(n)*1000,2))
    return out

def wrapped_glove(grip,detail,s):
    """Round each finger around its own moving frame, keeping the cloth
    continuous through a bend and on the return under the thumb."""
    import numpy as np
    pts,faces,paths=grip.sculpt(detail)
    layout,back=grip.pattern(detail)
    tex=grip.unwrap(detail,s).copy()
    if s<0:tex=tex[:,::-1]
    free=~back
    for k,line in enumerate(paths):
        # Match each cut to its own arc in the shared handmade pattern.
        delta=np.diff(line,axis=0)
        lengths=np.linalg.norm(delta,axis=1)
        scale=9.1 if k==4 else 7.5*147/lengths.sum()
        start=1276 if k==4 else 46
        arc,angle,_=grip.rolled(pts,line,[-1,0,0] if k==4 else [0,1,0])
        chart=free&(np.abs(layout[:,:,0]-(start+arc[faces]*scale))<.0001).all(axis=1)
        theta=angle[faces]
        seam=(np.ptp(theta,axis=1)>np.pi)[:,None]
        theta=np.where(seam&(theta<0),theta+2*np.pi,theta)
        chart&=(np.abs(layout[:,:,1]-(1422-101*np.minimum(3.47,theta)))<.0001).all(axis=1)
        free&=~chart
        vertices=faces[chart]
        # The nearest point on a segment stops at its endpoint. Extend
        # across the knuckle on the bisector so no rows of fabric pile up.
        knots=np.r_[0.,lengths.cumsum()]
        tangent=grip.unit(delta)
        tangent=grip.unit(np.vstack((tangent[0],tangent[:-1]+tangent[1:],tangent[-1])))
        knot=np.argmin(np.abs(arc[:,None]-knots[None,:]),axis=1)
        gap=((pts-line[knot])*tangent[knot]).sum(axis=1)
        distance=np.where(np.abs(arc-knots[knot])<1e-7,arc+gap,arc)
        # Ease the return into unprinted suede, leaving the patches and
        # embroidery on the back of the glove at the artwork's exact scale.
        x=start+distance[vertices]*scale
        limit=1268 if k==4 else 4
        w=96 if k==4 else 159
        mask=x<limit+w
        x[mask]=limit+w*w/(2*w+limit-x[mask])
        theta=theta[chart]
        high=theta>3.18
        theta[high]=3.49-.31**2/(theta[high]-2.87)
        tex[chart,:,0]=x/2048
        tex[chart,:,1]=1-(1422-theta*101)/2048
    return np.ascontiguousarray(tex[:,::-1] if s<0 else tex,dtype=np.float32)

section("15  •  "+"Daniel Ricciardo   /   3" if number=="03" else "15  •  Max Verstappen   /   33")
group("Pilot",under="SeatFrame")
group("SuitTorso",under="Pilot")
group("Helmet",(0,.743,-.536),"Pilot")
group("Gloves",WC,"Rack")
with attach("SuitTorso"):
    body_profile=[(.185,.085,.078,-.656),(.221,.138,.089,-.639),(.282,.137,.094,-.618),
                  (.354,.126,.093,-.572),(.456,.151,.104,-.532),(.511,.16,.101,-.488),
                  (.567,.149,.092,-.457),(.591,.113,.08,-.454),(.619,.074,.071,-.466)]
    def torso(u,t):
        a=tau*(u-.5);y=lerp(.185,.619,t)
        w,r,z=sample(body_profile,y)
        wrinkle=.0034*sin(19*t-2*sin(a))+.00182*cos(31*t+2*a)
        return (-(w+wrinkle)*sin(a),y,z-(r+wrinkle)*cos(a))
    def pattern(p,u,t):
        return ((u-.25)%1,1-.268*(1-t))
    grid("Suit • front panel","Nomex1",steps(56,30,16),steps(65,42,22),torso,pattern,aim=(0,0,-1))
    oval("Neck seal","Leather",(0,.615,-.484),(.077,.064,.076),steps(24,16,8))
    for s in sides:
        # Shoulder, elbow and cuff. The local frame of each forearm
        # follows the same two-link mechanism in Blender and the game.
        group('Sleeve'+side(s),under='Pilot')
        def dressed(pts,tag,v0,v1,nu,nv,owner,wrinkles=True):
            # Each cross-section supplies centre, two radii and the outward
            # dorsal direction. UVs cross the back of the hand exactly once.
            def point(t,angle,pad=0):
                k=t*(len(pts)-1)
                j=min(len(pts)-2,int(k));p=k-j
                x,y,z=cat([a[:3] for a in pts],k)
                x-=.024*ease((-z-.585)/.177)
                # Accommodate the narrow 2018 shoulder opening. Taper the upper
                # sleeve down towards the armpit, releasing it above the elbow.
                level=1-ease((-z-.467)/.176)
                x-=.021*level
                y-=.041*level+.019*exp(-((z+.54)/.093)**2)
                x-=.014*exp(-((z+.596)/.07)**2)
                w,r,angleBack=cat([a[3:] for a in pts],k)
                ca,sa=cos(angle),sin(angle)
                a=lerp(v0,v1,t)
                crease=(exp(-((a-.305)*14)**2)+.52*exp(-((a-.676)*24)**2))*(
                         .0022*sin(a*197+2*sa)+.0019*sin(a*94-2.6*sa+ca))
                # Compressed fabric bunches near the wrist, with smaller folds
                # across the base of each finger. The seams follow the cloth.
                crease+=.00152*sin(a*117-2*sa+2*ca)*exp(-((a-.581)*20)**2)
                crease+=.00102*sin(a*179+4*sa+1.2*ca)*exp(-((a-.427)*18)**2)
                cord=.0009*cos(6*angle+t*1.7)*sin(pi*t)
                cord+=.00127*exp(-((sa*s-.49)*2.7)**2)*cos(t*22.2-2.1*sa*s)*sin(pi*t)
                cord+=.00072*cos(12*angle-1.7*t+1.2*sa)*sin(pi*t)
                bulge=crease+.0011*sin(angle*3-9*a)*sin(pi*t) if wrinkles else cord
                depth=(r+pad+bulge)*ca
                return V((s*x+(w+pad+bulge)*sa,y+cos(angleBack)*depth,z+sin(angleBack)*depth))
            def weave(p,u,v):return ((u+(0 if s<0 else 1))*.5,lerp(v0,v1,v))
            with attach(owner):
                grid(tag,'Nomex1',nu,nv,lambda u,v:point(v,(u-.5)*tau),weave,aim=(0,.73,.68))
            return point
        # Inclined shoulders, bent elbow, then the forearm. The final rings
        # overlap the glove binding, which turns rigidly with the steering rim.
        sleeveSpec=[(.122,.557,-.409,.061,.053,2.21),
                    (.138,.527,-.468,.061,.056,2.16),
                    (.146,.457,-.507,.056,.052,2.32),
                    (.15,.404,-.548,.052,.046,1.9),
                    (.152,.376,-.585,.052,.048,.25),
                    (.152,.382,-.620,.051,.046,.38),
                    (.15,.406,-.644,.053,.047,.694),
                    (.148,.437,-.671,.052,.047,.799),
                    (.146,.456,-.693,.048,.045,.785)]
        dressed(sleeveSpec,'Driver • Nomex suit and elbow',0,.323,
                steps(38,24,12),steps(59,37,17),'Sleeve'+side(s))
        gloveSpec=[(.147,.439,-.676,.054,.049,.794),
                   (.146,.445,-.682,.055,.05,.784),
                   (.146,.452,-.690,.055,.049,.78),
                   (.145,.465,-.702,.054,.048,.773),
                   (.145,.482,-.721,.052,.044,.738),
                   (.144,.501,-.740,.049,.042,.724),
                   (.143,.517,-.759,.045,.0375,.697),
                   (.143,.533,-.777,.040,.035,.629),
                   (.143,.539,-.786,.0415,.0358,.595),
                   (.143,.542,-.793,.041,.034,.55),
                   (.143,.545,-.799,.037,.032,.532)]
        cuff=dressed(gloveSpec,'Driver • flared gauntlet and wrist print',.3,.713,
                     steps(44,31,14),steps(58,43,15),'Sleeve'+side(s))
        with attach('Sleeve'+side(s)):
            for t,mat,r in [(.007,'Leather',.0022),(.042,'Nomex',.0011),(.89,'Leather',.0024),(.986,'Satin',.0018)]:
                pipe('Glove • rolled binding',mat,[cuff(t,i*tau/steps(42,28,14),.0004) for i in range(steps(42,28,14))],
                     r,steps(8,6,4),closed=True)
            if DETAIL:
                for k in (-1,1):
                    pipe('Glove • overlock seam','Leather',[cuff(t/24,k*1.065,.0004) for t in range(1,22)],.00092,5)
        group('Index'+side(s),xy(s*.132,.028,.007),'Gloves')
        group('Thumb'+side(s),xy(s*.107,-.003,.043),'Gloves')
        group('Hand'+side(s),xy(-s*.024,0,0),'Gloves')
        with attach('Hand'+side(s)):
            import importlib.util
            if s<0:
                glove_spec=importlib.util.spec_from_file_location('grip',ROOT.parent/'RB22/source/glove.py')
                grip=importlib.util.module_from_spec(glove_spec)
                glove_spec.loader.exec_module(grip)
            points,quads,_=grip.sculpt(LOD)
            xyzn=[xy(s*(x*.001-.024),y*.001,z*.001) for x,y,z in seat_glove(points,s)]
            glove=mesh('Racing glove '+side(s),'Glove1',xyzn,quads.tolist(),None,True,s<0)
            layer=glove.data.uv_layers.new(name='Grip')
            layer.uv.foreach_set('vector',wrapped_glove(grip,LOD,s).ravel())
# With the hips reclined the knees rise just behind the bottom of the rim.
# Keep the foot hinges independent from the sternum mesh hidden at eye level.
for s in sides:
    keys=[(.058,.254,-.611,.056,.057),(.058,.252,-.677,.056,.052),
          (.060,.252,-.739,.057,.059),(.062,.265,-.795,.059,.058),
          (.063,.293,-.884,.06,.058),(.065,.369,-.954,.057,.057),
          (.066,.403,-1.012,.052,.052),(.064,.403,-1.064,.047,.048),
          (.062,.372,-1.187,.049,.051),(.062,.352,-1.3,.04,.041),
          (.061,.347,-1.367,.031,.031)]
    def leg(t,a,add=0):
        j=t*(len(keys)-1)
        x,y,z=cat([k[:3] for k in keys],j)
        w,h,_=cat([(*k[3:],0) for k in keys],j)
        fold=.0024*sin(t*128+sin(a*3)*1.4)*exp(-((t-.399)*7)**2)+.0013*sin(t*93+sin(4*a)*2.5)
        return V((s*(x+(w+fold+add)*sin(a)),y+(h+fold+add)*cos(a),z))
    with attach('Pilot'):
        grid('Suit • quilted knee and shin','Nomex',steps(35,23,10),steps(63,48,12),
            lambda u,t:leg(t,(u-.5)*tau),lambda p,u,t:((u+(0 if s<0 else 1))*.5,.015+t*.252),aim=(0,1,0))
        for a,binding_mat,width in [(1.03,'Graphite',.0059),(1.19,'Signal' if number=='33' else 'Satin',.00148),(-.93,'Satin',.0017)]:
            pipe('Suit • trouser braid',binding_mat,[leg(i/39,a,.001) for i in range(40)],width,steps(8,6,4))
        if DETAIL:
            for j in range(7):
                pipe('Suit • kneecap pleats','Nomex',[leg(.421+.023*j+.016*cos(a/10),a/10,.0005) for a in range(-9,10)],.0019,6)
    ankle='Ankle'+side(s)
    group(ankle,(s*.061,.347,-1.367),'Pilot')
    with attach(ankle):
        oval('Boot • toe box','Leather',(s*.061,.371,-1.399),(.043,.079,.066),steps(23,15,8))
        oval('Boot • grip sole','Satin',(s*.061,.383,-1.45),(.043,.086,.019),steps(18,13,7))
        oval('Boot • padded cuff','Nomex',(s*.061,.347,-1.358),(.043,.039,.028),steps(18,13,7))
    hinge=V((s*.061,.305,-1.492))
    pedal='Pedal'+side(s)
    group(pedal,hinge,'SeatFrame')
    with attach(pedal):
        block('Pedal • tread','Aluminium',(s*.061,.404,-1.473),(.081,.124,.012),.004)
        rod('Pedal • lever','Titanium',hinge,(s*.061,.412,-1.481),.009)
        if DETAIL:
            for k in range(10):
                block('Pedal • grip','Rubber',(s*.061,.357+k*.0106,-1.4658),(.068,.0038,.0026),.00082)
    if DETAIL:
        with attach('SeatFrame'):
            rod('Pedal • pivot pin','Titanium',hinge+V((-.023,0,0)),hinge+V((.023,0,0)),.0068)
            for v in [-1,1]:
                block('Pedal • clevis','Aluminium',hinge+V((v*.014,-.009,0)),(.0047,.035,.018),.0026)
            block('Footwell • heel stop','Rubber',(s*.061,.284,-1.378),(.103,.012,.165),.004)

