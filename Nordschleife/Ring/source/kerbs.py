"""Interpret longitudinal kerb runs on the 2023 RLP orthophotograph.

The intervals are *manually read* endpoints in the working strip, not official
stations and not fixed lengths for each painted block. Shaded white/red kerbs
look blue/grey from the aircraft. Read the alternating contrast as well as
chroma, matching the camera rather than tiling a checker material.
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

# DOP20rgb. Left/right when driving clockwise. Karussell's own cast replaces
# the local entries on the overlapping half-kilometre of road.
left_runs=[
 (44,111),(127,266),(756,806),(880,935),(969,1046),(1115,1162),(1250,1319),
 (1524,1562),(1594,1631),(2555,2605),(2728,2852),(2952,3154),
 (3502,3699),(3930,3999),(4186,4224),(4346,4403),(4704,4772),
 (5087,5156),(5173,5185),(5222,5370),(5918,6024),(6144,6240),
 (6724,6822),(7376,7464),(7875,8096),(8160,8238),(8634,8707),(9000,9044),
 (9872,9921),(10640,10705),(10819,10866),(11476,11565),(11636,11971),
 (12530,12585),(12783,12834),(12921,13042),(13108,13193),(13452,13550),
 (13622,13741),(14002,14128),(14273,14390),(14479,14580),(14680,14773),
 (15040,15088),(15199,15284),(15495,15580),(15710,15862),(16000,16081),
 (16687,16805),(16925,17308),(17850,17896),(19801,19978),(20192,20289),(20584,20737)]
right_runs=[
 (214,274),(337,396),(535,610),(932,1005),(1190,1246),(1290,1359),(1440,1535),
 (1622,1656),(2280,2332),(2384,2429),(3800,3970),(4260,4300),(4516,4584),(4790,4909),
 (5028,5102),(5158,5316),(6250,6313),(6422,6550),(6804,6861),(6925,7006),(7035,7070),
 (7116,7140),(7315,7389),(7455,7546),(7728,7836),(7942,8073),(8110,8220),(8855,9023),
 (10169,10181),(10248,10267),(11244,11313),(11562,11716),(11866,11969),
 (12145,12292),(12430,12480),(12726,12771),(12845,12925),(13022,13114),(13330,13432),
 (13561,13625),(13769,13865),(14189,14276),(14392,14509),(14749,14899),
 (15126,15175),(15293,15453),(15904,16006),(16104,16183),(16504,16586),(16758,16930),
 (17326,17437),(17565,17694),(17852,17896),(20319,20402),(20542,20639)]

def smooth(x,sigma):
    return gaussian_filter1d(x,sigma,axis=0,mode="wrap")

def signal(strip):
    r,g,b=strip.transpose(2,0,1)
    # Log reflectance makes red under conifers comparable to red under sky.
    return np.log((r+14.)/(g+14.))*.62-np.log(g+12.)*.38-np.log(b+15.)*.12

def detect(rgb,s,edge,side):
    runs=left_runs if side==-1 else right_runs
    kerb=np.zeros(len(s),bool)
    for a,b in runs:kerb|=(s>=a)&(s<b)
    # Inspect the contrast in a two-metre transverse ribbon. Locate the
    # midpoint of the coloured shoulder independently of the white edge line.
    d=np.arange(-.95,1.501,.1)
    y=np.int32(np.rint(179.5+10*(edge[:,None]+side*d)))
    im=rgb[np.arange(len(y))[:,None],y].astype('f')
    x=signal(im)
    hp=x-smooth(x,3.)
    alternate=np.maximum(0.,-smooth(hp*np.roll(hp,4,axis=0),10.)).astype('f')
    repeat=np.maximum(0.,smooth(hp*np.roll(hp,8,axis=0),10.)).astype('f')
    evidence=(alternate+.6*repeat)*np.exp(-.5*((d-.34)/.61)**2)
    # Estimate central tendency, not the strongest individual paint pixel.
    denom=evidence.sum(axis=1)
    confidence=np.minimum(1.,denom/.028)
    rel=(evidence*d).sum(axis=1)/np.maximum(denom,1.e-8)
    rel=confidence*rel+(1.-confidence)*.38
    center=smooth(np.clip(rel,-.13,.90),5)
    weights=np.exp(-.5*((d-center[:,None])/.253)**2)
    avg=(hp*weights).sum(axis=1)/weights.sum(axis=1)
    # Locally fit the repeating rhythm of the visible paint. This rejects
    # treetops, gaps in shade and brief overlaps with the guardrails.
    candidates=np.arange(3.36,5.32,.08)
    carrier=np.exp(-2j*np.pi*s[:,None]/candidates)
    matched=smooth(carrier*avg[:,None],13)
    amp=np.abs(matched)
    peak=np.argmax(amp,axis=1)
    wave=np.real(matched[np.arange(len(s)),peak]*carrier[np.arange(len(s)),peak].conj())
    red=median_filter((.72*wave+.28*avg>0).astype('f'),3,mode='wrap')
    red[~kerb]=0
    # A weak phase still needs a visible alternation. Carry the period of the
    # nearest adjacent readable run, estimating the colour only over dropouts.
    for a,b in runs:
        at=np.where((s>=a)&(s<b))[0]
        if len(at)<5:continue
        read=at[amp[at].max(axis=1)>.017]
        if not len(read):
            red[at]=((s[at]-a)%4.<2.)
            continue
        changes=np.where(red[at][1:]!=red[at][:-1])[0]+1
        bounds=np.r_[0,changes,len(at)]
        for i,j in zip(bounds[:-1],bounds[1:]):
            if j-i<9:continue
            count=max(3,int(round((j-i)/8.))*2+1)
            red[at[i:j]]=np.abs(red[at[i]]-np.floor((np.arange(j-i)+.5)*count/(j-i))%2.)
    return kerb,red,center,confidence

def annotate(road):
    for side,label,letter in [(-1,'left','L'),(1,'right','R')]:
        k,c,m,confidence=detect(road['data'],road['q'],road[label],side)
        road['kerb'+letter]=k
        road['red'+letter]=c
        road['paintOffset'+letter]=m
        road['paintCertainty'+letter]=confidence
    return road
