"""Print from the saved, self-contained Blender file. Run after build.py."""
from setup import *
from photos import store
import subprocess,sys,time
base=Path(os.getenv('OUT',work/'masters'))
b=os.getenv('BLENDER','/Applications/Blender.app/Contents/MacOS/Blender')
viewcams=['Hall','Arrival','Balcony','Twins','East','West','Timeline','Six']
def print_set(keys,size,spp):
    base.mkdir(exist_ok=True,parents=True)
    tasks=[k for k in keys if not (base/(k+'.png')).exists() or os.getenv('REDO')]
    if not tasks:return
    command=[b,'-b','--disable-autoexec',str(H/'Vale-Dourado.blend'),'--python-exit-code','1','-P',str(H/'src/render.py'),'--']
    command+=[k+':'+str(size) for k in tasks]
    with subprocess.Popen(command,env={**os.environ,'OUT':str(base),'SPP':str(spp)},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as job:
        for line in job.stdout:
            print(line,end='',flush=True)
            if line.startswith('PLATE '):
                f=base/(line.split()[1]+'.png')
                store(f)
    if job.returncode:raise RuntimeError(job.returncode)
if __name__=='__main__':
    if len(sys.argv)>1:
        print_set(sys.argv[3:],int(sys.argv[1]),int(sys.argv[2]))
    else:
        print_set(viewcams[:3],4096,64)
        print_set([c['key']+'_portrait' for c in cars],3200,48)
        print_set(viewcams[3:],3200,48)
        for suffix in ['front','plan','tail','wing','cockpit']:
            print_set([c['key']+'_'+suffix for c in cars],2560,36)
