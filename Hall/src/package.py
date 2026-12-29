"""Verify the browser delivery and archive just the resources the visitor needs."""
from pathlib import Path
from PIL import Image
import hashlib,zipfile,json,gzip,base64,struct,sys,os
H=Path(__file__).resolve().parents[1]
cars=json.loads((H/'src/collection.json').read_text())
cameras=json.loads((H/'src/cameras.json').read_text())
models=json.loads((H/'checks/payloads.json').read_text())
prefix='Vale-Dourado/'
def validate():
    collection={'plates':{},'model_files':{},'sizes':{}}
    assert len(cars)==14 and len(cameras)==8+6*len(cars)
    for k in cameras:
        f=H/'plates'/(k+'.webp')
        width=4096 if k in ('Hall','Arrival','Balcony') else (3200 if '_' not in k or k.endswith('_portrait') else 2560)
        with Image.open(f) as image:
            assert image.size==(width,round(width*9/16)),(k,width,image.size)
            image.load()
            assert image.convert('L').getextrema()[1]>125
            collection['plates'][k]=list(image.size)
            collection['sizes'][width]=1+collection['sizes'].get(width,0)
    for car in cars:
        key=car['key']
        with Image.open(H/'plates'/(key+'-small.webp')) as image:
            image.load();assert image.width>=600
        for quality in ('hall','detail'):
            stem=key+'-'+quality
            f=H/'assets'/(stem+'.js')
            encoded=f.read_bytes().split(b'"')[3]
            data=gzip.decompress(base64.b64decode(encoded,validate=True))
            magic,version,length,size,tag=struct.unpack('<5I',data[:20])
            assert magic==0x46546c67 and length==len(data) and version==2
            meta=json.loads(data[20:20+size])
            count=sum(meta['accessors'][p['indices']]['count']//3 for p in meta['meshes'][0]['primitives'])
            assert count==models[key][quality]['triangles']
            if quality=='detail':assert count==json.loads((H/'checks/geometry.json').read_text())[key]['triangles']
            collection['model_files'][stem]=count
    assert (H/'assets/room.js').stat().st_size>2000000
    (H/'checks/delivery.json').write_text(json.dumps(collection,indent=2))
    return collection
def package():
    report=validate()
    files=[H/n for n in ['index.html','gallery.js','exhibit.css','credits.html','README.md','Gallery.jpg','THREE-LICENSE.txt','MESHOPTIMIZER-LICENSE.txt']]
    files+=sorted((H/'assets').glob('*.js'))+sorted((H/'plates').glob('*.webp'))
    assert len(files)==17+9*len(cars),len(files)
    dest=H.parent/'Play'/'Vale-Dourado-Hall.zip'
    tmp=dest.with_suffix('.partial')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for file in files:z.write(file,prefix+file.relative_to(H).as_posix())
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
        assert set(z.namelist())=={prefix+f.relative_to(H).as_posix() for f in files}
        if os.getenv('EXTRACT'):z.extractall(os.environ['EXTRACT'])
    tmp.replace(dest)
    digest=hashlib.file_digest(dest.open('rb'),'sha256').hexdigest()
    print(report['sizes'],len(files),dest.name,dest.stat().st_size,digest)
    (H/'checks/archive.json').write_text(json.dumps(dict(name=dest.name,bytes=dest.stat().st_size,files=len(files),sha256=digest),indent=2))
if __name__=='__main__':package()
