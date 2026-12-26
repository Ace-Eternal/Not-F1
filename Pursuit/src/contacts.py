import sys
from preview import *
from PIL import Image, ImageDraw
cols=int(os.getenv('COLS',4));w=int(os.getenv('TILE',318));h=round(w*H/W)
shots=sys.argv[1:]
numbers=[int(n) for n in shots if n.isnumeric()]
items=[]
for name,(_,a,b) in cuts.items():
 if name in shots:items+=[(name,round(a+(b-a)*u)) for u in np.linspace(0,1,cols)]
 elif numbers:items+=[(name,n) for n in numbers if a<=n<=b]
 elif not shots:items.append((name,round((a+b)/2)))
items=[(n,f) for n,f in items if (D/'proxy'/f'{f:04}.jpg').exists()]
board=Image.new('RGB',(w*cols,(h+16)*((len(items)+cols-1)//cols)),(20,21,23))
draw=ImageDraw.Draw(board)
for i,(name,f) in enumerate(items):
 im=cv.imread(str(D/'proxy'/f'{f:04}.jpg'))
 out=develop(im,name,f)
 x=i%cols*w;y=i//cols*(h+16)
 board.paste(Image.fromarray(out[:,:,::-1]).resize((w,h),Image.Resampling.LANCZOS),(x,y))
 draw.text((x+5,y+h+1),name+' • '+str(f),fill=(224,224,224))
board.save(D/'review/proof.jpg',quality=95)
