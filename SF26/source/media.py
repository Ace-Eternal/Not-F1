"""Verify comparison metadata, native images and the two synced streams."""
from pathlib import Path
import json
import subprocess
from PIL import Image
import numpy as np
root=Path(__file__).resolve().parent.parent
def read(name):return json.loads((root/'checks'/name).read_text())
before,after=read('studio-Before.json'),read('studio-After.json')
assert before['views']==after['views'] and len(after['views'])==8 and len(after['neutral'])==8 and not any(after['neutral'].values())
shots={}
for f in sorted((root/'previews').rglob('*')):
    if f.suffix not in ('.png','.jpg','.webp'):continue
    name=str(f.relative_to(root/'previews'))
    im=Image.open(f);im.load()
    w,h=im.size
    assert np.asarray(im.convert('L').resize((64,48))).std()>13,name
    shots[name]=[w,h]
for key,v in after['views'].items():
    assert shots['Before'+key+'.png']==shots['After'+key+'.png']==v['size']==[2304,1296]
    assert v['samples']==56 and len(v['lights'])==4
    with Image.open(root/'previews'/('Before'+key+'.png')) as p,Image.open(root/'previews'/('After'+key+'.png')) as q:
        diff=abs(np.asarray(p.convert('RGB').resize((576,324)),dtype=float)-np.asarray(q.convert('RGB').resize((576,324)),dtype=float))
        assert (diff.max(2)>15).sum()>90,(key,diff.mean())
renders=[k for k in shots if k.endswith('.png') and not k.startswith(('Before','After'))]
assert len(renders)==27 and shots['Hero.png'][0]==5120
for name in renders:
    width,height=shots[name]
    for target in ('frames','thumbs'):
        x,y=shots[target+'/'+name.replace('.png','.webp')]
        assert abs(y-x*height/width)<=1.1
assert len([k for k in shots if k.startswith('game/')])==9
video=root/'previews/SF26-Onboard.mp4'
r=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=index,codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels,start_time:format=duration,size','-of','json',str(video)]))
s,a=r['streams'];log=read('film.json')
assert s['codec_name']=='h264' and a['codec_name']=='aac'
assert s['r_frame_rate']=='60/1' and s['width']==1920 and s['height']==1080
assert int(s['nb_frames'])==log['frames'] and abs(float(s['duration'])-log['frames']/60)<1/60
assert int(a['sample_rate'])==48000 and a['channels']==2
assert s['start_time']==a['start_time']=='0.000000' and abs(float(s['duration'])-float(a['duration']))<.001
assert log['audio']['peak']<1. and log['audio']['rms']>.02 and log['trace'][-1][1]['lap']==2
subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(video),'-f','null','-'],check=True)
(root/'checks/video.json').write_text(json.dumps(r,indent=2))
report=dict(cycles=len(renders),matching_comparisons=list(after['views']),matched_cameras_lighting_exposure=True,
            game_stills=9,images=shots,film_frames=log['frames'],video_full_decode=True,passed=True)
(root/'checks/media.json').write_text(json.dumps(report,indent=2))
print('Media OK',len(renders),'studio images, 8 matching pairs, 9 game screenshots and',log['frames'],'frames')
