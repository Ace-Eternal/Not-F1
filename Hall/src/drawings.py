"""Ray-cast true side elevations for the backlit entrance panels."""
from setup import *
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from PIL import Image,ImageDraw,ImageFont,ImageFilter
def elevation(k,mirror):
    source=work/k
    scene=EmbreeScene()
    v=np.fromfile(source/'vertices','<f4').reshape(-1,6)
    f=np.fromfile(source/'faces','<i4').reshape(-1,3)
    scene_mesh=TriangleMesh(scene,v[:,:3].copy(),f)
    w,h=3600,1050
    x=np.linspace(-2.54,2.54,w,dtype='f')
    y=np.linspace(1.27,-.21,h,dtype='f')
    if mirror:x=-x
    depth=np.empty((h,w),'f')
    for row in range(0,h,50):
        a,b=np.meshgrid(x,y[row:row+50])
        origin=np.stack([np.full_like(a,2 if mirror else -2),b,a],axis=-1).reshape(-1,3)
        vecs=np.zeros_like(origin);vecs[:,0]=-1 if mirror else 1
        depth[row:row+50]=scene.run(origin,vecs,query='DISTANCE').reshape(-1,w)
    d=np.minimum(depth,4)
    silhouette=(d<4)
    grad=np.maximum(*[np.abs(np.diff(d,axis=i,append=np.take(d,[-1],axis=i))) for i in (0,1)])
    edges=np.maximum(*[np.abs(np.roll(d,-1,axis=i)+np.roll(d,1,axis=i)-2*d) for i in (0,1)])
    weight=np.clip(np.sqrt(edges*192)+grad*24,0,1)
    field=np.clip(7+silhouette*22+weight*186,0,255).astype('uint8')
    return Image.fromarray(field).filter(ImageFilter.MaxFilter(3)).resize((2880,840),Image.Resampling.LANCZOS)
fontroot=Path('/System/Library/Fonts/Supplemental')
def plate(k,label,legend,mirror,idx,axles):
    fg=elevation(k,mirror)
    palette=[]
    for j in range(256):
        u=min(1,j/213)
        if u<.18:c=[10+u*142,12+u*125,16+u*105]
        else:c=[35+(u-.18)*266,34+(u-.18)*219,35+(u-.18)*163]
        palette.extend(min(255,round(b)) for b in c)
    fg.putpalette(palette)
    I=Image.new('RGB',(3120,1320),'#0e1014');I.paste(fg.convert('RGB'),(120,234))
    D=ImageDraw.Draw(I,'RGBA')
    for i in range(0,I.width,60):
        D.line((i,0,i,1320),(170,185,202,16 if i%300 else 26))
    for j in range(0,I.height,60):D.line((0,j,3120,j),(170,185,202,15 if j%300 else 30))
    brass='#e9bd81';white='#e5e1d7';dim='#9fa6ab'
    def word(x,y,t,size,col=white,anchor='lm',style='Arial Bold'):
        D.text((x,y),t,font=ImageFont.truetype(str(fontroot/(style+'.ttf')),size),fill=col,anchor=anchor)
    D.rectangle((78,75,3042,1245),outline='#6e5a44',width=2)
    for x in (78,3042):
        for y in (75,1245):
            D.line((x-18,y,x+18,y),brass,width=3);D.line((x,y-18,x,y+18),brass,width=3)
    word(150,168,'0'+str(idx),67,brass,style='DIN Alternate Bold')
    D.line((260,137,260,199),brass,width=3)
    word(310,169,label,67)
    word(2970,168,'V A L E    D O U R A D O     /     S I D E   E L E V A T I O N',27,dim,'rm')
    D.line((150,241,2970,241),'#584b3c',width=2)
    base=955
    D.line((185,base,2935,base),'#9d8160',width=2)
    ab=[]
    for z in axles:
        x=1560+round(z*2880/5.08)*(-1 if mirror else 1);ab.append(x)
        for t in range(884,1054,14):D.line((x,t,x,t+8),brass,width=2)
    D.line((min(ab),1032,max(ab),1032),brass,width=2)
    for direction,x in enumerate(sorted(ab)):
        sign=1 if not direction else -1
        D.polygon([(x,1032),(x+sign*27,1026),(x+sign*27,1038)],brass)
    word(150,1154,legend,38,dim)
    word(2970,1154,'W H E E L B A S E      /      %d  mm'%round(abs(axles[0]-axles[1])*1000),34,brass,'rm')
    I.save(H/'assets'/(k+'-print.webp'),'WEBP',quality=94)
plate('mp421','McLAREN     MP4-21','2006     /     FORMULA    1',True,1,[1.68-.32844,-1.48-.32844])
plate('x01','UNO     X-01','UNLIMITED     /     CONCEPT',False,2,[1.55-.2466,-1.49-.2466])
def guide(sign,level):
    bg='#101218';fg='#f5d099';ivory='#fff3dc'
    image=Image.new('RGB',(1800,666),bg);draw=ImageDraw.Draw(image)
    def label(x,y,s,h,font='DIN Alternate Bold',col=ivory,anch='lm'):
        draw.text((x,y),s,font=ImageFont.truetype(str(fontroot/(font+'.ttf')),h),fill=col,anchor=anch)
    draw.rectangle((24,24,1775,641),outline='#967954',width=4)
    x=232 if sign==1 else 1568
    for j,y in enumerate((419,350,281)):
        draw.line((x+sign*(122-j*93),y,x+sign*(29-j*93),y),fg,width=17)
        if j<2:draw.line((x+sign*(29-j*93),y+8,x+sign*(29-j*93),y-77),fg,width=17)
    p=x-sign*39
    draw.line((p+sign*99,200,p-sign*47,200,p-sign*47,346),ivory,width=14)
    draw.line((p+sign*88,335,p-sign*47,200),ivory,width=15)
    start=444 if sign>0 else 96
    label(start,321,'0'+str(level),384,col=fg)
    draw.line((start+367,211,start+367,453),'#9b8964',4)
    label(start+438,255,'HERITAGE' if level==2 else 'SEASON  26',146)
    label(start+445,422,'2 0 0 6    —    2 0 2 4' if level==2 else '2 0 2 6     /     F 1',53,'Arial Bold',fg)
    image.save(H/'assets'/('stairs'+str(level)+('R' if sign==1 else 'L')+'.webp'),'WEBP',quality=95)
for sign in (-1,1):
    for lev in [2,3]:guide(sign,lev)
panels=[]
for sign in [-1,1]:
    panels.append(dict(name='mp421-print' if sign<0 else 'x01-print',pos=[6.18*sign,2.37,.55],yaw=-90*sign,width=7.49,height=7.49*1320/3120))
    for lev,r,h in [(2,14.27,1.71),(3,21.71,3.07)]:
        a=radians(55)
        panels.append(dict(name='stairs'+str(lev)+('R' if sign==1 else 'L'),pos=[sign*(r*sin(a)-.715*cos(a)),h,-r*cos(a)-.715*sin(a)],yaw=-145*sign,width=2.50,height=.925))
(H/'src/panels.json').write_text(json.dumps(panels,indent=1))
