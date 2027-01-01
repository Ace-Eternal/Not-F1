"""2026-12-27 · Codex。用原织带灰度和经纬交织高度生成织物 PBR 与小块织标。"""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
folder=root/'textures'
n=768
source=np.array(Image.open(folder/'Source10.png').convert('L').resize((n,n)),dtype=float)
y,x=np.mgrid[:n,:n].astype(float)/n
seed=np.random.default_rng(401)
# 织带一幅重复长度为 52.6 mm。交替抬高经纬纱，窄沟处保留阴影，避免低采样下变成纯黑板。
phase=2*np.pi
u=66*x+.027*np.sin(phase*7*y)+.018*np.sin(phase*12*y)
v=44*y+.036*np.sin(phase*3*x)+.018*np.cos(phase*15*x)
warp=.5+.5*np.cos(phase*u)
weft=.5+.5*np.cos(phase*v)
over=.5+.5*np.sin(phase*(u+v)/2+.72)
ridge=(.38+.62*over)*warp+(.72-.46*over)*weft
ribs=np.sin(phase*x*11)+.43*np.cos(phase*x*22)
fibre=.075*np.cos(phase*u*3)+.052*seed.normal(size=(n,n))
h=1.19*ridge+.134*ribs+fibre
tone=np.clip(32+(source-source.mean())*.49+(h-h.mean())*21+ribs*2.1,13,56)
to_img=lambda a:Image.fromarray(np.clip(a,0,255).astype('uint8'))
to_img(np.stack([tone*.971,tone,tone*1.092],-1)).save(folder/'Belt.png')
ny,nx=np.gradient(h)
normal=np.stack([-nx*1.32,ny*1.32,np.ones_like(warp)],-1)
normal/=np.linalg.norm(normal,axis=2)[:,:,None]
to_img(normal*127+127).save(folder/'Belt_N.png')
to_img(np.repeat((179.-h*27)[:,:,None],3,axis=2)).save(folder/'Belt_R.png')
font=ImageFont.truetype('C:/Windows/Fonts/arialbi.ttf',288)
txt='sparco'
x,y,X,Y=font.getbbox(txt)
plate=Image.new('L',(X-x+18,Y-y+18))
ImageDraw.Draw(plate).text((9-x,9-y),txt,fill=252,font=font)
tab=Image.new('RGB',(1024,384),(24,25,30))
tab.paste((236,238,239),(84,64,940,321),plate.resize((856,257),Image.Resampling.LANCZOS))
pen=ImageDraw.Draw(tab)
for borders in [(18,18,1006,366),(25,25,999,359)]:
    pen.rounded_rectangle(borders,19,outline=(48,50,56),width=3)
tab.save(folder/'BeltTag.png')
