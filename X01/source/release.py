"""Build and validate offline copies. All editions keep the complete roster."""
from pathlib import Path
import tempfile,zipfile,sys,os
root=Path(__file__).resolve().parents[2]
play=root/'Play'
source=(root/'index.html').read_bytes()
def build(name,title,index,alias):
    data=source
    entry=name+'.html'
    if index!=3:
        pairs=[('<title>VALE DOURADO — 1997</title>','<title>'+title+' | Vale Dourado</title>'),
               ("const garageKey='vale-dourado.1997.garage';","const garageKey='vale-dourado.1997.garage."+alias+"';"),
               ('let selection=initialCar>=0?initialCar:3;','let selection=initialCar>=0?initialCar:'+str(index)+';')]
        if index==6:
            pairs.append(("const x01Start=", """// Start in the reference lens. W moves directly to the grid.
if(!location.hash)try{history.replaceState(null,'','#x01-photo')}catch{location.hash='x01-photo'}
const x01Start="""))
        for old,new in pairs:
            assert data.count(old.encode())==1,old
            data=data.replace(old.encode(),new.encode())
    if name=='ValeDourado':entry='index.html'
    with tempfile.TemporaryDirectory(dir=play) as work:
        page=Path(work)/entry
        package=page.with_suffix('.zip')
        page.write_bytes(data)
        with zipfile.ZipFile(package,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            z.write(page,entry)
        with zipfile.ZipFile(package) as z:
            assert z.namelist()==[entry] and z.read(entry)==data
        assert (root/'index.html').stat().st_size==len(source)
        if name!='ValeDourado':os.replace(page,play/entry)
        os.replace(package,play/(name+'.zip'))
    print('Verified',name,len(data),flush=True)
build('X01','UNO X-01 Unlimited • 01',6,'x01')
if '--all' in sys.argv:
    for model,title,index in [('ValeDourado','',3),('W11','',3),('RB20','RB20 • Launch 2024',4),('MP421','McLaren MP4-21 • 2006',5)]:
        build(model,title,index,model.lower())
