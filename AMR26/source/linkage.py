"""Codex 2026-12-26 · 翼片支座和转向拉杆的端点位移，以原件安装点约束。"""
part.shape_key_add(name='Basis')
def add_target(label,values):
    target=part.shape_key_add(name=label,from_mix=False)
    target.data.foreach_set('co',np.asarray(values,dtype='f').ravel())
def soft_step(x):
    y=np.clip(x,0,1)
    return y*y*(3-2*y)
def swung(points,pivot,angle,axis):
    center=np.asarray(groups[pivot].location)
    return (points-center)@np.array(Matrix.Rotation(angle,3,axis)).T+center
if key=='suspension':
    for deg,label in [(17,'Left'),(-17,'Right')]:
        out=pts.copy()
        for side,sign in [('l',1),('r',-1)]:
            # 前推杆、叉臂、转向拉杆内端固定，外端随主销摆动。
            move=swung(pts,'steer_f'+side,math.radians(deg*(1+.0034*deg*sign)),'Z')
            weight=soft_step((pts[:,0]*sign-.235)/.35)*(pts[:,1]<0)
            out+=(move-pts)*weight[:,None]
        add_target(label,out)
else:
    x,y,z=pts.T
    if key=='front_linkage':
        move=swung(pts,'front_flap',-.15,'X')
        weight=np.where(abs(x)<.05,1-soft_step((z-.219)/.039),
            np.where(abs(x)<.3,soft_step((z-.194)/.025),soft_step((abs(x)-.491)/.035)))
        # 141 号弧形接片的前端固定在主翼，后端扣在襟翼中央的 116 号接头。
        center=(abs(x)<.004)&(y<-2.35)
        weight[center]=soft_step((y[center]+2.413)/.032)*soft_step((z[center]-.186)/.013)
    else:
        move=swung(pts,'drs_flap',-.25,'X')
        weight=1-soft_step((z-.969)/.046)
    add_target('Travel',pts+(move-pts)*weight[:,None])
