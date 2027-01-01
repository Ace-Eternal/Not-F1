# 2026-12-26 Codex，统一线性底片合成、调色、影院画幅和 48 kHz 采样点对齐。
import json,sys,subprocess,time,os
from finish import *
from dust import dust
from mist import scatter
from trackmist import ripple
from race import duration
chapters={'studio':2256,'fly':648,'start':1104,**{k:fps*n for k,n in duration.items()},'hall':384}
frames=sum(chapters.values());assert frames==5496
cut=D/'cut';cut.mkdir(exist_ok=True)
delivery=R/'NOT-F1'
def frame_in(tag):
    return sum(list(chapters.values())[:list(chapters.keys()).index(tag)])
def final_look(tag,n):
    path=D/'render'/tag/f'{n:05d}.exr'
    a,z=read(path)
    if tag=='fly':dust(a,z,n)
    elif tag in ('mirror','water'):scatter(a,z,tag,n)
    elif tag in ('onboard','battle'):ripple(a,z,n,tag=tag)
    a=grade(a,tag,n)
    assert a.shape==(804,1920,3) and np.isfinite(a).all(),(tag,n)
    return a
def inspect(path,number,sound=False):
    cmd=['ffprobe','-loglevel','error','-show_streams','-of','json',str(path)]
    streams=json.loads(subprocess.check_output(cmd))['streams']
    v=next(a for a in streams if a['codec_type']=='video')
    assert (int(v['nb_frames']),v['width'],v['height'],v['pix_fmt'],v['avg_frame_rate'])==(number,1920,1080,'yuv420p','48/1'),v
    assert (v['codec_name'],v['color_space'],v['color_transfer'],v['color_primaries'])==('h264','bt709','bt709','bt709')
    assert abs(float(v['duration'])-number/fps)<.0001
    if sound:
        a=next(a for a in streams if a['codec_type']=='audio')
        assert a['channels']==2 and int(a['sample_rate'])==48000 and a['codec_name']=='aac'
        assert abs(float(a['duration'])-number/fps)<.019,a
    print('VERIFIED',path.name,'frames',number,'seconds',v['duration'],'MiB',round(path.stat().st_size/1048576,3),flush=True)
def master(tag,start=0,end=None,preview=False):
    end=end or chapters[tag]
    dest=cut/(tag+('-'+str(start)+'-'+str(end) if preview else '')+'.mp4')
    part=dest.with_suffix('.part.mp4')
    for n in range(start,end):
        path=D/'render'/tag/f'{n:05d}.exr'
        if not path.exists() or path.stat().st_size<10000:raise ValueError(str(path))
    command=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb48le','-video_size','1920x804','-framerate','48','-i','pipe:0',
        '-filter_threads','2','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,pad=1920:1080:0:138:color=black,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        '-an','-c:v','libx264','-profile:v','high','-level:v','4.2','-preset','slow','-crf','14','-threads','3',
        '-bf','3','-g','96','-x264-params','aq-mode=3:aq-strength=0.81:deblock=-1,-1:open-gop=0:colorprim=bt709:transfer=bt709:colormatrix=bt709','-fps_mode','cfr',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','48000','-movflags','+faststart',str(part)]
    since=time.monotonic()
    cv2.setNumThreads(2)
    with subprocess.Popen(command,stdin=subprocess.PIPE,bufsize=16*1024*1024) as writer:
        for n in range(start,end):
            a=final_look(tag,n)
            pixels=np.ascontiguousarray((a*65535.+.5).astype('<u2'))
            writer.stdin.write(memoryview(pixels).cast('B'))
            if n%20==0 or n in (start,end-1):
                print('GRADE',tag,n,'elapsed',round(time.monotonic()-since,2),'s',flush=True)
        writer.stdin.close()
        if writer.wait()!=0:raise RuntimeError('编码器异常结束')
    inspect(part,end-start)
    part.replace(dest)
    return dest
def mux(src,dest,start,count,clip=False):
    tmp=dest.with_suffix('.part.mp4')
    video=['-f','concat','-safe','0','-i',str(src)] if src.suffix=='.txt' else ['-i',str(src)]
    af=f'atrim=start_sample={1000*start}:end_sample={1000*(start+count)},asetpts=PTS-STARTPTS'
    if clip:af+=f',afade=t=in:ns=2304,afade=t=out:ss={count*1000-4800}:ns=4800'
    subprocess.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',*video,'-i',str(D/'mix.wav'),
        '-map','0:v:0','-map','1:a:0','-c:v','copy','-af',af,'-c:a','aac','-ar','48000','-b:a','320k',
        '-movflags','+faststart','-video_track_timescale','48000','-metadata','title=NOT-F1  /  Vale Dourado',str(tmp)],check=True)
    inspect(tmp,count,True);tmp.replace(dest)
def assemble(items,name):
    txt=cut/(name+'.txt')
    lines=[]
    for tag in items:
        f=cut/(tag+'.mp4');inspect(f,chapters[tag])
        lines.append("file '"+f.name+"'")
    txt.write_text('\n'.join(lines)+'\n',encoding='ascii')
    out=delivery/(name+'.mp4')
    mux(txt,out,frame_in(items[0]),sum(chapters[tag] for tag in items),len(items)!=len(chapters))
    print('READY',out,flush=True)
if __name__=='__main__':
    cmd=sys.argv[1];args=sys.argv[2:]
    if cmd=='preview':
        tag=args[0];start,end=map(int,args[1:3])
        temp=master(tag,start,end,True)
        mux(temp,cut/(tag+'-select.mp4'),frame_in(tag)+start,end-start,True)
    elif cmd=='master':
        for tag in args:master(tag)
    elif cmd=='wrap':
        assemble(args[1:],args[0])
    elif cmd=='feature':
        assemble(list(chapters),'NOT-F1-Cinema-1080p')

