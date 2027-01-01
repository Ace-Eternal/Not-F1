# 2026-12-26 Codex，镜头及资产共用的坐标和尺寸。
from pathlib import Path
import json, math, os, sys, time
from math import sin,cos,pi,tan,atan2,radians,sqrt
D=Path(__file__).resolve().parent
R=D.parents[1]
catalog=json.loads((R/'Hall/src/collection.json').read_text(encoding='utf8'))
names=['UNO-X01','MP421','E20','W11','W14','RB20','W17','SF26','R26','R26-27','RB22','MAC26']
def library(n):
    if n=='E20':return R/'Garage/models/lotus_e20.glb'
    return R/('X01' if n=='UNO-X01' else n.split('-')[0])/(n+'.blend')
def rootname(n):
    return {'UNO-X01':'UNO X-01 Unlimited • 01','R26-27':'R26'}.get(n,n)
def clamp(t,a=0,b=1):return max(a,min(b,t))
def sm(t,a=0,b=1):
    q=clamp((t-a)/(b-a))
    return q*q*(3-2*q)
def mix(a,b,t):return a+(b-a)*t
def args():return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
fps=48

# 42 秒点火镜头。车辆原地通电，仪表以 16 Hz 刷新，换挡灯的驱动频率跟随摄影机。
def ignition(frame):
    f=clamp(frame,0,119)
    idx=int(f)//3
    t=idx*3
    rpm=1180*sm(t,30,39)+3230*sm(t,39,53)-630*sm(t,54,68)
    rpm+=sm(t,46,59)*(43*sin(.346*t)+21*sin(.099*t))
    rpm+=-230*sm(t,84,91)+335*sm(t,92,102)+1040*sm(t,103,124)
    sweep=15*sm(f,7,55)*(1-sm(f,65,84))
    return idx,round(rpm),'N' if t<87 else '1',sweep

def draw_lcd():
    # 沿用 W11 的字体比例、颜色和 Pursuit 的 UV 图集做法。只产出本片的仪表纹理。
    from PIL import Image,ImageDraw,ImageFont
    from functools import lru_cache
    sys.path.insert(0,str(R/'W11/source'))
    import paint
    @lru_cache(maxsize=4)
    def font(name,size=300):
        face='ariblk.ttf' if name=='Arial Black' else 'arialbd.ttf'
        return ImageFont.truetype(str(Path(os.environ['WINDIR'])/'Fonts'/face),size)
    paint.font=font
    nx,ny=8,5
    w,h=1024,528
    atlas=Image.new('RGB',(nx*w,ny*h),'#09101a')
    base=Image.new('RGB',(w,h),'#09101a')
    ImageDraw.Draw(base).rectangle((12,4,1012,94),fill='#0d373d')
    for txt,x,W in [('STRAT   7',88,137),('0',222,15),('KM/H',322,78)]:
        paint.label(base,txt,x*2,50,W*2,48,paint.SNOW,'Arial Bold',5)
    for j,(l,r) in enumerate([('BB  55.8','PIT  OFF'),('LAP   1','DRS  –'),('SOC 100','ENG  1')]):
        paint.label(base,l,182,170+j*120,252,62,paint.AQUA)
        paint.label(base,r,836,170+j*120,268,62,'#f4c944')
    plates={}
    for g in ('N','1'):
        plates[g]=base.copy()
        paint.label(plates[g],g,512,302,201 if g=='N' else 172,348,paint.SNOW,'Arial Black')
    for j in range(nx*ny):
        idx,rpm,gear,_=ignition(j*3)
        tile=plates[gear].copy()
        txt=str(rpm)
        paint.label(tile,txt,974-17*len(txt),50,33*len(txt),48,paint.SNOW,'Arial Bold',5)
        atlas.paste(tile,((idx%nx)*w,(idx//nx)*h))
    atlas.save(D/'models/starter.png',compress_level=3)
    print('W11',atlas.size,nx*ny,'格',flush=True)
if __name__=='__main__' and sys.argv[-1]=='lcd':draw_lcd()

