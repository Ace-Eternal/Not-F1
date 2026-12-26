import cv2 as c, numpy as n,sys,glob
files=sorted(glob.glob('NOT-F1/rough/'+sys.argv[1]+'*.jpg'))[::int(sys.argv[2])]
a=[]
for f in files:
 im=c.resize(c.imread(f),(246,103));c.putText(im,f[-8:-4],(2,15),0,.4,(0,230,255));a.append(im)
while len(a)%4:a.append(a[-1])
c.imwrite('/tmp/check.jpg',n.vstack([n.hstack(a[i:i+4]) for i in range(0,len(a),4)]))
