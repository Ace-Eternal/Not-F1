"""Fit a long-focus camera to measured chassis landmarks. Outputs in metres & image pixels."""
import sys,json,math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from PIL import Image
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'source/paint'))
from project import points
from survey import REF
photos={
 'Spielberg':('reference/austria.jpg',1100,[23,140,1060,545],1.02,.265,[
 (-.998,.335,-1.775,403,438,2),(-.978,.335,1.775,984,345,2),(.848,.67,-1.775,216,305,1),
 (-.9,.29,-2.30,320,457,1),(-.85,.11,-2.77,229,505,1),(.85,.27,-2.77,42,400,1),
 (0,1.15,.15,615,207,1.5),(0,1.08,.99,762,198,1),(-.47,.97,2.26,1007,219,1),
 (.47,.97,2.26,851,172,1),(0,.92,-.67,512,264,1),(-.46,.785,-.54,547,308,1),
 (0,.281,-2.71,155,438,1),(-.78,.55,-.7,617,331,1),(-.80,.13,-.68,565,449,1)]),
 'Silverstone':('livery/reference/AP-1UTM89KT91W11_hires_jpeg_24bit_rgb.jpg',1200,[448,141,1126,505],.36,.15,[
 (-.994,.335,-1.775,902,372,2),(-.992,.335,1.775,1087,304,2),(.85,.67,-1.775,540,330,1),
 (-.90,.29,-2.29,855,395,1),(.90,.29,-2.29,494,421,1),(0,.11,-2.936,664,457,1),
 (0,1.15,.15,791,186,1.5),(0,.95,.035,788,221,1.5),(-.47,.97,2.26,994,178,1),(.47,.97,2.26,840,189,1),
 (0,.92,-.67,766,250,1),(-.46,.785,-.54,848,265,1),(.46,.785,-.54,680,277,1),
 (0,.28,-2.71,654,427,1),(-.78,.55,-.7,939,278,1)]),
 'Wake':('livery/reference/'+REF['B'],820,[53,66,633,392],2.98,.05,[
 (-1,.335,1.775,147,276,1),(.797,.335,1.775,548,290,1),(-.995,.335,-1.775,84,271,1),(.99,.335,-1.775,482,272,.35),
 (0,.48,2.37,388,264,2),(0,.62,2.01,380,232,2),(-.47,.97,2.26,275,151,2),(.47,.97,2.26,495,154,2),
 (0,1.15,.15,340,105,2),(-.46,.785,-.54,235,180,1)]),
 'Port':('livery/reference/'+REF['L'],0,[160,920,2400,1550],1.56,.11,points['L']),
 'Starboard':('livery/reference/'+REF['R'],0,[250,190,2710,850],-1.49,.113,points['R'])}
out={}
for name,(file,base,box,yaw,tilt,markers) in photos.items():
    im=Image.open(root/file);fac=im.width/(base or im.width)
    box=[round(v*fac) for v in box]
    w,h=box[2]-box[0],box[3]-box[1]
    pts=np.array(markers);xy=pts[:,3:5]*fac-box[:2];wt=pts[:,5:6]
    def basis(v):
        a,b,c,dist,k,u,vv=v
        back=np.array([-math.sin(a)*math.cos(b),math.sin(b),-math.cos(a)*math.cos(b)])
        right=np.cross([0.,1.,0.],back);right/=np.linalg.norm(right)
        up=np.cross(back,right)
        r=right*math.cos(c)+up*math.sin(c);t=-right*math.sin(c)+up*math.cos(c)
        return np.stack([r,t,back])
    def project(v):
        a,b,c,dist,k,u,vv=v
        q=pts[:,:3]@basis(v).T
        return np.c_[u+q[:,0]*k/(1-q[:,2]/dist),vv-q[:,1]*k/(1-q[:,2]/dist)]
    initial=[yaw,tilt,0,42,w/(5.5*abs(math.sin(yaw))+2*abs(math.cos(yaw))),w*.5,h*.7]
    def residual(v):return ((project(v)-xy)*wt/fac).flatten()
    fit=least_squares(residual,initial,bounds=([yaw-.36,-.03,-.17,8,10,0,0],[yaw+.36,.6,.17,350,3000,w,h]),loss='soft_l1',f_scale=6)
    v=fit.x;B=basis(v);err=np.linalg.norm(project(v)-xy,axis=1)
    out[name]=dict(photo=file,crop=box,ratio=w/h,rotation=B.tolist(),eye=(B[2]*v[3]).tolist(),lens=36*v[4]*v[3]/w,sx=.5-v[5]/w,sy=(v[6]-h*.5)/w,medianPx=float(np.median(err)),maxPx=float(err.max()),width=w,landmarks=markers,scale=fac)
    print(name,v.round(3),np.round(err,1))
(root/'source/cameras.json').write_text(json.dumps(out,indent=2))
# The static garage launch image is a separate fit from the rainy track photographs.
if (root/'livery/artwork/cameras.json').is_file():
 from lenses import matrix,project,front
 q=np.array(json.loads((root/'livery/artwork/cameras.json').read_text())['F'])
 ref='livery/reference/'+REF['F'];sz=Image.open(root/ref).size
 x,y,r,b=1010,494,2744,1818;w=r-x;h=b-y
 p=np.array(front);d=np.linalg.norm(project(p[:,:3],q,sz)[:,:2]-p[:,3:5],axis=1)
 out['Launch']=dict(photo=ref,crop=[x,y,r,b],ratio=w/h,rotation=(matrix(q)*np.array([[1],[-1],[-1]])).tolist(),eye=q[3:6].tolist(),lens=36*q[6]/w,sx=.5-(sz[0]/2-x)/w,sy=(sz[1]/2-y-h*.5)/w,medianPx=float(np.median(d)),maxPx=float(d.max()),width=w,landmarks=front,scale=1)
 (root/'source/cameras.json').write_text(json.dumps(out,indent=2))
if (root/'livery/artwork/cameras.json').is_file():
 from lenses import oblique,raised
 for name,tag,marks in [('Garage','Q',oblique),('Crown','A',raised)]:
    q=np.array(json.loads((root/'livery/artwork/cameras.json').read_text())[tag])
    ref='livery/reference/'+REF[tag];sz=Image.open(root/ref).size
    w,h=sz
    p=np.array(marks);d=np.linalg.norm(project(p[:,:3],q,sz)[:,:2]-p[:,3:5],axis=1)
    out[name]=dict(photo=ref,crop=[0,0,w,h],ratio=w/h,rotation=(matrix(q)*np.array([[1],[-1],[-1]])).tolist(),eye=q[3:6].tolist(),lens=36*q[6]/w,sx=0,sy=0,medianPx=float(np.median(d)),maxPx=float(d.max()),width=w,landmarks=marks,scale=1)
 (root/'source/cameras.json').write_text(json.dumps(out,indent=2))
