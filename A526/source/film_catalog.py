"""2026-12-27 · Codex。影集使用相对路径，直接打开本地 HTML 即可。"""
import base64, csv, json, os, re
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parent.parent
MEDIA=ROOT/'media'
POSTERS=MEDIA/'previews'
POSTERS.mkdir(exist_ok=True,parents=True)

INDEX={
    '整车':[
        ('Midnight','蓝粉光幕'),('Hero','左前全景'),('BlueHour','低机位 · 蓝调'),
        ('Oblique','右后高位'),('Aft','右后全景'),('Side','左侧正投影'),('Plan','俯视正投影'),
        ('Face','车头中线'),('Rear','正后方'),('Signal','尾灯与扩散器')],
    '车身':[
        ('10','加斯利 · 10 号'),('Emblem','鼻尖徽标'),('Blade','鼻锥与前翼'),
        ('Pod','侧箱进气口'),('Glass','Halo 曲面'),('Shoulder','座舱肩线')],
    '驾驶舱':[
        ('Cockpit','座舱全貌'),('Panel','方向盘正面'),('Console','仪表 · 模拟换挡'),
        ('Pilot','车手视角'),('Paddles','拨片与快拆'),('Dashboard','驾驶舱内侧'),
        ('SeatTop','俯看座舱'),('Harness','六点式安全带')],
    '机械':[
        ('Rim','轮胎与轮盖'),('CentreLock','中央锁母'),('Service','前制动组件'),
        ('Section','轮组分解'),('Pitlane','四轮移出 · 俯角'),('Tray','车底结构'),('FloorPlan','底视正投影'),
        ('Aero','尾翼 · 弯道位'),('XMode','尾翼 · 直道位'),
        ('Actuator','尾翼机构'),('Titanium','尾喉与雨灯'),('Diffuser','扩散器')],
    '主动翼对照':[
        ('FrontCorner','前翼 · 弯道位'),('FrontStraight','前翼 · 直道位'),
        ('RearCorner','后翼 · 弯道位'),('RearStraight','后翼 · 直道位')],
    '发布同机位':[
        ('Studio','冷光棚 · 左前'),('HeadOn','车库正前'),('Pink','粉雾 · 左前'),('Nose','鼻锥近景'),
        ('Wake','尾翼与排气'),('Crown','座舱肩部'),('Halo','Halo 与进气口'),
        ('Profile','正侧 · 厂房窗格'),('Ten','左后 · 10 号'),('Bow','俯视前翼'),
        ('Airfoil','尾翼上表面'),('Gantry','车库灯架'),('Collection','正面 · 机库门')],
    '竖屏':[
        ('Portrait','蓝调全车'),('Frontal','迎面'),('Axial','沿中轴俯视'),
        ('TenPortrait','后罩 · 10'),('Monocoque','单体壳内侧')]
}
MOVIES=[
    ('Launch','A526 · 10 号','从前翼到驾驶舱，22 个镜头呈现加斯利 10 号赛车。','Midnight',64,3840,2160),
    ('Orbit','环绕 360°','无字幕、无配乐。以固定角速度绕行一周，支持连续播放。','Hero',24,2560,1440),
    ('Vertical','竖屏 · 10 号','为手机单独设计的九个竖画幅机位。','Portrait',22,2160,3840)]
def spreads():
    # 延续原有双图版式，左右画面分开嵌入原始字节，离线时也能放大查看。
    titles={'Studio':'FRONT THREE-QUARTER','HeadOn':'HEAD ON','Pink':'PINK LIGHT',
            'Nose':'NOSE AND FRONT WING','Wake':'REAR WING AND EXHAUST','Crown':'COCKPIT EDGE',
            'Halo':'HALO AND AIR INTAKE','Profile':'SIDE PROFILE','Ten':'NO. 10   /   ENGINE COVER','Bow':'FRONT WING',
            'Airfoil':'REAR WING','Gantry':'LIGHTING GANTRY','Collection':'HANGAR DOORS'}
    folder=MEDIA/'comparisons'
    folder.mkdir(exist_ok=True)
    template=ROOT/'comparisons/Studio.svg'
    survey=ROOT/'source/cameras.json'
    if not template.exists() or not survey.exists():return
    cameras=json.loads(survey.read_text(encoding='utf8'))
    # 交给游戏相机或摄影软件时，位置、视线和上向量与工程的 GLB 坐标系一致。
    poses=MEDIA/'source/production/Studio.csv'
    poses.parent.mkdir(parents=True,exist_ok=True)
    with poses.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['场景','相机','画面','参考底片','焦距 mm','水平画幅 mm','宽高比',
                         '位置 X m','位置 Y m','位置 Z m','视线 X','视线 Y','视线 Z',
                         '上向量 X','上向量 Y','上向量 Z'])
        for i,(key,label) in enumerate(INDEX['发布同机位'],1):
            c=cameras[key]
            writer.writerow([f'{i:02d}',key,label,'reference/'+c['file']+'.jpg',round(c['lens'],6),
                             36,c['aspect'],*[round(v,9) for k in ('position','forward','up') for v in c[k]]])
    layout=None
    for i,(key,title) in enumerate(titles.items(),1):
        cam=cameras[key]
        photo=MEDIA/'photos'/(key+'.png')
        ref=ROOT/'reference'/(cam['file']+'.jpg')
        target=folder/(key+'.svg')
        if not ref.exists() or not photo.exists():continue
        if target.exists() and target.stat().st_mtime>=max(ref.stat().st_mtime,photo.stat().st_mtime):continue
        if layout is None:
            layout=re.sub(r'base64,[^"]+','base64,@IMAGE@',template.read_text(encoding='utf8'))
        with Image.open(photo) as frame:
            size=f'{frame.width} × {frame.height}'
        credit='FORMULA 1' if cam['file'].startswith('F1-') else 'ALPINE MEDIA'
        data=(layout.replace('FRONT THREE-QUARTER',title)
              .replace('2026-12-26','2026-12-27').replace('01 / 07',f'{i:02} / 13')
              .replace('FORMULA 1',credit).replace('37.6 mm',f"{cam['lens']:.1f} mm")
              .replace('STUDIO　·　3072 × 2048',key.upper()+'　·　'+size))
        if key in ('Collection','Gantry'):
            data=data.replace('INDEPENDENT 3D RECONSTRUCTION','A526 ONLY')
        if key=='Airfoil':
            data=data.replace('INDEPENDENT 3D RECONSTRUCTION','GASLY 10 ON BOTH SIDES')
        fill=data.split('@IMAGE@')
        tmp=target.with_suffix('.part')
        with tmp.open('wb') as f:
            for prefix,path in zip(fill,(ref,photo)):
                f.write(prefix.encode('utf8'))
                f.write(base64.b64encode(path.read_bytes()))
            f.write(fill[-1].encode('utf8'))
        os.replace(tmp,target)
        print('Pair',key,size)

