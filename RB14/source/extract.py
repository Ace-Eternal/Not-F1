from audit import *
g=GLB(ROOT/'original/source/rb14.glb')
P=[];N=[];U=[];F=[];M=[];C=[]
n=0;l=0;report=[]
for i,f,a in g.primitives():
 p=a['POSITION'].copy();normal=a['NORMAL'].copy()
 p=-(p[:,[0,2,1]]+[.00723,0,.2526685]);p[:,2]*=3.55/3.55466
 normal=-normal[:,[0,2,1]]
 u=a['TEXCOORD_0']
 ids=np.zeros(len(f),dtype="i4")
 for j,idx in enumerate(islands(p,f,5)):ids[idx]=j
 for j in np.unique(ids):
    q=p[f[ids==j].flatten()]
    report.append('%4d %2d %6d '%(l+j,i,len(q)//3)+' '.join('%6.3f'%x for x in np.r_[q.min(0),q.max(0)]))
 P.append(p);N.append(normal);U.append(u);F.append(f.astype('i4')+n);M.append(np.full(len(f),i));C.append(ids+l)
 n+=len(p);l+=ids.max()+1
(ROOT/'work/islands.txt').write_text('\n'.join(report))
np.savez(ROOT/'work/body.npz',pos=np.vstack(P).astype('f'),normal=np.vstack(N),uv=np.vstack(U),faces=np.vstack(F),mat=np.concatenate(M),island=np.concatenate(C),names=np.array([m['name'] for m in g.j['materials']]))
print(n,len(np.vstack(F)),l)
