"""2026-12-26 · Codex。MCL40 四色漆和网纹，输入 UV 与原始底色独立保留。"""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
ROOT=Path(__file__).resolve().parents[1]
TEX=ROOT/'textures'
def palette():
    # 保留原四分区边缘遮罩与下侧白色圆形标记，按胶片样张校准固有色。
    img=np.asarray(Image.open(TEX/'Source01.png').convert('RGB')).copy()
    p=img.astype(int)
    for seed,dest in [((35,34),(255,119,3)),((451,81),(17,19,24)),((424,372),(0,86,105)),((48,281),(29,29,58))]:
        x,y=seed
        m=np.max(np.abs(p-p[y,x]),axis=2)<=4
        img[m]=dest
    Image.fromarray(img).save(TEX/'Papaya.png')
def badge_mask(bounds, paths, size):
    # 先按图样局部坐标求三次曲线，再按两条 UV 切线的实测长度分别缩放。
    # 轮廓中的二元组是直段终点，六元组依次是两个控制点和曲段终点。
    x0,y0,x1,y1=bounds
    scale=6
    mask=Image.new('L',((x1-x0)*scale,(y1-y0)*scale))
    draw=ImageDraw.Draw(mask)
    t=np.linspace(0.,1.,33)[1:,None]
    for color,segments in paths:
        points=[segments[0]]
        for segment in segments[1:]:
            if len(segment)==2:
                points.append(segment)
                continue
            start=np.asarray(points[-1])
            b,c,end=np.array(segment).reshape(3,2)
            points.extend((1-t)**3*start+3*t*(1-t)**2*b+3*t**2*(1-t)*c+t**3*end)
        xy=np.rint((np.asarray(points)-[x0,y0])*scale).astype(int)
        draw.polygon([tuple(v) for v in xy.tolist()],fill=color)
    return mask.resize(size,Image.Resampling.LANCZOS)


def club_badge(size):
    # 上海一练侧箱的图形为中竖、内外两组对称弧带。车身和 Halo 共用几何轮廓。
    # 参照 https://www.clubavolta.com/terms-of-use 的横排字标重建字腔和弧形收笔。
    paths=[]
    def fill(*points):
        paths.append((255,points))
    def counter(*points):
        paths.append((0,points))
    for side in (-1,1):
        def arc(*points):
            fill(*(tuple(145.6+side*a if i%2==0 else a for i,a in enumerate(p)) for p in points))
        arc((68,51),(102,76,102,127,68,152),(40,152),(79,132,79,71,40,51))
        arc((36.5,51),(58.8,74,58.8,129,36.5,152),(14,152),(38.2,130,38.2,73,14,51))
    fill((134.2,51),(157,51),(157,152),(134.2,152))
    # Club 的 C 右侧有斜切口，l 下沿向右收，b 与 u 保留同一基线。
    fill((357.4,86.6),(354,66,337,51,313,51),(282,51,263,72,263,102),
         (263,133,282,153.4,313,153.4),(339,153.4,355,138,359,113.5),
         (339.9,115.2),(338.4,128.3,328,137.3,313,137.3),
         (294.3,137.3,282.2,124.2,282.2,102),(282.2,80,294,67.2,313,67.2),
         (326.4,67.2,334.6,74.6,337.8,88.5))
    fill((368,51),(385.3,51),(385.3,122),(385.3,134.7,387,143.4,391.8,152),
         (373.8,152),(369.3,143.5,368,135.4,368,122))
    fill((399.4,80),(416.8,80),(416.8,122.3),(416.8,133,421.7,137.9,431,137.9),
         (440.8,137.9,448.4,130.2,448.4,118.5),(448.4,80),(465.9,80),(465.9,133),
         (465.9,141.3,466.6,147.3,469,152),(451.7,152),(449.8,148.4,448.9,144.6,448.9,140.8),
         (444.4,148.7,436.4,153.3,424.9,153.3),(409.1,153.3,399.4,142.5,399.4,126.8))
    fill((480.9,51),(498.3,51),(498.3,88.7),(503,82.4,510.5,79,518.8,79),
         (540.5,79,553.2,95.6,553.2,116.2),(553.2,137,539.6,153.3,518,153.3),
         (509,153.3,501.8,149.5,497.8,143.2),(497.5,146,496.9,149.1,495.8,152),
         (477,152),(480.5,145.2,480.9,139,480.9,131))
    def bowl(x,rx,ry,color):
        y=116.2
        f=.574
        color((x-rx,y),(x-rx,y-f*ry,x-f*rx,y-ry,x,y-ry),
              (x+f*rx,y-ry,x+rx,y-f*ry,x+rx,y),(x+rx,y+f*ry,x+f*rx,y+ry,x,y+ry),
              (x-f*rx,y+ry,x-rx,y+f*ry,x-rx,y))
    bowl(516.2,19.2,22.1,counter)
    # A 的两脚沿曲线外张，t 的横画下弯。字母按实拍横排紧密排列。
    fill((552.8,152),(560,123,577,78,591.8,51),(609.5,51),
         (623.5,77.5,640,119.6,648.6,152),(629.5,152),(623.4,128.8),(578.3,128.8),(571.7,152))
    counter((583,114.2),(587,102.8,594.5,84.3,600.6,71.3),
            (607.8,85,614.5,102.7,618.5,114.2))
    fill((636.6,81),(654.7,81),(661.4,96.7,666.2,113,670.3,129.8),
         (674.5,112.7,680.2,96.5,686.6,81),(704.6,81),
         (696.4,98.6,685.9,129,679.3,152),(661.6,152),(655.2,129.1,644.3,97.9,636.6,81))
    bowl(739.7,36.2,36.6,fill)
    bowl(739.7,18.7,21.8,counter)
    fill((784,51),(801.1,51),(801.1,152),(784,152))
    fill((820,60),(837.3,60),(837.3,82),(843.8,82,849,81.8,853.7,81),
         (853.7,94.5),(848.3,95.2,843.7,95.6,837.3,95.5),(837.3,126.7),
         (837.3,136.1,842.7,140.4,853.6,137),(853.6,151.8),
         (832.8,156.8,820,147.6,820,129.9),(820,95.4),(815.5,95.3,811,95,807.9,94.6),
         (807.9,81),(811.5,81.6,815.4,81.9,820,82))
    fill((860.8,107.1),(861.9,89.4,873.8,79.7,891.8,79.7),
         (911.8,79.7,922.5,89.5,922.5,105.5),(922.5,131.6),
         (922.5,137.5,924.5,139.2,929.2,137.7),(929.2,151.7),
         (917.6,155.5,909.7,151.4,907.9,142.8),(903.5,149.7,895,153.1,883.7,153.1),
         (869.7,153.1,860.4,145,860.4,132.4),(860.4,119.4,869,112.1,884,110.3),
         (900.4,108.4,905.2,108.8,905.2,103.3),(905.2,97.3,900,93.4,892,93.4),
         (883.6,93.4,878.9,97.1,877.3,105.2))
    counter((905.6,119),(896.8,122.6,878,119.2,878,131.4),
            (878,137.1,882.7,140,889.2,140),(899.1,140,905.6,133.3,905.6,123.6))
    return badge_mask((51,50,930,154),paths,size)


