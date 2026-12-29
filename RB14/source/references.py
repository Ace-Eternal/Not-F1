"""Retrieve selected race photos with Wikimedia file page attribution."""
import re,hashlib,subprocess,concurrent.futures,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def get(file):
 key=hashlib.md5(file.encode()).hexdigest()
 url=f'https://upload.wikimedia.org/wikipedia/commons/{key[0]}/{key[:2]}/{file}'
 dest=root/'reference'/file
 if not dest.exists():subprocess.run(['curl','--connect-timeout','12','--max-time','100','--retry-all-errors','--retry','2','-LfsS',url,'-o',str(dest)],check=True)
 from PIL import Image
 with Image.open(dest) as image:image.verify()
 return {'file':file,'source':url,'credit':'https://commons.wikimedia.org/wiki/File:'+file}
if __name__=='__main__':
 selection=re.findall('href="/wiki/File:([^"]+jpg)',(root/'work/wikicars').read_text())
 files=list(dict.fromkeys(f for f in selection if ('Spanish' in f or 'Chinese' in f or 'Red_Bull_Racing_F1_Team' in f or 'US_Grand' in f or 'Testing_Barcelona' in f)))
 result=[]
 with concurrent.futures.ThreadPoolExecutor(2) as pool:
    for f in concurrent.futures.as_completed([pool.submit(get,n) for n in files]):
        if not f.exception():result.append(f.result())
 (root/'reference/commons.json').write_text(json.dumps(result,indent=2))
