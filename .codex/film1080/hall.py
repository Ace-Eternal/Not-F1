# 2026-12-26 Codex，结尾的升降轨道从主展位后移到三层展台全景。末帧直接结束。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cine import *
from bpy_extras.object_utils import world_to_camera_view
import numpy as np
def maps(limit):
    # 近景 X01 和展厅铭牌保留完整像素。后排车辆只在几百像素内显示，限制高分辨率贴图。
    near={t.image.name for ob in b.data.collections['CAR · x01'].all_objects if ob.type=='MESH'
          for mat in ob.data.materials if mat and mat.node_tree for t in mat.node_tree.nodes
          if t.type=='TEX_IMAGE' and t.image}
    used=0
    for im in list(b.data.images):
        if im.source!='FILE' or not im.users:continue
        w,h=im.size
        if min(w,h)<2:continue
        full=im.name in near or im.name.startswith(('stairs','x01-print','mp421-print'))
        scale=(4096 if full else limit)/max(w,h)
        if scale<1:im.scale(max(2,round(w*scale)),max(2,round(h*scale)))
        used+=im.size[0]*im.size[1]*(16 if im.is_float else 4)
    print('Hall textures',len(near),round(used/2**20,2),'MiB',flush=True)
def check(s,cam):
    b.context.view_layer.update()
    rect={}
    for c in b.data.collections:
        if not c.name.startswith('CAR · '):continue
        pts=[ob.matrix_world@V(p) for ob in c.all_objects if ob.type=='MESH' and not ob.hide_render for p in ob.bound_box]
        scr=[world_to_camera_view(s,cam,p) for p in pts]
        xmin,xmax=min(p.x for p in scr),max(p.x for p in scr)
        ymin,ymax=min(p.y for p in scr),max(p.y for p in scr)
        rect[c.name[6:]]=[round(xmin*1920),round((1-ymax)*804),round(xmax*1920),round((1-ymin)*804)]
    print('HALL',len(rect),rect,flush=True)
    assert len(rect)==12
    (D/'hall-framing.json').write_text(json.dumps(rect,ensure_ascii=False,indent=2),encoding='utf8')
def main():
    quality,lim,*frames=args()
    compare=quality=='compare'
    if compare:quality='light'
    meter=quality=='meter'
    if quality=='light' or meter:os.environ['W14_DEVICE']='CPU'
    b.ops.wm.open_mainfile(filepath=str(R/'Hall/Vale-Dourado.blend'),use_scripts=False,load_ui=False)
    s=b.context.scene
    cam=configure(s,'rush' if meter else quality,76,'OFF' if quality=='film' or meter else lim,6)
    if quality=='film' or meter:
        maps(int(lim))
        s.cycles.transmission_bounces=6
    if meter:
        s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE'
        s.cycles.denoising_use_gpu=False
        s.cycles.samples=28;s.cycles.adaptive_min_samples=8
    s.render.motion_blur_shutter=.44
    s.cycles.adaptive_threshold=.022
    if quality=='light':
        s.render.use_motion_blur=False;s.cycles.device='CPU'
        s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
        s.render.resolution_percentage=38;s.cycles.samples=6;s.cycles.adaptive_min_samples=4
        for im in list(b.data.images):
            if im.source!='FILE' or not im.users:continue
            w,h=im.size
            if min(w,h)<2:continue
            r=512/max(w,h)
            if r<1:im.scale(max(2,round(w*r)),max(2,round(h*r)))
        print('SMALL HALL',len(s.objects),len(b.data.images),flush=True)
    cover=b.data.objects['Optical canopy']
    points=np.array([(cover.matrix_world@v.co)[:] for v in cover.data.vertices])
    shapes={}
    for f in range(-2,386):
        t=f/fps
        # 前 6.5 秒带出全局，最后 1.5 秒只剩很轻的稳定器缓动。
        u=.977*(1-(1-clamp(t/6.62))**2.16)+.023*sm(t,4.4,7.98)
        # 最后退到入口内侧，地面 X-01 铭牌与上方展馆字标同时留出边距。
        eye=(.2*(1-u),3.45-4.58*u,1.14+1.28*u)
        target=(0,8.75+7*u,.78+.374*u)
        mm=7.5375/tan(radians(28+14.11*u)*.5)
        aim(cam,f,eye,target,mm,7.1+2.71*u,4.6+8.97*u)
        if 0<=f<384 and (meter or quality=='film'):
            p=(points-np.array(eye))@np.array(cam.rotation_quaternion.to_matrix())
            shapes[f]=hull(p,mm)
    if shapes:
        assert all(shapes.values())
        (D/'canopy-hall.json').write_text(json.dumps(shapes,separators=(',',':')),encoding='utf8')
    s.frame_set(383);check(s,cam)
    if compare:
        # 比较地面铭牌的可见范围，试机时越过入口两边的近柱。
        cam.data.clip_start=4.8
        options=[[-1.16,2.6,1.07,43.5],[-1.36,2.66,1.104,42.66],[-1.13,2.42,1.154,42],[-1.16,2.84,0.956,45.2],[-2.85,3.04,1.53,39.55],[-2.6,3.42,1.44,43],[-3.75,3.58,1.58,39.93],[-1.15,3.05,1.66,42.65]]
        for f,(y,z,aim_z,angle) in enumerate(options):
            aim(cam,f,(0,y,z),(0,15.75,aim_z),7.5375/tan(radians(angle)*.5),9.81,13.57)
        capture(s,'hallplate',range(len(options)),quality)
    elif quality!='check':capture(s,'hall',list(map(int,frames)) or range(384),'rush' if meter else quality)
main()
