"""Benchmark complete RB14 laps or a full five-car event, one at a time."""
from __future__ import annotations
import argparse
from collections import defaultdict
from datetime import datetime
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from install import ROOT,digest

GAME=ROOT/'RB14/game'
DEST=ROOT/'RB14/checks/game/performance'
ENV=dict(os.environ,NODE_PATH=str(GAME/'node_modules')+os.pathsep+os.environ.get('NODE_PATH',''))


def now():
    return datetime.now().astimezone().isoformat(timespec='seconds')


def sample():
    # Record aggregate load only. Do not store process IDs or command lines.
    values=defaultdict(lambda:dict(cpu=0,rss=0,count=0))
    if sys.platform in ('darwin','linux'):
        processes=subprocess.check_output(['ps','-A','-o','pcpu=,rss=,comm='],text=True)
        for row in processes.splitlines():
            fields=row.strip().split(None,2)
            if len(fields)!=3:continue
            cpu,rss,comm=fields
            base=Path(comm).name.lower()
            if base=='blender':name='blender'
            elif 'chrome-headless-shell' in base:name='headless'
            elif base.startswith('python'):name='python'
            elif base=='node':name='node'
            else:name='other'
            result=values[name]
            result['cpu']=round(result['cpu']+float(cpu),1)
            result['rss']+=int(rss)
            result['count']+=1
    return dict(time=now(),loadavg=os.getloadavg() if hasattr(os,'getloadavg') else None,counts=dict(values))


def run(name,model,view,options):
    trial=name+options.suffix
    record=DEST/(trial+'.json')
    temp=DEST/(trial+'.partial')
    args=dict(VD_LOG=str(temp),VD_WIDTH=str(options.width),VD_HEIGHT=str(options.height),
              VD_DPR=str(options.dpr),VD_SOUND='1',VD_FIELD='rb14d,rb14,rb22,sf26,w11')
    env={k:v for k,v in ENV.items() if not k.startswith('VD_') or k=='VD_CHROMIUM'}
    if model:
        script=GAME/'solo.cjs'
        args.update(VD_CAR=model,VD_VIEW=str(view))
    else:
        script=ROOT/'Circuit/source/check_fine_gp.cjs'
    host=dict(os=platform.platform(),processor=platform.machine(),cpus=os.cpu_count())
    if sys.platform=='darwin':
        for key,value in [('cpu','machdep.cpu.brand_string'),('ram','hw.memsize')]:
            host[key]=subprocess.check_output(['sysctl','-n',value],text=True).strip()
    stamps=[ROOT/'index.html']+sorted((ROOT/'Garage/data').glob('rb14*.js'))
    meta={'host':host,'sources':{f.relative_to(ROOT).as_posix():digest(f) for f in stamps},
          'script':str(script.relative_to(ROOT)),'start':now(),'workload':[]}
    print('Starting',trial,meta['start'],flush=True)
    with subprocess.Popen(['node',str(script)],env={**env,**args},cwd=ROOT,
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as proc:
        try:
            while True:
                meta['workload'].append(sample())
                try:
                    output,_=proc.communicate(timeout=5)
                    break
                except subprocess.TimeoutExpired:pass
        except BaseException:
            proc.terminate()
            raise
        if proc.returncode:
            raise RuntimeError(output[-2400:])
    meta['end']=now()
    assert all(meta['sources'][f.relative_to(ROOT).as_posix()]==digest(f) for f in stamps)
    log=json.loads(temp.read_text())
    assert all(log['report']['finish']) and not log['report']['error']
    meta.update(test=log['test'],device=log['device'],report=log['report'])
    temp.replace(record)
    (DEST/(trial+'-host.json')).write_text(json.dumps(meta,indent=2)+'\n')
    print(trial,meta['end'],json.dumps(meta['report']['measured']),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,default=1512)
    p.add_argument('--height',type=int,default=945)
    p.add_argument('--dpr',type=float,default=2)
    p.add_argument('--suffix',default='')
    p.add_argument('runs',nargs='*',default=['race','rb14d','rb14'])
    options=p.parse_args()
    DEST.mkdir(exist_ok=True,parents=True)
    for item in options.runs:
        if item=='race':run('race',None,None,options)
        elif item in ('rb14','rb14d'):run(item,item,1 if item=='rb14d' else 0,options)
        else:p.error('Use race, rb14d or rb14')
