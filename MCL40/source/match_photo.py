"""2026-12-26 · Codex。根据车轮、翼尖、鼻锥和摄像架在上海站三张照片内的投影拟合透视机位。"""
from pathlib import Path
import json
import numpy as np
root=Path(__file__).resolve().parents[1]
dims=json.loads((root/'checks/wheels.json').read_text())
f,r=dims['front'],dims['rear']
# 原件几何基准为抬升后轮胎接地的位置。手工读片的坐标基于标注宽度。
LANDMARKS={
    'FL':(-f['x']-.132,f['y']+.009,f['z']),'RL':(-r['x']-.136,r['y'],r['z']),
    'FL.top':(-.78,.707,f['z']),'RL.top':(-.736,.708,r['z']),
    'FR.top':(.776,.707,f['z']),'RR.top':(.736,.708,r['z']),
    'FL.base':(-.78,0,f['z']),'RL.base':(-.74,0,r['z']),'RR.base':(.74,0,r['z']),
    'RL.side':(-.943,.354,r['z']),'RR.side':(.943,.354,r['z']),
    'nose':(0,.296,-2.964),'nose.orange':(0,.455,-2.715),
    'pitot':(0,.839,-1.817),'cam':(0,1.15,.155),
    'mirrorL':(-.58,.791,-.7),'mirrorR':(.58,.791,-.7),
    'mirrorL.tip':(-.676,.798,-.621),'mirrorR.tip':(.676,.798,-.621),
    'inlet':(0,.974,.087),
    'rear.near':(-.574,.949,1.781),'rear.far':(.574,.949,1.781),
    'rear.end':(-.574,.956,2.344),'rear.last':(.574,.956,2.344),
    'rear.topL':(-.574,.979,2.237),'rear.topR':(.574,.979,2.237),
    'front.far':(.899,.201,-2.588),'front.near':(-.899,.201,-2.588),
    'endplate':(-.669,.306,-2.672),'endplate.top':(-.634,.463,-2.265),
    'spine':(0,1.048,1.859),'rain':(0,.396,2.295),'exhaust':(0,.534,1.993),
    'floor':(-.874,.145,.718),'plane':(0,.189,-2.914)}
# 误差尺度取决于视线遮挡、拖影、接地点和零件边缘的清晰程度。
CAMERAS={
'PhotoFP1':(1100,1100*1918/3409,[.027,.368,-.008,46,170.,550,311,-.04],{
    'FL':(316,372,1.3),'RL':(870,380,1.3),'FL.top':(310,303,6),'RL.top':(863,305,6),
    'FR.top':(312,201,6),'RR.top':(854,210,7),
    'FL.base':(312,429,5),'RL.base':(861,436,5),
    'nose':(94,334,2.5),'nose.orange':(135,306,4),'pitot':(286,248,4),
    'cam':(625,202,2.9),'mirrorL':(478,294,4),'mirrorR':(476,218,4),
    'inlet':(606,225,6),'rear.near':(896,269,3),'rear.far':(885,195,3),
    'rear.end':(998,269,3),'rear.last':(984,195,3),
    'endplate':(142,378,4),'endplate.top':(206,350,4),'plane':(104,353,6)}),
'PhotoQ':(1100,1100*2374/4220,[.685,.15,.012,22,204.,555,308,-.04],{
    'FL':(424,359,1.4),'RL':(954,315,1.4),'FL.top':(406,279,7),'RL.top':(925,235,7),
    'FR.top':(205,228,6),'FL.base':(411,435,6),'RL.base':(933,384,6),
    'nose':(74,377,2.6),'nose.orange':(121,340,4),'pitot':(288,242,3.5),
    'cam':(614,152,3),'mirrorL':(549,258,4),'mirrorR':(398,221,4),
    'inlet':(595,187,4),'rear.near':(943,185,4),'rear.far':(784,152,4),
    'rear.end':(1030,177,3),'rear.last':(876,144,4),
    'endplate':(210,394,5),'endplate.top':(281,353,6),
    'front.far':(26,359,3.5),'plane':(83,398,4)}),
'PhotoRear':(815,543,[-np.pi/2,.036,.0,33,242.,398,314,-.04],{
    'RL.side':(169,368,2),'RR.side':(627,367,2),'RL.top':(221,280,3),'RR.top':(579,280,3),
    'RL.base':(216,450,3),'RR.base':(575,450,3),'cam':(399,181,2.5),'rain':(398,354,2.5),
    'mirrorL.tip':(243,271,4),'mirrorR.tip':(555,271,4),'rear.topL':(258,214,2),'rear.topR':(537,214,2),
    'exhaust':(398,318,3)})}
