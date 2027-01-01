# 2026-12-26 Codex，统一线性底片合成、调色、影院画幅和 48 kHz 采样点对齐。
import json,sys,subprocess,time,os
from finish import *
from dust import dust
from mist import scatter
from trackmist import ripple
from race import duration,extra_water
chapters={'studio':2256,'fly':648,'start':1104,**{k:fps*n for k,n in duration.items()},'hall':384}
chapters['water']+=extra_water
frames=sum(chapters.values());assert frames==5544
# 2026-12-27 Codex。完整保留展厅结束帧，后接两秒半无声片名。
title_frames=120
project_name='NOT-F1'
cut=D/'cut';cut.mkdir(exist_ok=True)
delivery=R/'NOT-F1'
masters=D/'master';masters.mkdir(exist_ok=True)
printed_cut=cut/'film'
# 摄影棚和展厅以灯光分离金属面，日光段控制冷暖幅度，防止轮胎和水滴偏色。
def strength(tag):
    return {'studio':1.22,'hall':1.22,'water':1.015}.get(tag,1.055)
# 左右声道独立编码，原始浮点混音的近场冲击保留足够余量。按整片与短片的解码峰值、误差实测选取。
aac=['-c:a','aac','-ar','48000','-b:a','512k','-aac_coder','fast',
     '-aac_tns','0','-aac_pns','0','-aac_is','0','-aac_ms','0']
def frame_in(tag):
    return sum(list(chapters.values())[:list(chapters.keys()).index(tag)])
def source_frame(tag,n,proxy=False):
    # 只换前轮入水这 89 帧。后轴撞水前已经接回同一三维轨迹，后段均取原始线性帧。
    if tag=='water':
        if 83<=n<172:return D/('tests' if proxy else 'render')/'detail_water'/f'{n:05d}.exr','detail_water',n
        if n>=172:n-=extra_water
    return D/'render'/tag/f'{n:05d}.exr',tag,n
def final_look(tag,n,proxy=False,film=0.):
    path,source,m=source_frame(tag,n,proxy)
    a,z=read(path)
    if proxy and source=='detail_water':
        # 试片使用独立的三维低采样底片，水滴的深度投影和折射仍按成片像素坐标计算。
        a=cv2.resize(a,(1920,804),interpolation=cv2.INTER_LINEAR)
        z=cv2.resize(z,(1920,804),interpolation=cv2.INTER_NEAREST)
    if tag=='fly':dust(a,z,n)
    elif tag in ('mirror','water'):scatter(a,z,source,m)
    elif tag in ('onboard','battle','start'):ripple(a,z,n,tag=tag)
    # 曝光和颗粒跟随成片时间，水滴模拟仍跟随对应底片的物理时间。
    a=grade(a,tag,n if film else m,film=film,serial=frame_in(tag)+n)
    assert a.shape==(804,1920,3) and np.isfinite(a).all(),(tag,n)
    return a
def inspect(path,number,sound=False,size=(1920,1080)):
    cmd=['ffprobe','-loglevel','error','-show_streams','-of','json',str(path)]
    streams=json.loads(subprocess.check_output(cmd))['streams']
    v=next(a for a in streams if a['codec_type']=='video')
    editing=path.suffix=='.mov'
    enc,fmt=('prores','yuv422p10le') if editing else ('h264','yuv420p')
    assert (int(v['nb_frames']),v['width'],v['height'],v['pix_fmt'],v['avg_frame_rate'])==(number,*size,fmt,'48/1'),v
    assert (v['codec_name'],v['color_space'],v['color_transfer'],v['color_primaries'])==(enc,'bt709','bt709','bt709'),v
    if editing:assert v['profile']=='HQ' and v['codec_tag_string']=='apch',v
    assert abs(float(v['duration'])-number/fps)<.0001
    if sound:
        a=next(a for a in streams if a['codec_type']=='audio')
        assert a['channels']==2 and int(a['sample_rate'])==48000 and a['codec_name']==('pcm_s24le' if editing else 'aac')
        if editing:assert int(a['duration_ts'])==number*1000 and a['time_base']=='1/48000',a
        assert abs(float(a['duration'])-number/fps)<.019,a
    print('VERIFIED',path.name,'frames',number,'seconds',v['duration'],'MiB',round(path.stat().st_size/1048576,3),flush=True)
