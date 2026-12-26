# Detail work common to both variants.
section('14   /   Steering wheel   ·   multifunction')
material('LCD','ffffff',.03,.32,'Dashboard27' if RACE else 'Dashboard',.13)
display=mats['LCD'];nodes=display.node_tree.nodes;links=display.node_tree.links
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.465
for o in list(scene.objects):
    if o.get('Source part','')==sourceMats[26]:
        d=o.data;d.materials[0]=display
        px=[v.co.x for v in d.vertices];py=[v.co.z for v in d.vertices]
        u0,u1=min(px),max(px);v0,v1=min(py),max(py)
        for loop in d.loops:
            k=loop.vertex_index;d.uv_layers[0].uv[loop.index].vector=((px[k]-u0)/(u1-u0),(py[k]-v0)/(v1-v0))
for key,col,power in [('Ready Green','00ff82',3.4),('Ready Amber','ffb811',2.2),('Ready Red','ff1606',1.8),('Ready Blue','41a4ff',2.8)]:
    material(key,col,.12,.19,coat=.41,emit=power)
with attach('Steering'):
    y0=.034 if RACE else -.006
    for j in range(15):
        x=(j-7)*.00608
        m=('Ready Green' if j in [0,1,2] else 'Ready Blue' if j in [13,14] else 'Lens')
        oval('Shift lamp %02d'%(j+1),m,(x,.68038+y0,-.59195),(.00193,.00193,.00114),16)
    for s in sides:
        for j in range(3):
            oval('Flag LED','Ready Amber' if j==0 else 'Lens',(s*.0567,.6581+y0+j*.0058,-.592),(.00165,.00165,.00125),16)
        for y in (.5855,.686):
            bolt((s*.103,y+y0,-.598),(0,0,1),.0022,'Graphite','Wheel face screw')
section('12   /   Rear wing and lights')
# Dark surround and two offset annuli of LED chips in the race director's lamp.
oLamp=(0,.395,2.4003)
for r,z,m in [(.049,2.397,'Black gloss'),(.0439,2.399,'Graphite'),(.0418,2.4,'Duct'),(.022,2.4006,'Black gloss')]:
    rod('Rear safety light   /   bezel',m,(0,.395,2.38),(0,.395,z),r,72)
for k in range(2):
    r=.0358-.0103*k
    for j in range(20-6*k):
        t=tau*(j+k*.5)/(20-6*k)
        p=(r*cos(t),.395+r*sin(t),2.401)
        oval('Rain light   /   TIR lens','Red',p,(.0047,.0047,.0029),14)
        disk('Rain light   /   die','Lamp',(p[0],p[1],2.404),.00246,axis=2,n=12)
for s in sides:
    for j in range(9):
        y=.834+j*.0159
        oval('Wing tip light   /   lens','Red',(s*.5703,y,2.449),(.0051,.007,.0022),14)
        block('Wing tip light   /   die','Lamp',(s*.5703,y,2.451),(.0066,.0094,.0017),.0007)
# Hot end of the turbo exhaust. Concentric liner and welded rolled rim.
def exhaustPipe():
    gear=next(o for o in scene.objects if o.get('Source part')==sourceMats[8] and o.name.startswith('Exhaust'))
    pts=[V((v.co.x,v.co.z,-v.co.y)) for v in gear.data.vertices]
    z=max(p.z for p in pts);lip=[p for p in pts if p.z>z-.006]
    y=sum(p.y for p in lip)/len(lip)
    r=max(hypot(p.x,p.y-y) for p in lip)
    print('Exhaust coordinates:',y,z,r,flush=True)
    if r<.02 or r>.09:return
    def shell(a,b,ra,rb,m):
        grid('Turbo outlet   /   '+m,m,steps(90,52,28),2,lambda u,v:(lerp(ra,rb,v)*sin(u*tau),y+lerp(ra,rb,v)*cos(u*tau),lerp(a,b,v)),flip=True)
    for offset,size,scale,m in [(-.072,.045,1.004,'Heat'),(-.027,.015,1.018,'Inconel'),(-.012,.018,1.018,'Oxide'),(.006,.002,1.011,'Steel')]:
        shell(z+offset,z+offset+size,r*scale,r*scale,m)
    shell(z+.008,z+.0082,r*1.011,r*.941,'Titanium')
    shell(z+.008,z-.08,r*.941,r*.934,'Duct')
    disk('Tailpipe   /   interior','Duct',(0,y,z-.074),r*.948,2,n=64)
    for a in (-.028,-.013,.004):
        pipe('Exhaust   /   weld','Inconel',[(r*1.011*sin(i*tau/92),y+r*1.011*cos(i*tau/92),z+a) for i in range(92)],.00135,8,closed=True)
exhaustPipe()
