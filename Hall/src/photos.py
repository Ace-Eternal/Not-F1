"""Convert Cycles masters into the on-disk exhibition photographs."""
from setup import *
import sys
from PIL import Image,ImageFilter
plates=H/'plates'
plates.mkdir(exist_ok=True)
def store(f,low=False):
    k=f.stem
    im=Image.open(f).convert('RGB')
    def write(frame,path,q):
        tmp=path.with_suffix('.tmp')
        frame.save(tmp,'WEBP',quality=q,method=5)
        tmp.replace(path)
    if not low:
        im=im.filter(ImageFilter.UnsharpMask(radius=1.18,percent=43,threshold=4))
    if k.endswith('_portrait'):
        thumb=im.copy();thumb.thumbnail((620,349),Image.Resampling.LANCZOS)
        write(thumb,plates/(k.split('_')[0]+'-small.webp'),89)
    write(im,plates/(k+'.webp'),95 if not low else 88)
    if k=='Hall':
        im.thumbnail((1920,1080),Image.Resampling.LANCZOS)
        im.save(H/'Gallery.jpg','JPEG',quality=95,subsampling=0,optimize=True)
if __name__=='__main__':
    for p in sys.argv[1:]:store(Path(p),bool(os.getenv('PROOF')))