def master(tag,start=0,end=None,preview=False,proxy=False,editing=False,printed=False):
    end=end or chapters[tag]
    dest=cut/(tag+('-pulse' if proxy else '-'+str(start)+'-'+str(end) if preview else '')+'.mp4')
    if editing:
        assert not (preview or proxy)
        dest=cut/(tag+'-hq.mov')
    if printed:
        assert not (editing or proxy)
        assert 0<=start<end<=chapters[tag] and (preview or (start,end)==(0,chapters[tag]))
        printed_cut.mkdir(exist_ok=True)
        dest=printed_cut/dest.name
        hq=dest.with_name(dest.stem+'-hq.mov')
        hqpart=hq.with_suffix('.part.mov')
    part=dest.with_suffix('.part'+dest.suffix)
    for n in range(start,end):
        path=source_frame(tag,n,proxy)[0]
        if not path.exists() or path.stat().st_size<10000:raise ValueError(str(path))
    command=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb48le','-video_size','1920x804','-framerate','48','-i','pipe:0',
        '-filter_threads','2','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,pad=1920:1080:0:138:color=black,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        '-an','-c:v','libx264','-profile:v','high','-level:v','4.2','-preset','slow','-crf','14','-threads','3',
        '-bf','3','-g','96','-x264-params','aq-mode=3:aq-strength=0.81:deblock=-1,-1:open-gop=0:colorprim=bt709:transfer=bt709:colormatrix=bt709','-fps_mode','cfr',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','48000','-movflags','+faststart',str(part)]
    if editing or printed:
        # 两种格式均从 16 位 RGB 分支，10 位母版不经过 8 位播放版。
        aux=command.copy() if printed else command
        i=aux.index('-vf')+1
        aux[i]=aux[i].replace('format=yuv420p','format=yuv422p10le')
        aux[aux.index('-c:v'):aux.index('-color_range')]=[
            '-c:v','prores_ks','-profile:v','hq','-pix_fmt','yuv422p10le','-threads','2' if printed else '4','-fps_mode','cfr']
        if printed:
            command[command.index('-crf')+1]='13'
            command[i-1:i-1]=['-map','0:v:0']
            command+=['-map','0:v:0',*aux[i-1:-1],str(hqpart)]
    size=(960,540) if proxy else (1920,1080)
    if proxy:
        i=command.index('-vf')+1
        command[i]=command[i].replace('scale=out','scale=960:402:out').replace('pad=1920:1080:0:138','pad=960:540:0:70')
        command[command.index('slow')]='fast'
    since=time.monotonic()
    cv2.setNumThreads(2)
    with subprocess.Popen(command,stdin=subprocess.PIPE,bufsize=16*1024*1024) as writer:
        for n in range(start,end):
            a=final_look(tag,n,proxy,film=strength(tag) if printed else 0.)
            pixels=np.ascontiguousarray((a*65535.+.5).astype('<u2'))
            writer.stdin.write(memoryview(pixels).cast('B'))
            if n%20==0 or n in (start,end-1):
                print('GRADE',tag,n,'elapsed',round(time.monotonic()-since,2),'s',flush=True)
        writer.stdin.close()
        if writer.wait()!=0:raise RuntimeError('编码器异常结束')
    inspect(part,end-start,size=size)
    if printed:
        inspect(hqpart,end-start)
        hqpart.replace(hq)
    part.replace(dest)
    return dest
def mux(src,dest,start,count,clip=False,size=(1920,1080)):
    tmp=dest.with_suffix('.part'+dest.suffix)
    video=['-f','concat','-safe','0','-i',str(src)] if src.suffix=='.txt' else ['-i',str(src)]
    audio=['-c:a','pcm_s24le','-ar','48000'] if dest.suffix=='.mov' else aac
    af=f'atrim=start_sample={1000*start}:end_sample={1000*(start+count)},asetpts=PTS-STARTPTS'
    if start+count>frames:af+=f',apad=whole_len={1000*count}'
    if clip:af+=f',afade=t=in:ns=2304,afade=t=out:ss={count*1000-4800}:ns=4800'
    subprocess.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',*video,'-i',str(D/'mix-detail.wav'),
        '-map','0:v:0','-map','1:a:0','-c:v','copy','-af',af,*audio,
        '-movflags','+faststart','-video_track_timescale','48000','-metadata','title='+project_name,str(tmp)],check=True)
    inspect(tmp,count,True,size);tmp.replace(dest)
def title_card(editing):
    # 用粗斜体实字边界居中。四倍尺寸采样后缩到母版分辨率，黑底上只保留项目名。
    suffix='-hq.mov' if editing else '.mp4'
    dest=cut/('title'+suffix)
    tmp=dest.with_suffix('.part'+dest.suffix)
    fmt='yuv422p10le' if editing else 'yuv420p'
    video=(['-c:v','prores_ks','-profile:v','hq'] if editing else
           ['-c:v','libx264','-profile:v','high','-level:v','4.2','-crf','11','-preset','slow',
            '-bf','3','-g','96','-x264-params','open-gop=0:colorprim=bt709:transfer=bt709:colormatrix=bt709'])
    graph=(f"format=yuv444p10le,drawtext=fontfile=arialbi.ttf:text='{project_name}':fontsize=800:"
           f"fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2,scale=1920:1080:flags=lanczos+accurate_rnd,"
           f"format={fmt},loop=loop={title_frames-1}:size=1:start=0,setpts=N/({fps}*TB),setsar=1,"
           "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709")
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-f','lavfi',
        '-i',f'color=black:s=7680x4320:r={fps}:d=0.02','-filter_threads','3','-vf',graph,
        '-an',*video,'-threads','3','-pix_fmt',fmt,'-frames:v',str(title_frames),'-fps_mode','cfr',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-video_track_timescale','48000','-movflags','+faststart',str(tmp)],
        cwd=Path(os.environ['WINDIR'])/'Fonts',check=True)
    inspect(tmp,title_frames)
    tmp.replace(dest)
