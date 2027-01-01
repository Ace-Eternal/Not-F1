"""Codex 2026-12-26 · 单一连续形变用于蒙皮、内衬与所有贴花。"""
def form(points):
    x,y,z=points.T
    u=np.abs(x)
    def g(a,b,c,dx,dy,dz):
        return np.exp(-((u-a)/dx)**2-((y-b)/dy)**2-((z-c)/dz)**2)
    # 上海侧向机位可见的上扬唇缘、凹谷、收腰和冷却肩线。
    lip=g(.544,-.304,.631,.166,.188,.097)
    scoop=g(.428,.225,.361,.182,.52,.139)
    shoulder=g(.61,.264,.60,.148,.50,.108)
    waist=g(.452,1.016,.385,.2,.302,.158)
    exit=g(.294,.906,.726,.113,.405,.152)
    spine=g(.107,.952,.84,.095,.48,.146)
    nose=g(.079,-2.576,.318,.122,.238,.102)
    body_x=.0035*lip-.019*scoop+.005*shoulder-.014*waist-.009*exit+.003*spine-.002*nose
    body_z=.009*lip+.006*scoop+.004*shoulder+.004*waist-.008*exit+.005*spine-.006*nose
    return points+np.stack((np.tanh(x*32)*body_x,.004*exit-.006*lip,body_z),axis=1)
if key=='body' and i in (0,1,2,3,4,6,7,8,9,10,17):
    eps=.00001
    jac=np.stack([(form(pts+e)-form(pts-e))/(2*eps) for e in np.eye(3)*eps],axis=1)
    pts=form(pts)
    norm=np.linalg.solve(jac,norm[:,:,None])[:,:,0]
    norm/=np.maximum(1e-8,np.linalg.norm(norm,axis=1,keepdims=True))
    if i in (4,10):pts+=norm*.00015
if key=='front_linkage' and i==3:
    # 保持弧形接片的下安装面与修形后的主翼一致，薄边伸入安装面 0.15 毫米。
    arm=(np.abs(pts[:,0])<.004)&(pts[:,1]<-2.35)
    foot=np.clip((.203-pts[arm,2])/.016,0,1)
    pts[arm]+=(form(pts[arm])-pts[arm]-[0,0,.00015])*foot[:,None]
