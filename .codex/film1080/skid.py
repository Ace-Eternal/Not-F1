# 2026-12-26 Codex，根据 Pursuit/src/sparks.py 的钛合金滑块接地模型制作弯前两次火星。
import random
from signals import box,paint
from road import *
from race import battle
def scrape():
    rng=random.Random(4513)
    incandescent=[]
    for i in range(11):
        frac=i*.1
        color=(1,.061+.457*frac,.005+.122*frac**2)
        m=paint('Titanium • '+str(i),color,.52,.07)
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=(*color,1)
        bs.inputs['Emission Strength'].default_value=62+206*frac
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        incandescent.append(m)
    for i in range(282):
        start=rng.triangular(2.986,3.323,3.151) if i<205 else rng.triangular(3.358,3.558,3.422)
        off=rng.uniform(-.257,.281);axle=rng.uniform(-1.433,-1.153)
        y,x=battle(6,start)
        up=rng.uniform(.87,3.6);lat=rng.uniform(-4.67,4.11);speed=rng.uniform(.16,.73)*54
        width=rng.uniform(.00241,.0055);life=rng.uniform(.096,.247)
        part=box((0,0,0),(width,width*2.43,width),incandescent[rng.randrange(11)])
        part.visible_shadow=False
        part.name='Skid / %03d'%i
        begin=math.floor(start*fps)-2;end=math.ceil((start+life)*fps)+3
        for f in range(begin,end):
            age=f/fps-start
            now=clamp(age,0,life)
            h=.018+now*(up-4.905*now)
            if h<.012:h=.012+.41*(.012-h)
            s=y+axle+speed*(1-math.exp(-7*now))/7
            p=at(s,x+off+lat*now,h)
            xform(part,p,road(s)[1].copy(),f)
            hot=clamp(1.28-1.27*now/life) if 0<age<life else .00001
            part.scale=(hot,hot*2.31,hot)
            k(part,'scale',f)
