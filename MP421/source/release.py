"""Build standalone, offline game editions without overwriting other vehicle sources."""
from pathlib import Path
import zipfile,sys,tempfile,os
root=Path(__file__).resolve().parents[2]
play=root/'Play'
play.mkdir(exist_ok=True)
stamp=(root/'index.html').stat().st_mtime_ns
game=(root/'index.html').read_bytes()
assert game.count(b'id="mp421-data"')==1
def build(name,document,member=None):
    html=name+'.html'
    member=member or html
    with tempfile.TemporaryDirectory(dir=play) as work:
        work=Path(work);f=work/html;z=f.with_suffix('.zip')
        if name!='ValeDourado':f.write_bytes(document)
        with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
            archive.writestr(member,document)
        with zipfile.ZipFile(z) as archive:
            assert archive.namelist()==[member] and archive.read(member)==document
        assert stamp==(root/'index.html').stat().st_mtime_ns,'Game was updated. Re-run release.'
        if f.exists():os.replace(f,play/f.name)
        os.replace(z,play/z.name)
    print('Verified',name,len(document),flush=True)
def edition(key,title,index):
    result=game
    for old,new in [
     ('<title>VALE DOURADO — 1997</title>',f'<title>{title} | Vale Dourado</title>'),
     ("const garageKey='vale-dourado.1997.garage';",f"const garageKey='vale-dourado.1997.garage.{key}';"),
     ('let selection=initialCar>=0?initialCar:3;',f'let selection=initialCar>=0?initialCar:{index};')]:
        assert result.count(old.encode())==1,old
        result=result.replace(old.encode(),new.encode())
    return result
from concurrent.futures import ThreadPoolExecutor
editions=[('MP421',edition('mp421','McLaren MP4-21 • 2006',5))]
if '--car-only' not in sys.argv:
    editions.extend([('W11',game),('RB20',edition('rb20','RB20 • Launch 2024',4)),('ValeDourado',game,'index.html')])
with ThreadPoolExecutor(max_workers=4) as pool:
    jobs=[pool.submit(build,*record) for record in editions]
    for job in jobs:job.result()
car=root/'MP421'
files=sorted((car/'textures').glob('*.png'))+[car/'textures/layout.json']
assert len(files)==37
with zipfile.ZipFile(car/'MP421-textures.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for f in files:archive.write(f,'MP421-textures/'+f.name)
with zipfile.ZipFile(car/'MP421-textures.zip') as archive:
    for f in files:assert archive.read('MP421-textures/'+f.name)==f.read_bytes()
print('Verified MP421-textures.zip')
