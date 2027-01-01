"""2026-12-27 · Codex。把各机位的连续 PNG 母帧、片尾字卡及原声封装成 MP4。"""
from pathlib import Path
from PIL import Image
from choreography import FILM, VERTICAL, SPIN, SPIN4K, ORBITS
import argparse
import csv
import json
import os
import subprocess
import shutil
from itertools import accumulate

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work/film'
MEDIA=ROOT/'media'
TARGET=MEDIA/'films'
SOUND=WORK/'sound'
FILMS={
    'Launch':(FILM,'Pierre Gasly 10 | Alpine A526', [
        (0,'序幕'),(8,'蓝粉涂装'),(18,'轮组与制动'),(24,'方向盘与座舱'),
        (36,'主动空气动力学'),(43.5,'尾部机构'),(48,'车身轮廓'),(60,'Pierre Gasly 10')]),
    'Vertical':(VERTICAL,'A526 | 10 · Vertical',[
        (0,'正面'),(3,'前翼'),(5,'侧箱'),(7.5,'车号'),(10,'俯视'),(13,'座舱'),
        (15,'方向盘'),(17,'尾翼'),(19,'全车')]),
    'Orbit':([SPIN],'A526 | 360°',[]),
    'Orbit4K':([SPIN4K],'A526 | 360° UHD',[])
}

def divisions(edition,chapters):
    # 环绕片只在影集上标注正交方向，在视频中保留无分段的循环。
    if edition in ORBITS:
        # 角速度一致，时间与帧率无关。
        return [(0,'左前'),(50/15,'左侧'),(140/15,'正后'),(230/15,'右侧'),(320/15,'正前')]
    return chapters

def shot_sheet(edition,timeline):
    # 时间码从零开始，出点不含末帧。Blender 帧区间从 1 开始并含末帧。
    out=MEDIA/'source/production'
    out.mkdir(exist_ok=True,parents=True)
    def tc(n):
        s,f=divmod(n,timeline[0].fps)
        return f'{s//3600:02}:{s//60%60:02}:{s%60:02}:{f:02}'
    with (out/(edition+'.csv')).open('w',newline='',encoding='utf-8-sig') as stream:
        sheet=csv.writer(stream)
        sheet.writerow(['镜号','相机','视频入点','视频出点','时长（帧）','Blender 起帧','Blender 末帧','场景设置','灯光'])
        frame=0
        for i,c in enumerate(timeline,1):
            end=frame+c.count
            sheet.writerow([i,c.name,tc(frame),tc(end),c.count,frame+1,end,c.setup,c.rig])
            frame=end

def chapter_list(edition,chapters,duration):
    content=[';FFMETADATA1']
    for i,(start,name) in enumerate(chapters):
        end=chapters[i+1][0] if i+1<len(chapters) else duration
        content.extend(['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(start*1000)),
                        'END='+str(round(end*1000)),'title='+name])
    path=WORK/(edition+'.ffmeta')
    path.write_text('\n'.join(content)+'\n',encoding='utf8')
    return path

