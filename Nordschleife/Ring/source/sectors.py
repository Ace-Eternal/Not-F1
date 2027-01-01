"""Names and location labels from the project's OSM raceway trace."""
import numpy as np
from route import stories,to_q,track_length

def sections(road):
    q=road['q'];s=road['s']
    t=(q-q[0])%track_length;t[-1]=track_length
    def station(v):return float(np.interp((v-q[0])%track_length,t,s))
    all_names=[]
    for w in stories:
        name=w['name']
        if not name or name=='Nürburgring Nordschleife':continue
        if name=='T13':continue
        if name=='Mini-Karussell':name='Kleines Karussell'
        all_names.append((station(to_q(w['begin'])),name))
    # The racing lap begins and ends on the T13 transverse line.
    all_names.append((station(to_q(12728)), 'T13'))
    all_names.sort()
    out=[{'s':0,'name':'T13','spawn':0,'photo':14}]
    for m,name in all_names:
        if name==out[-1]['name']:continue
        offset=61 if name in ('Schwedenkreuz','Bergwerk','Aremberg','Hohe Acht','Fuchsröhre','Hatzenbach') else 32
        anchor=m+78.
        if name=='Karussell':
            m=float(road['joints'][0]);anchor=float(np.interp(234,road['ks'][road['ks']>=0],s[road['ks']>=0]));offset=148
        if name=='Kleines Karussell':
            m=float(road['littleJoints'][0]);anchor=m+18;offset=82
        if name=='Döttinger Höhe':anchor=station(18000)
        if name=='T13':anchor=0
        item={'s':round(m,2),'name':name,'spawn':max(0,round(m-offset,1)),'photo':round(anchor%track_length,1)}
        out.append(item)
    for i,item in enumerate(out[1:-1],1):
        end=out[i+1]['s']
        item['photo']=round(min(end-6,item['photo']),1)
    return out
