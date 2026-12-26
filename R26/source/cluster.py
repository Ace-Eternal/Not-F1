"""Show mode for the wheel. This is a static instrument test pattern."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
import math,os
root=Path(__file__).resolve().parents[1]
f=Path(os.getenv('R26_FONTS','/System/Library/Fonts/Supplemental'))
W,H=1696,968
ink='#070b10';white='#f1fbff';grey='#96a3b0';mint='#36ffad';red='#ff4821';cyan='#46cbff';yellow='#ffcc21'
@lru_cache(None)
def face(size,font):return ImageFont.truetype(str(f/(font+'.ttf')),size)
for race in (True,False):
    im=Image.new('RGB',(W,H),ink)
    d=ImageDraw.Draw(im)
    def txt(x,y,s,size,color=white,anchor='mm',font='Arial Bold'):
        d.text((x,y),str(s),color,font=face(size,font),anchor=anchor)
    def rect(x,y,w,h,fill,r=0):d.rounded_rectangle((x,y,x+w,y+h),r,fill)
    def dim(x,y,w,h):rect(x,y,w,h,'#283039')
    rect(0,0,W,128,'#d12208')
    txt(56,65,'R26',84,white,'lm','Arial Black')
    txt(315,69,'PIT',63,white,'lm')
    txt(838,67,'N E U T R A L',61)
    txt(W-57,67,'27   HUL' if race else 'SHOW',68,white,'rm')
    for start in (43,1164):
        rect(start,174,485,253,'#151c23',18)
        rect(start,445,485,246,'#151c23',18)
    for i,(k,v,c,u) in enumerate([('SOC','94',mint,'%'),('WATER','84',white,'°C'),('OIL','91',white,'°C'),('BIAS','56.5',cyan,'%')]):
        x=(43,43,1164,1164)[i];y=(174,445)[i%2]
        txt(x+23,y+47,k,48,grey,'lm')
        txt(x+27,y+150,v,138,c,'lm','DIN Alternate Bold')
        txt(x+451,y+138,u,61,grey,'rm')
        rect(x+25,y+221,432,5,'#3c4855')
        rect(x+25,y+221,round(432*float(v)*.01),5,c)
    txt(848,357,'N',405,mint)
    txt(850,588,'0',145)
    txt(850,680,'KM/H',44,grey)
    dim(42,736,W-84,4)
    for j,(a,b,c) in enumerate([('MAP','P1',white),('STRAT','03',yellow),('AERO','COR',white),('ERS','ON',mint)]):
        x=245+402*j
        txt(x,797,a,44,grey)
        txt(x,882,b,78,c)
        if j:dim(x-200,773,4,149)
    im.save(root/'textures'/('Dashboard27.png' if race else 'Dashboard.png'))
