"""Rebuild the local survey cache, checking every official file before use."""
import csv,os,sys,hashlib,shutil,subprocess,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed

base=Path(__file__).resolve().parents[1]
survey=base/'work/survey'
survey.mkdir(exist_ok=True,parents=True)
catalog=list(csv.DictReader((base/'source/manifests/rlp.csv').open()))
cache=Path(os.getenv('SURVEY_CACHE',survey))
old=base.parent/'Karussell/work'
reuse={'lpolpg_32_356_5581_1_rp.laz':'south.laz','lpolpg_32_356_5582_1_rp.laz':'north.laz',
       'dop20rgb_32_356_5580_2_rp_2023.jp2':'south.jp2','dop20rgb_32_356_5582_2_rp_2023.jp2':'north.jp2'}

def ok(path,row):
    if not path.is_file() or path.stat().st_size!=int(row['size']):return False
    with path.open('rb') as inp:
        return hashlib.file_digest(inp,'sha256').hexdigest()==row['sha256']

def local(row):
    name=row['name'];out=survey/name
    if ok(out,row):return True
    for source in [cache/'ground'/name,cache/name,old/reuse.get(name,name),old/'elevation'/name]:
        if source!=out and ok(source,row):
            try:os.link(source.resolve(),out)
            except OSError:shutil.copyfile(source,out)
            return True
    return False

def part(row,start,step):
    stop=min(int(row['size']),start+step)
    target=survey/(row['name']+f'.{start}.part')
    if target.exists() and target.stat().st_size==stop-start:return target
    tmp=target.with_suffix('.incomplete')
    size=stop-start
    for attempt in range(10):
        n=tmp.stat().st_size if tmp.is_file() else 0
        if n==size:
            tmp.replace(target)
            return target
        if n>size:n=0
        args=['curl','--connect-timeout','24','-fsSL','--max-time','720',
              '--speed-time','72','--speed-limit','640','--no-buffer']
        if int(row['size'])>step or n:
            args+=['--range',f'{start+n}-{stop-1}']
        # Append only the missing bytes. This keeps progress on slow public
        # archive requests and a retry is still subjected to full SHA-256.
        with tmp.open('ab' if n else 'wb') as partial:
            ret=subprocess.run(args+[row['url']],stdout=partial,stderr=subprocess.PIPE)
        if tmp.stat().st_size==size:
            tmp.replace(target)
            return target
        print('retry',row['name'],start,ret.stderr.decode()[-100:].strip(),tmp.stat().st_size,flush=True)
        time.sleep(min(45,2**attempt))
    raise IOError(row['name']+' '+str(start))

def main():
    kinds=sys.argv[1:] or ['dgm1','dom1','geb3dlo','dop20','las']
    entries=sorted([r for r in catalog if r['kind'] in kinds],key=lambda r:(kinds.index(r['kind']),0 if '353_5578' in r['name'] or '352_5578' in r['name'] else 1,float(r['distance'])))
    step=16_000_000
    bad=[]
    with ThreadPoolExecutor(max_workers=int(os.getenv("PARALLEL","6"))) as executor:
        futures={}
        pieces={}
        for r in entries:
            if local(r): print('verified cached',r['name'],flush=True);continue
            pieces[r['name']]={}
            for start in range(0,int(r["size"]),step):
                futures[executor.submit(part,r,start,step)]=(r,start)
        for future in as_completed(futures):
            r,start=futures[future];name=r['name']
            try:pieces[name][start]=future.result()
            except Exception as exc:print("FAILED",exc,flush=True);bad.append(name);continue
            if len(pieces[name])==(int(r['size'])+step-1)//step:
                target=survey/name
                tmp=target.with_suffix('.verified')
                with tmp.open('wb') as dst:
                    for _,file in sorted(pieces[name].items()):
                        with file.open('rb') as src:shutil.copyfileobj(src,dst)
                if not ok(tmp,r):
                    bad.append(name)
                    print('wrong checksum',name,flush=True)
                    for f in pieces[name].values():f.unlink()
                    tmp.unlink()
                    continue
                tmp.replace(target)
                for f in pieces[name].values():f.unlink()
                print('verified',name,flush=True)
    if bad:raise SystemExit(str(sorted(set(bad))))
    print('Complete',len(entries),'files',sum(int(r['size']) for r in entries),'bytes',flush=True)

if __name__=='__main__':main()
