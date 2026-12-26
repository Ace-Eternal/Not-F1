from preview import *
(D/'edit').mkdir(exist_ok=True)
for name,(_,a,b) in cuts.items():
 for f in range(a,b+1):
  src=D/'proxy'/f'{f:04}.jpg'
  dst=D/'edit'/f'{f:04}.png'
  if not src.is_file() or (dst.is_file() and dst.stat().st_mtime>=max(src.stat().st_mtime,(D/'src/preview.py').stat().st_mtime)):continue
  raw=cv.imread(str(src))
  if raw is not None:
   assert cv.imwrite(str(dst),develop(raw,name,f),[cv.IMWRITE_PNG_COMPRESSION,2])
print('Edit frames',len(list((D/'edit').glob('*.png'))))
