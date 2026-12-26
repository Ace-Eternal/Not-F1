from preview import *
out=D/'The-Pursuit-Opening.mp4'
p=subprocess.Popen(['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','768x322','-framerate','24','-i','-','-i',str(D/'audio/Mix.wav'),'-map','0:v:0','-map','1:a:0','-vf','pad=768:432:0:55:black,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','afade=t=out:st=7.25:d=0.25','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','fast','-crf','15','-c:a','aac','-b:a','224k','-ar','48000','-movflags','+faststart','-t','7.5',str(out)],stdin=subprocess.PIPE)
for name,(_,a,b) in cuts.items():
 for f in range(a,min(180,b)+1):
  im=develop(cv.imread(str(D/'proxy'/f'{f:04}.jpg')),name,f)
  p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
