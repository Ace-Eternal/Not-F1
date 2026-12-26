# Mechanical connections specific to the Berlin chassis.
section('07   /   Front axle   ·   inboard hardware')
for s in sides:
    # The show tub is lower than the race tub. Rebuild the inner ends of
    # the upper A arm, the steering rod and the lower A arm on its surface.
    for z,h,length,dx,h1,rx in [(-1.745,.557,.098,.211,.563,.0174),(-1.697,.378,.079,.211,.364,.0148),(-1.814,.363,.072,.183,.376,.0113),(-1.147,.437,.097,.241,.444,.0155)]:
        a=sideX(z,h)
        v=V((s*a,h,z))
        oval('Monocoque   /   carbon socket','Black',v,(.007,rx*1.41,length*.78),32)
        rod('Inner ball joint','Graphite',v-V((s*.008,0,0)),v+V((s*.008,0,0)),rx,28)
        b=V((s*dx,h1,z))
        shaft('Wishbone   /   inner fairing','Carbon',[v-V((s*.006,.0,0)),v.lerp(b,.37),b],[length*.76,length*.596,length*.48],rx/(length*.61),30)
        for dz in (-.49,.49):bolt((s*(a+.005),h,z+length*dz),(s,0,0),.00305,'Graphite','Rod end')
    # Pushrod and rocker. A continuous surface joint covers the bulkhead clevis.
    q=V((s*.136,.559,-1.668))
    p=V((s*.194,.541,-1.643))
    rod('Rocker   /   pin','Graphite',q-V((0,0,.018)),q+V((0,0,.018)),.018)
    rod('Pushrod   /   liner','Titanium',q,q.lerp(p,.5),.0091)
    rod('Pushrod   /   end','Carbon',q.lerp(p,.209),p,.0137,24,flat=.58)
    oval('Upper wishbone   /   boot','Black gloss',(s*.139,.556,-1.742),(.016,.024,.066))
    # Mirror and halo roots
    shaft('Mirror   /   inboard mounting','Titanium',[(s*.252,.658,-.657),(s*.258,.686,-.644),(s*.279,.706,-.631)],[.018,.011,.009],1.72,24,(0,0,1))
    for z in (-.151,-.105):
        bolt((s*.302,topHeight(z,.302),z),(s*.54,.84,0),.0038)
    # Pitot-base quick-release, dome-headed fasteners and fairing ribbon
    for z in (-1.111,-1.07,-.982):
        x=.182
        bolt((s*x,topHeight(z,x),z),(s*.41,.89,0),.00276,'Graphite')
section('05   /   Power unit   ·   spine & roll hoop')
# Curved service hatch lands along the cover. Use local derivatives
# so the rings and retention pins adhere to the compound surface.
def normalOf(fn,u,v,ref):
    a=V(fn(u+.0001,v))-V(fn(u-.0001,v));b=V(fn(u,v+.0001))-V(fn(u,v-.0001))
    n=a.cross(b).normalized()
    if n.dot(V(ref))<0:n=-n
    return n
for s in sides:
    def surfAt(u,t):return outerpoint(s,u,t)
    def access(u,v):
        a=tau*u
        t=.75+.321*cos(a)*v;z=.227+.059*sin(a)*v
        return surfAt(z,t)+normalOf(surfAt,z,t,(s,1,0))*.00101
    for r1,r2,m in [(.04,.72,'Titanium'),(.72,.785,'Rosso'),(.785,.94,'White'),(.94,1,'Graphite')]:
        grid('Fuel service   /   collar',m,64,4,lambda u,v:access(u,lerp(r1,r2,v)),aim=(s,1,0))
    for a in (0,.25,.5,.75):bolt(access(a,.85),(s*.55,.86,0),.00193,'Graphite')
    # Small emergency marking beside the roll hoop
    def exting(u,v):
        z=.335+.029*sin(u*tau)*v
        t=.65+.165*cos(tau*u)*v
        return surfAt(z,t)+normalOf(surfAt,z,t,(s,1,0))*.0006
    for r1,r2,m in [(.02,.878,'White'),(.878,1,'Rosso')]:
        grid('Fire suppression   /   decal',m,52,3,lambda u,v:exting(u,lerp(r1,r2,v)),aim=(s,1,0))
    def ept(dx,dy):
        z=.335-dx*s*.029;t=.65-dy*.165
        return surfAt(z,t)+normalOf(surfAt,z,t,(s,1,0))*.00086
    for x,y,l,h in [(-.36,-.55,.185,1.1),(-.36,.37,.75,.18),(-.36,-.55,.75,.18),(-.36,-.085,.68,.17)]:
        grid('E   /   marking','Rosso',6,6,lambda u,v:ept(x+l*u,y+h*v),aim=(s,1,0))
    # Sill: metal join under the rear root and a removal pin.
    bolt((s*.273,.708,-.048),(s*.3,.95,0),.0048)
    # Main plane support at the gearbox.
    shaft('Rear stay   /   clevis','Carbon',[(s*.095,.51,1.672),(s*.08,.546,1.814),(s*.073,.605,1.883)],[.019,.011,.012],.79)
# Clean up the extremely small flat pole of the swept nose.
disk('Nose   /   pitot blank','Titanium',(0,.24,-2.919),.00048,2,n=20,sign=-1)
# Cockpit harness guide at the back of the head cushion.
block('Head restraint   /   rear inlay','Seat',(0,.714,.068),(.249,.095,.064),.028)