def compose(edition,folder,quality,preset):
    TARGET.mkdir(exist_ok=True,parents=True)
    WORK.mkdir(exist_ok=True,parents=True)
    timeline,title,chapters=FILMS[edition]
    fps=timeline[0].fps
    frames=[folder/c.name/('%04d.png'%i) for c in timeline for i in range(c.count)]
    w,h=Image.open(frames[0]).size
    length=len(frames)/fps
    output=TARGET/(edition+'.mp4')
    tmp=WORK/(edition+'.editing.mp4')
    audio=edition not in ORBITS
    argv=['ffmpeg','-hide_banner','-nostdin','-nostats','-loglevel','warning','-y',
          '-filter_complex_threads','3','-threads','3','-framerate',str(fps),
          '-vcodec','png','-f','image2pipe','-i','pipe:0']
    filt=[]
    start='0:v'
    if audio:
        mix=SOUND/(edition+'Mix.wav')
        if not mix.exists():mix=MEDIA/'source/production'/mix.name
        argv+=['-framerate',str(fps),'-loop','1','-i',str(MEDIA/'source/Signature.png'),
               '-i',str(mix)]
        end=timeline[-1].seconds
        width=round(w*(.342 if edition=='Launch' else .663)/2)*2
        y=h*(.095 if edition=='Launch' else .053)
        enter=length-end
        # 透明字卡只有片尾时段进入合成管线。保持前面所有镜头画面完整。
        filt.append(f'[1:v]trim=end_frame={round(end*fps)},scale={width}:-2:flags=lanczos,format=rgba,'
                    f'fade=t=in:st=0.06:d=0.36:alpha=1,fade=t=out:st={end-.531}:d=0.45:alpha=1,'
                    f'setpts=PTS-STARTPTS+{enter}/TB[sig]')
        filt.append(f'[0:v][sig]overlay=format=rgb:eof_action=pass:repeatlast=0:x=(main_w-overlay_w)/2:'
                    f'y={round(y)}:enable=\'gte(t,{enter})\',fade=in:st=0:d=0.248,'
                    f'fade=out:st={length-.577}:d=0.545[scene]')
        start='scene'
    if chapters:
        argv+=['-f','ffmetadata','-i',str(chapter_list(edition,chapters,length)),'-map_chapters','3']
    filt.append('['+start+']scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:in_range=full:'
                 'out_range=tv:out_color_matrix=bt709,format=yuv420p[output]')
    argv+=['-filter_complex',';'.join(filt),'-map','[output]']
    if audio:
        argv+=['-map','2:a:0','-c:a','aac','-b:a','320k','-ar','48000',
               '-metadata:s:a:0','title=Original score and mechanical sound design']
    else:
        argv+=['-an']
    argv+=['-c:v','libx264','-crf',str(quality),'-preset',preset,'-tune','film','-profile:v','high',
           '-x264-params','aq-mode=3:aq-strength=0.85:ref=4','-g',str(2*fps),'-keyint_min','1',
           '-threads:v',str(int(os.getenv('ENCODER_THREADS','5'))),'-r',str(fps),'-pix_fmt','yuv420p',
           '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
           '-t',str(length),'-movflags','+faststart','-metadata','title='+title,'-metadata','artist=Not-F1 / Codex',
           '-metadata','comment=Independent CGI study of the 23 January 2026 launch car. Model adaptation credits in CREDITS.md.']
    if len(timeline)>1:
        at=list(accumulate(c.count for c in timeline))[:-1]
        argv+=['-force_key_frames',','.join(str(k/fps) for k in at)]
    argv+=[str(tmp)]
    print('EDIT',edition,w,h,fps,len(frames),flush=True)
    # 不生成中转视频。将无损文件按剪辑次序送入一次编码。
    p=subprocess.Popen(argv,stdin=subprocess.PIPE)
    try:
        with p.stdin as dest:
            for idx,src in enumerate(frames):
                if idx%(5*fps)==0:print('Timecode',idx/fps,src.parent.name,flush=True)
                with src.open('rb') as stream:
                    shutil.copyfileobj(stream,dest,1024*1024)
    finally:
        rc=p.wait()
    if rc:raise RuntimeError('编码中止 '+str(rc))
    os.replace(tmp,output)
    shot_sheet(edition,timeline)
    info=dict(width=w,height=h,fps=fps,duration=length,frames=len(frames),title=title,
              chapters=divisions(edition,chapters),
              audio=audio,codec='H.264',timeline=[dict(key=c.name,frames=c.count) for c in timeline])
    output.with_suffix('.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    print('EXPORTED',output.name,output.stat().st_size,flush=True)

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('edition',choices=FILMS)
    arg.add_argument('--frames',default=str(WORK/'frames'))
    arg.add_argument('--quality',type=int,default=14)
    arg.add_argument('--preset',default='medium')
    args=arg.parse_args()
    compose(args.edition,Path(args.frames),args.quality,args.preset)