def main():
    photos=[];videos=[]
    for group,entries in INDEX.items():
        for key,title in entries:
            image=MEDIA/'photos'/(key+'.png')
            if not image.exists():continue
            pv=POSTERS/(key+'.jpg')
            try:
                with Image.open(image) as source:
                    w,h=source.size
                    if not pv.exists() or image.stat().st_mtime>pv.stat().st_mtime:
                        size=2560 if key in ('Midnight','Hero','Portrait') else 1440
                        source.thumbnail((size,size),Image.Resampling.LANCZOS)
                        source.convert('RGB').save(pv,quality=92,subsampling=0,progressive=True)
            except OSError:
                # 正在由 Blender 保存的帧留至下一次更新加入影集。
                continue
            photos.append(dict(id=key,title=title,group=group,src='photos/'+image.name,
                     preview='previews/'+pv.name,width=w,height=h))
            if group=='发布同机位':
                photos[-1]['comparison']='comparisons/'+key+'.svg'
            if group=='主动翼对照':
                photos[-1]['pair']=key.replace('Corner','Straight') if key.endswith('Corner') else key.replace('Straight','Corner')
    for key,title,desc,poster,duration,w,h in MOVIES:
        path=MEDIA/'films'/(key+'.mp4')
        if not path.exists():continue
        dims=path.with_suffix('.json')
        meta={}
        if dims.exists():
            meta=json.loads(dims.read_text(encoding='utf8'))
            w,h,duration=meta['width'],meta['height'],meta['duration']
        if key=='Orbit':
            start=ROOT/'work/film/frames/Orbit/0000.png'
            cover=POSTERS/'Orbit.jpg'
            if start.exists() and (not cover.exists() or start.stat().st_mtime>cover.stat().st_mtime):
                with Image.open(start) as frame:
                    frame.convert('RGB').save(cover,quality=95,subsampling=0,progressive=True)
            if cover.exists():poster='Orbit'
        if not (POSTERS/(poster+'.jpg')).exists():
            poster='Hero' if h<w else 'SeatTop'
        film=dict(id=key,title=title,sub=desc,src='films/'+path.name,poster='previews/'+poster+'.jpg',
            width=w,height=h,fps=meta.get('fps',24),duration=duration,loop=key=='Orbit',chapters=meta.get('chapters',[]))
        # 同一圆轨依然占一个席位。高帧率成片落盘后，保留轻量版给移动设备。
        full=path.with_name('Orbit4K.mp4')
        if key=='Orbit' and full.exists() and full.with_suffix('.json').exists():
            high=json.loads(full.with_suffix('.json').read_text(encoding='utf8'))
            film['light']={k:film[k] for k in ('src','width','height','fps')}
            film.update(src='films/'+full.name,width=high['width'],height=high['height'],fps=high['fps'])
        videos.append(film)
    links={}
    if (ROOT/'index.html').exists():links['comparison']='../index.html'
    if (ROOT/'Showroom.html').exists():links['showroom']='../Showroom.html'
    data=dict(videos=videos,photos=photos,links=links)
    # 影音和照片均可本地读取，资料页和展厅使用原工程中的相对路径。
    target=MEDIA/'catalog.js'
    tmp=target.with_suffix('.part')
    tmp.write_text('// 2026-12-27 · Codex。由 source/film_catalog.py 生成。\nwindow.A526_MEDIA = '+
             json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    os.replace(tmp,target)
    spreads()
    print('Catalog',len(photos),'photographs',len(videos),'films')
if __name__=='__main__':main()
