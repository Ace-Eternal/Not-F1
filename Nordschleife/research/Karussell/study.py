from detail import *
import csv
arc(135,315,29.5,31.8);arc(135,315,33,36.5)
rows=[]
for a in range(135,316,10):
 s=(theta-a)*np.pi/180*31
 region=(abs(s)<1.5)&(c==2)
 m=region&(r>=29.5)&(r<31.8)
 b,e=plane(m,r,s)
 rows.append([a,m.sum(),b,*[plane(m&(id==i),r,s)[0] for i in [51,52]],*e,plane(region&(r>=33)&(r<36.5),r,s)[0]])
with open('sections.csv','w') as f:
 w=csv.writer(f);w.writerow('azimuth_deg,n,concrete_deg,source51_deg,source52_deg,median_abs_m,p90_abs_m,asphalt_deg'.split(','));w.writerows(rows)
A=np.array(rows); print(np.round(np.percentile(A,[0,50,100],axis=0),3));print('delta',np.percentile(abs(A[:,3]-A[:,4]),[50,100]))
# Approximate outside rail corridor traced by eye in a polar scatter plot
g=(c==2)&(r>34)&(r<47)
sel=(c==20)&(theta>=135)&(theta<315)&(r>36)&(r<43)
D,I=cKDTree(np.c_[x[g],y[g]]).query(np.c_[x[sel],y[sel]])
H=z[sel]-z[g][I];T=theta[sel];R=r[sel]
prior=np.interp(T,np.arange(135,316,15),[37.6,38.1,38.7,39.3,39.7,40,40.4,40.8,40.9,40.9,40.7,40.7,40.7])
k=(abs(R-prior)<.6)&(H>.45)&(H<1.6)&(D<1)
dist=(T[k]-135)*40*np.pi/180
print('rail',len(dist),np.percentile(H[k],[10,50,90]),np.histogram(dist,np.arange(126))[0].astype(bool).sum(),np.diff(np.sort(dist)).max())
# approach edge, longitudinal slope removed
u,v=section(480,90,-122)
m=(abs(v)<4)&(u>-5)&(u<-2.5)&(c==2)
b=np.linalg.lstsq(np.c_[u[m],v[m],np.ones(m.sum())],z[m],rcond=None)[0]
dz=z-(u*b[0]+v*b[1]+b[2])
for i in np.arange(-2.6,-.6,.2):
 l=(abs(v)<4)&(u>=i)&(u<i+.2)&(c==2)
 print(round(i,2),np.round(np.percentile(dz[l],[10,50,90]),3))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager,FontProperties
from pathlib import Path
font='/System/Library/Fonts/Hiragino Sans GB.ttc'
if Path(font).exists():fontManager.addfont(font);plt.rcParams['font.family']=FontProperties(fname=font).get_name()
plt.rcParams.update({'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'font.size':11,'axes.titleweight':'bold','axes.titlelocation':'left'})
fig=plt.figure(figsize=(13,7.5),facecolor='white')
gs=fig.add_gridspec(2,2,left=.04,right=.975,top=.84,bottom=.12,wspace=.18,hspace=.52,width_ratios=[1.1,1])
ax=fig.add_subplot(gs[:,0]);p=fig.add_subplot(gs[0,1]);q=fig.add_subplot(gs[1,1])
fig.text(.048,.93,'KARUSSELL    /    北环大回旋弯实测',size=21,weight='bold')
fig.text(.05,.88,'2025 年航空激光点云     ·     19 组局部横断面     ·     以地面点拟合横向倾角',color='#47606b')
blue='#087c84';orange='#c34c17'
l=(c==2)&(r<48)
ax.scatter(x[l],-y[l],s=.6,c=intensity[l],cmap='Greys_r',vmin=600,vmax=2600,linewidths=0)
for lo,hi,col in [(29.5,31.8,blue),(33,36.5,'#689add')]:
 l=(theta>=135)&(theta<315)&(r>=lo)&(r<hi)&(c==2)
 ax.scatter(x[l],-y[l],s=2,color=col,linewidths=0)
ax.scatter(x[sel][k],-y[sel][k],s=5,color=orange,linewidths=0)
a=np.deg2rad(225);ax.plot(73.2+np.array([26,43])*np.cos(a),-74.6+np.array([26,43])*np.sin(a),color='black',lw=2)
ax.set(xlim=(25,121),ylim=(-123,-27),aspect='equal');ax.axis('off')
ax.set_title('地面反射强度与采样范围    /    橙色为疑似外护栏回波')
ax.plot([30,40],[-118,-118],c='black',lw=3);ax.text(30,-116,'10 m')
for j,col,name in [(2,blue,'混凝土槽'),(7,'#4378b7','外侧沥青')]:
 q.plot(A[:,0],A[:,j],'.-',color=col,label=name)
q.set(xlabel='局部方位角（度）',ylabel='横向倾角（度）',ylim=(3,21),xticks=[135,180,225,270,315]);q.legend(ncol=2,frameon=False,loc='center')
q.set_title('各截面的倾角    /    混凝土槽中位数 18.59°')
l=(abs(theta-225)<1.5)&(r>27)&(r<41)&(c==2)
p.scatter(r[l],z[l],s=5,color='#6a7881')
for lo,hi,col in [(29.5,31.8,blue),(33,36.5,'#689add')]:
 j=l&(r>=lo)&(r<hi);p.scatter(r[j],z[j],s=7,c=col)
j=k&(abs(T-225)<1.5);p.scatter(R[j],z[sel][j],s=9,color=orange)
p.set(xlabel='距局部圆心的水平距离（米）',ylabel='高程（米）');p.set_title('黑线处横断面    /    从弯内向弯外')
for b in [p,q]:b.grid(axis='y',alpha=.25)
fig.text(.05,.025,'© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]',size=9,color='#47606b')
fig.savefig('survey.png',dpi=160)