def leaping_cat():
    # 取车队伙伴页的跃姿与负形作对照。头部朝左，高位尾梢和后足落点不能截断。
    # https://www.mclaren.com/racing/partners/puma/
    body=[(2,17),(1.3,15.4,4,13.7,5.3,12.3),(6.1,11.3,6,9.1,7.5,8.5),
          (10,7.2),(12.6,4.6,12.7,1.1,14.7,1.2),(17.3,3.6),(19.5,1.1),
          (22,1.2,22,4.6,23.8,6.3),(36.1,5.9,48.6,14.1,62,25.1),
          (74.1,35.3,87.3,45.9,98.7,46.3),(112,47.3,116.7,36,121.3,25.2),
          (125.6,14.3,131.9,4.6,141.6,1.1),(146.8,-1,150.8,1.8,148.4,7.6),
          (146.5,13.4,137.4,14.1,131.2,20.5),(124.3,27.3,122.7,33.1,119.7,40.2),
          (117.7,46,114.9,50.4,110.2,53.5),(116.5,60,115.4,72.5,116.4,83.6),
          (117.1,90.4,124.4,89.9,125.7,98),(126.1,101.2,129.3,104.1,127.2,108.3),
          (126.2,110.6,128.2,114.1,126,116.7),(120.5,118.1,116.3,111.4,116.2,103.7),
          (116.6,98.7,115.9,98,111.2,94.1),(102.3,86.1,98.8,79.9,94.5,70.1),
          (90.8,61.5,86.6,57.4,77.2,56.6),(62.5,55.5,53.9,53.6,44.1,43.7),
          (40.9,40.4,39.4,38.8,35.9,41.2),(29.7,45.8,24.2,43.6,17.5,40.8),
          (12.8,38.5,8.7,35.8,9.3,41.1),(8.1,43.6,1.6,41.6,.6,39.9),
          (-1.8,33.3,5.6,28.8,13.1,29.3),(16.2,29.6,21.9,29.1,19.3,26.4),
          (15.9,22.6,13.4,24.4,10.1,24.9),(7.6,25.3,7.3,21,4.9,20.4),(2.5,19.1)]
    return badge_mask((-1,0,150,118),[(255,body)],(265,212))


def team_marks():
    # 车身两切向尺寸为 0.248、0.344 mm/px，Halo 中部与侧边约为 0.089、0.083 mm/px。
    for name,size,at,mask,ink in (
        ('ShanghaiSide',(2048,1024),(437,473),club_badge((1156,98)),(22,19,21)),
        ('HaloClub',(2048,272),(350,57),club_badge((1348,160)),(242,242,244)),
        ('HaloCat',(2048,288),(891,38),leaping_cat(),(242,242,244))):
        image=Image.new('RGBA',size,ink+(0,))
        alpha=Image.new('L',size)
        alpha.paste(mask,at)
        image.putalpha(alpha)
        image.save(TEX/(name+'.png'))

