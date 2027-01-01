# 2026-12-26 Codex。解码每一帧和完整立体声音轨，量化黑帧、尺寸、节奏、音画长度与信号峰值。
import subprocess,json,sys,csv,os
from pathlib import Path
import numpy as np,cv2
from data import *
from cut import inspect,chapters,frame_in,title_frames
def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-hide_banner','-loglevel','error','-select_streams','v:0',
        '-show_entries','packet=pts_time,duration_time,flags','-of','json',str(path)]))['packets']
def decode(path,n,record_frames=()):
    size=(960,540) if path.name in ('NOT-F1-Full-v5.mp4','NOT-F1-Full-v6.mp4','RB20-Forest-Preview.mp4','RB20-Detail-Preview.mp4') else (1920,1080)
    inspect(path,n,True,size)
    packets=probe(path)
    times=sorted(float(x['pts_time']) for x in packets)
    assert len(times)==n
    assert np.max(abs(np.array(times)-np.arange(n)/fps))<.00001
    child=['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-xerror','-threads','3','-i',str(path),'-map','0:v:0','-an',
           '-filter_threads','2','-vf','scale=320:180:flags=area','-pix_fmt','bgr24','-fps_mode','passthrough','-f','rawvideo','pipe:1']
    report=[];prev=None;thumbs=[]
    bar_average=0.
    with subprocess.Popen(child,stdout=subprocess.PIPE) as pipe:
        for j in range(n):
            raw=pipe.stdout.read(320*180*3)
            if not raw:break
            rgb=np.frombuffer(raw,np.uint8).reshape(180,320,3)
            top=int(rgb[:22].max());base=int(rgb[-22:].max())
            if size==(960,540):
                bar_average=max(bar_average,float(rgb[:22].mean()),float(rgb[-22:].mean()))
            shot=rgb[23:157]
            gray=cv2.cvtColor(shot,cv2.COLOR_BGR2GRAY)
            mean=float(gray.mean());sd=float(gray.std())
            diff=float(cv2.absdiff(shot,prev).mean()) if prev is not None else 0.
            report.append((j,j/48,mean,sd,diff,top,base))
            prev=shot.copy()
            if j in record_frames:thumbs.append((j,shot.copy()))
        extra=pipe.stdout.read(1)
        assert not extra
        assert pipe.wait()==0
    assert len(report)==n
    a=np.array(report)
    print('VIDEO',n,'帧 亮度范围',np.round([a[:,2].min(),a[:,2].max()],2),'暗帧',sum(a[:,2]<1.75),'边带最高值',a[:,5:].max(),flush=True)
    if size==(960,540):
        # 旧版粗剪在展厅前淡黑八帧。半分辨率上下各 69 像素，4:2:0 边缘会有微弱色溢。
        print('粗剪边带单帧最高平均亮度',round(bar_average,4))
        assert a[:,5:].max()<=11 and bar_average<.1
        if path.name=='NOT-F1-Full-v5.mp4':
            assert a[52:5104,2].min()>1.7 and a[5112:,2].min()>1.7
            assert np.all(a[5104:5112,2]<1.75)
        elif path.name=='NOT-F1-Full-v6.mp4':assert a[52:,2].min()>1.7
        else:assert a[:,2].min()>1.7
    else:
        assert a[:,5:].max()<9
        assert a[min(n//2,52):,2].min()>1.7
    print('运动差分 分位值',np.round(np.percentile(a[1:,4],[1,10,50,90,98,100]),3),'大幅变化',[(int(i),round(a[i,4],1)) for i in np.argsort(-a[:,4])[:9]],flush=True)
    if n in (sum(chapters.values()),sum(chapters.values())+title_frames):
        for tag in ['fly','start','onboard','water','battle','mirror','win','hall']:
            i=frame_in(tag)+1;diff=a[i:i+chapters[tag]-1,4]
            k=int(np.argmax(diff))
            print(tag,'最大变化 %.2f @ %.3fs / 中位数 %.2f'%(float(diff[k]),(i+k)/fps,float(np.median(diff))),flush=True)
        assert max(a[80:5100,2])<242
    csvfile=D/'logs'/(path.stem+'-qc.csv')
    with csvfile.open('w',encoding='utf8',newline='') as fh:
        w=csv.writer(fh)
        w.writerow(['frame','sec','average','contrast','diff','top','bottom']);w.writerows(report)
    pcm=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:a:0','-vn','-ac','2','-ar','48000','-f','f32le','pipe:1'])
    x=np.frombuffer(pcm,dtype='f4').reshape(-1,2)
    assert abs(len(x)-n*1000)<=1024,(len(x),n)
    assert np.isfinite(x).all() and np.abs(x).max()<1
    print('AUDIO 解码样本',len(x),'峰值',round(float(np.abs(x).max()),5),'RMS',np.sqrt(np.mean(x*x,axis=0)).round(5),flush=True)
    if thumbs:
        cols=4
        sheet=np.zeros((144*((len(thumbs)+cols-1)//cols),320*cols,3),np.uint8)
        for j,(num,im) in enumerate(thumbs):
            x=j%cols*320;y=j//cols*144
            sheet[y:y+134,x:x+320]=im
            cv2.putText(sheet,'%.3f s'%(num/48),(x+3,y+143),cv2.FONT_HERSHEY_SIMPLEX,.31,(240,240,240),1,cv2.LINE_AA)
        cv2.imwrite(str(D/'tests'/(path.stem+'-sheet.jpg')),sheet,[cv2.IMWRITE_JPEG_QUALITY,94])
    print('OK',path,flush=True)
if __name__=='__main__':
    path=Path(sys.argv[1]);n=int(sys.argv[2]);rec=list(map(int,sys.argv[3:]))
    decode(path,n,rec or [i for i in range(0,n,max(1,n//16))][:16])