def assemble(items,name,editing=False,titled=False,printed=False):
    txt=cut/(name+'.txt')
    lines=[]
    for tag in items:
        f=(printed_cut if printed else cut)/(tag+('-hq.mov' if editing else '.mp4'))
        inspect(f,chapters[tag])
        lines.append("file '"+f.relative_to(cut).as_posix()+"'")
    count=sum(chapters[tag] for tag in items)
    if titled:
        assert items[-1]=='hall'
        card=cut/('title-hq.mov' if editing else 'title.mp4')
        inspect(card,title_frames)
        lines.append("file '"+card.name+"'")
        count+=title_frames
    txt.write_text('\n'.join(lines)+'\n',encoding='ascii')
    out=masters/(name+'.mov') if editing else delivery/(name+'.mp4')
    if printed:
        # 从已确认的终版直接复用音频包，标题也使用上次编码的 120 帧，避免片尾出现颗粒和底色。
        assert items==list(chapters) and titled
        original=out.with_name('NOT-F1-Final-1080p'+('-ProRes.mov' if editing else '.mp4'))
        inspect(original,count,True)
        tmp=out.with_suffix('.part'+out.suffix)
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',
            '-f','concat','-safe','0','-i',str(txt),'-i',str(original),'-map','0:v:0','-map','1:a:0',
            '-c','copy','-movflags','+faststart','-video_track_timescale','48000',
            '-metadata','title='+project_name,str(tmp)],check=True)
        inspect(tmp,count,True)
        tmp.replace(out)
    else:
        mux(txt,out,frame_in(items[0]),count,len(items)!=len(chapters))
    print('READY',out,flush=True)
def review(items):
    # 全片审片使用这次的九组连续底片，只有新增的前轮细节取低采样试拍。
    version=6
    dst=delivery/f'NOT-F1-Full-v{version}.mp4'
    tmp=dst.with_suffix('.part.mp4')
    src=[];inputs=[];graph=[]
    for ix,(tag,n) in enumerate(chapters.items()):
        study=tag=='water' and 'full' not in items
        path=cut/('water-pulse.mp4' if study else tag+'.mp4')
        inspect(path,n,size=(960,540) if study else (1920,1080))
        src.append(path)
        inputs+=['-threads','1','-i',str(path)]
        size='crop=960:402:0:70' if study else 'crop=1920:804:0:138,scale=960:402:flags=lanczos'
        graph.append(f'[{ix}:v]{size},setsar=1,pad=960:540:0:70:black,format=yuv420p,settb=1/48000,setpts=N*1000[v{ix}]')
    graph.append(''.join(f'[v{i}]' for i in range(len(src)))+f'concat=n={len(src)}:v=1:a=0,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709[film]')
    print('审片',frames,'帧',flush=True)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',*inputs,'-i',str(D/'mix-detail.wav'),
        '-filter_complex_threads','2','-filter_complex',';'.join(graph),'-map','[film]','-map',f'{len(src)}:a:0',
        '-c:v','libx264','-crf','16','-g','96','-preset','fast','-threads','4','-pix_fmt','yuv420p','-fps_mode','cfr',
        '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','48000',
        *aac,'-movflags','+faststart','-metadata',f'title=NOT-F1  /  V{version}  /  Workprint',str(tmp)],check=True)
    inspect(tmp,frames,True,(960,540));tmp.replace(dst)
    print('READY',dst,flush=True)
if __name__=='__main__':
    cmd=sys.argv[1];args=sys.argv[2:]
    if cmd=='preview':
        tag=args[0];start,end=map(int,args[1:3])
        temp=master(tag,start,end,True)
        mux(temp,cut/(tag+'-select.mp4'),frame_in(tag)+start,end-start,True)
    elif cmd=='pulse':
        temp=master('water',proxy=True)
        mux(temp,delivery/'RB20-Detail-Preview.mp4',frame_in('water'),chapters['water'],True,(960,540))
    elif cmd=='master':
        for tag in args:master(tag)
    elif cmd=='print':
        for tag in args:master(tag,printed=True)
    elif cmd=='release':
        for editing in (False,True):
            assemble(list(chapters),'NOT-F1-Film-1080p'+('-ProRes' if editing else ''),editing,True,True)
    elif cmd=='hq':
        for tag in args:master(tag,editing=True)
    elif cmd=='conform':
        if args:assemble(args[1:],args[0],True)
        else:assemble(list(chapters),'NOT-F1-Cinema-1080p-ProRes',True)
    elif cmd=='wrap':
        assemble(args[1:],args[0])
    elif cmd=='review':
        review(args)
    elif cmd=='titled':
        editing='hq' in args
        title_card(editing)
        if not editing:assemble(['hall'],'NOT-F1-Ending-1080p',titled=True)
        assemble(list(chapters),'NOT-F1-Final-1080p'+('-ProRes' if editing else ''),editing,True)
    elif cmd=='feature':
        assemble(list(chapters),'NOT-F1-Cinema-1080p')