def lettering():
    # 采用独立图集，避免改写原号牌中背面的 NORRIS 和旗帜。
    n=2048
    image=Image.new('RGBA',(n,n),(21,21,26,0))
    d=ImageDraw.Draw(image)
    # 俯拍中车身轴线通过竖笔内缘，字高 223，笔宽约为字高的 14%。
    d.polygon([(4*x,4*y) for x,y in [(176,276),(227,220),(272,220),
              (272,443),(241,443),(241,249),(176,312)]],fill=(16,16,22,255))
    image.save(TEX/'LN1.png')
    # 以橙区宽度和底板纵轴为基准重新排上海站字标。
    def textpatch(text,face,ink):
        font=ImageFont.truetype('C:/Windows/Fonts/'+face,384)
        x,y,X,Y=font.getbbox(text)
        im=Image.new('RGBA',(X-x+8,Y-y+8),ink+(0,))
        ImageDraw.Draw(im).text((4-x,4-y),text,font=font,fill=ink+(255,))
        mat=Image.new('RGBA',(2048,1024),ink+(0,))
        line=im.resize((1580,340),Image.Resampling.LANCZOS)
        mat.alpha_composite(line,(232,341))
        return mat
    team_marks()
    textpatch('JACK DANIEL’S','georgiab.ttf',(238,236,234)).save(TEX/'ShanghaiNose.png')
    # 新图层采用作者同一图集内的字形。保留直通 Alpha，防止滤色边缘发黑。
    raw=Image.open(TEX/'Source04.png').getchannel('A')
    def from_plate(box):
        return raw.crop(tuple(round(a*raw.width/1350) for a in box))
    def monochrome(mask,ink):
        image=Image.new('RGBA',mask.size,(*ink,0))
        image.putalpha(mask)
        return image
    # 上海两张车照里 ARROW 在前翼端板内侧。复用标志原本在鼻侧的字形。
    stamp=from_plate((905,711,1150,769))
    stamp=stamp.crop(stamp.getbbox())
    plate=Image.new('L',(1536,512))
    plate.paste(stamp.resize((804,130),Image.Resampling.LANCZOS),(366,191))
    monochrome(plate,(224,224,222)).save(TEX/'ShanghaiArrow.png')
    # 一练俯角可读出整幅横排，同一个字标跨过中线。单独保留脊线两侧的 DELL 堆叠版。
    plate=Image.new('L',(2048,384))
    for box,size,pos in [((617,275,813,345),(519,158),(386,113)),
                         ((617,232,813,274),(918,151),(934,122))]:
        stamp=from_plate(box).transpose(Image.Transpose.ROTATE_180)
        stamp=stamp.crop(stamp.getbbox())
        plate.paste(stamp.resize(size,Image.Resampling.LANCZOS),pos)
    monochrome(plate,(25,22,22)).save(TEX/'ShanghaiWing.png')
    allwyn=monochrome(from_plate((229,1175,378,1235)),(18,18,24))
    strip=Image.new('RGBA',(672,240),(18,18,24,0))
    strip.paste(allwyn,((672-allwyn.width)//2,22))
    strip.save(TEX/'ShanghaiAllwyn.png')
    # 保留授权贴图内的原圆、相交区和前景色。透明边覆盖两圈外的曲面三角形。
    art=Image.open(TEX/'Source04.png').convert('RGBA')
    tile=art.crop(tuple(round(v*art.width/1350) for v in (943,976,1155,1110)))
    canvas=Image.new('RGBA',(1350,780),(0,0,0,0))
    canvas.paste(tile.resize((636,402),Image.Resampling.LANCZOS),(357,189))
    canvas.save(TEX/'ShanghaiCard.png')
    white=(242,242,244)
    work=from_plate((666,369,848,474)).rotate(180)
    mask=Image.new('L',(2048,288))
    mask.paste(work.resize((420,233),Image.Resampling.LANCZOS),(832,27))
    monochrome(mask,white).save(TEX/'HaloWork.png')

def lacquer():
    # 同一颜色在整车上连续不变。只给切线法线和粗糙度加入微弱、可平铺的漆膜起伏。
    rng=np.random.default_rng(1040)
    def field(size):
        v=gaussian_filter(rng.normal(size=(512,512)),size,mode='wrap')
        return v/v.std()
    height=field(2.1)+.173*field(.75)+1.62*field(6.85)+1.59*field(25.)
    def slope(i):return .082*(np.roll(height,1,i)-np.roll(height,-1,i))
    n=np.stack((slope(1),-slope(0),np.ones_like(height)),axis=-1)
    n/=np.linalg.norm(n,axis=-1,keepdims=True)
    r=.395+.008*field(2.7)+.011*field(.67)+.003*field(18.)
    for key,val in [('Lacquer_N',(n+1.)*.5),('Lacquer_R',r)]:
        Image.fromarray(np.clip(np.rint(val*255.),0,255).astype('uint8')).save(TEX/(key+'.png'))
if __name__=='__main__':
    palette()
    lettering()
    lacquer()
