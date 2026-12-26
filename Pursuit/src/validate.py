from preview import *
path=D/'The-Pursuit-Preview.mp4'
d=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)]))
assert len(d['streams'])==2
v,a=d['streams']
assert v['codec_name']=='h264' and (v['width'],v['height'])==(768,432)
assert int(v['nb_frames'])==720 and v['avg_frame_rate']=='24/1'
assert a['codec_name']=='aac' and int(a['channels'])==2 and int(a['sample_rate'])==48000
assert all(abs(float(s['duration'])-30)<.002 for s in [v,a,d['format']])
p=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v:0','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
last=None;dupes=[];deltas=[];luma=[]
for i in range(1,721):
 b=p.stdout.read(768*432*3);assert len(b)==768*432*3
 im=np.frombuffer(b,dtype=np.uint8).reshape(432,768,3)
 assert im[:46].mean()<1 and im[-46:].mean()<1
 crop=im[55:377]
 luma.append(float(crop.mean()))
 if i not in (1,2,719,720):assert crop.std()>1,(i,crop.std())
 if last is not None:
  delta=float(cv.absdiff(crop,last).mean());deltas.append((delta,i))
  if delta<.03:dupes.append(i)
 last=crop
assert not p.stdout.read() and not p.wait()
sound=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:a:0','-f','f32le','-']),dtype='f')
assert abs(len(sound)/96000-30)<.04 and np.isfinite(sound).all() and abs(sound).max()<1
print('720 frames 24 fps, 768×432 scope letterbox, 30s H.264 AAC 48kHz stereo. Sample peak',round(20*np.log10(abs(sound).max()),2))
print('Near duplicates',dupes,'highest edits',[(round(x,1),i) for x,i in sorted(deltas, reverse=True)[:16]])
print('bytes',path.stat().st_size)