target=np.array([0,.5,-.25])
def basis(params):
    az,el,roll,reach,scale,cx,cy,drop=params
    v=np.array([np.cos(el)*np.cos(az),-np.sin(el),np.cos(el)*np.sin(az)])
    h=np.array([-np.sin(az),0.,np.cos(az)])
    up=np.cross(h,v)
    horiz=h*np.cos(roll)+up*np.sin(roll)
    vert=up*np.cos(roll)-h*np.sin(roll)
    return target-reach*v, np.stack([horiz,-vert,v])
def project(params,xyz):
    eye,b=basis(params)
    p=(xyz-eye)@b.T
    return params[3]*params[4]*p[:,:2]/p[:,2:]+params[5:7]
def fit_camera(name):
    from scipy.optimize import least_squares
    w,h,start,obs=CAMERAS[name]
    raw=np.array([LANDMARKS[x] for x in obs])
    moving=np.array([int(k[:2] not in ('FL','RL','FR','RR')) for k in obs])
    marks=np.array(list(obs.values()))
    def project_points(t,delta=None):
        p=raw.copy()
        p[:,1]+=moving*(t[7] if delta is None else delta)
        return project(t,p)
    def evaluate(t):
        resid=project_points(t)-marks[:,:2]
        priors=[(1/t[3]-1/start[3])/.032,(t[7]+.041)/.026]
        if name=='PhotoRear':priors.append((t[0]-start[0])/.006)
        return np.r_[(resid/marks[:,2:]).ravel(),priors]
    initial=np.array(start)
    sol=least_squares(evaluate,initial,loss='soft_l1',x_scale='jac',bounds=(
        initial+np.array([-.17,.001-initial[1],-.16,10-initial[3],-55,-250,-180,-.052]),
        initial+np.array([.17,.14,.16,180-initial[3],55,250,180,.065])))
    fit=sol.x
    az,el,roll,reach,scale,cx,cy,drop=fit
    eye,b=basis(fit)
    cfg=dict(eye=eye.tolist(),aim=target.tolist(),mm=36*scale*reach/w,ratio=w/h,
             roll=roll,shift_x=(w*.5-cx)/w,shift_y=(cy-h*.5)/w)
    def residual(d):
        offsets=project_points(fit,d)-marks[:,:2]
        return dict(rms=float(np.sqrt(np.mean((offsets**2).sum(1)))),
                    diff={k:v for k,v in zip(obs,offsets.round(2).tolist())})
    result=dict(width=w,height=h,fit=fit.tolist(),anchors=obs,baseline=residual(0),
                chosen=residual(0 if name=='PhotoRear' else -.050),
                projected=residual(None))
    print(name,'yaw/el/roll',np.round(np.degrees(fit[:3]),2),'R/F',round(reach,2),round(cfg['mm'],2),
          'scale',round(scale,2),'shift',round(1000*drop,2),'rms',round(result['baseline']['rms'],2),'->',round(result['projected']['rms'],2))
    return cfg,result
if __name__=='__main__':
    cameras={};reports={}
    for name in CAMERAS:
        cameras[name],reports[name]=fit_camera(name)
    (root/'checks/photo-cameras.json').write_text(json.dumps(cameras,indent=2))
    (root/'checks/photo-registration.json').write_text(json.dumps(reports,indent=2))
