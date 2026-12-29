"""Race endplate redraw from the original 4096 decal atlas and dark blue field."""
from PIL import Image
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
im=Image.open(root/'original/maps/25.png')
logo=im.crop((1744,3344,2289,3461))
plate=Image.new('RGB',(2048,1024),(16,20,39))
logo=logo.resize((1340,303),Image.Resampling.LANCZOS)
plate.paste(logo,(344,323),logo.getchannel('A'))
plate.save(root/'textures/Mobil.png')
for i in [4,25,26]:
    raw=Image.open(root/f'original/maps/{i:02d}.png')
    a=np.array(raw);r,g,b=[a[...,j] for j in range(3)]
    red=(r>112)&(g<90)&(b<110)
    blue=(r<48)&(g<48)&(b<55)
    if i==4:a[blue,:3]=np.clip(a[blue,:3].astype(float)*[.59,.86,1.31],0,255)
    a[red,:3]=np.clip(a[red,:3].astype(float)*[1.16,.63,.83]+[0,3,12],0,255)
    Image.fromarray(a).save(root/f'textures/Race{i}.png')
cat=im.crop((3442,589,3543,674)).resize((255,198),Image.Resampling.LANCZOS)
panel=Image.new('RGB',(384,1792),(15,19,36))
panel.paste((236,236,238),(72,106,327,304),cat.getchannel('A'))
panel.save(root/'textures/Fin.png')
