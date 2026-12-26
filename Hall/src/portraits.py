"""Curated local-space lenses. Positive y points to the rear axle."""
def lenses(c):
    k=c['key']
    x=k=='x01'
    L=bounds[k]['span'][2];S=L/5.5
    sign=-1 if c['turn']>0 else 1
    def lens(name,eye,aim,f,stop,offset=0):
        loc=local(c,*eye)
        target=local(c,*aim)
        focus=(Vector(target)-Vector(loc)).length+offset
        return camera(k+'_'+name,loc,target,f,focus,stop)
    # Full length, photographed from the aisle. The axle plane is set just below the frame centre.
    a=radians({'w11':37,'x01':42,'mp421':47,'rb20':43,'w14':45}.get(k,49)*sign)
    dist=(7.82 if k in ('x01','w11') else 6.67)*S
    lens('portrait',(dist*sin(a),-dist*cos(a),{'w11':2.29,'x01':1.74,'mp421':1.89,'w14':1.33,'rb20':1.32}.get(k,1.61)),(.04*sign,-.55*S,.456),{'w11':47,'x01':44,'mp421':36.7}.get(k,37.6),1.48,-.55)
    if k=='w14':lens('tail',(-3.26*sign,2.67,1.89),(-.01*sign,.87,.45),22.1,3.8,-.48)
    else:lens('tail',(-4.10*sign*S,3.16*S,1.63),(-.02*sign,.68*S,.466),26.9 if x else 28.1,3.8,-.68)
    lens('front',(0,-6.32*S,1.05),(0,-1.17*S,.439),46 if x else 51,4.5,-.14)
    lens('plan',(-.00001,0,6.05),(0,0,0),30.6/S,7.1)
    lens('cockpit',(sign*1.17,.15 if not x else -.54,1.68),(.04*sign,(-.39 if x else -.36),.60),47.5,4.2)
    lens('wing',(-sign*1.79,-3.78*S,.74),(-sign*.20,-2.24*S,.253),33,4,-.03)
for c in cars:lenses(c)
