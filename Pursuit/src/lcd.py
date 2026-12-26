from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
D=Path(__file__).resolve().parents[1]
out=Image.new('RGB',(1024,512*18),(4,14,20))
d=ImageDraw.Draw(out)
for i in range(18):
 y=i*512
 def label(x,h,t,size=52,c=(162,234,219)):
  font=ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf',size)
  d.text((x,y+h),t,font=font,anchor='mm',fill=c)
 d.rounded_rectangle((14,y+12,1010,y+104),radius=10,fill=(4,57,63))
 rpm=10342+i*135-(1680 if i>=11 else 0)
 for x,t in [(154,'STRAT   7'),(512,'%03d   KM/H'%(203+round(i*2.16))),(858,str(rpm))]:
  label(x,56,t,59,(227,250,244))
 label(508,283,'5' if i<11 else '6',377,(252,254,255))
 for row,t in enumerate(['BB    55.8','LAP    01','SOC   98']):label(179,180+row*115,t,62)
 for row,t in enumerate(['PIT   OFF','DRS  RDY' if i<12 else 'DRS   ON','ENG   1']):label(842,180+row*115,t,60,(255,191,73) if row!=1 else (52,255,157))
out.save(D/'assets/telemetry.png')
