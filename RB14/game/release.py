"""Build Play/RB14.zip. Use one copy of the common engines and world data.

Only the playable game, its vehicle assets, the rendered Hall, the practice
sector and notices are shipped. Photos used to study the cars stay local.
"""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
import mmap
from pathlib import Path
import re
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from install import ROOT, digest, stamp
from standalone import CARS,NAMES

PLAY=ROOT/'Play'
WORK=ROOT/'RB14/work/game'
KAR=Path('Nordschleife/Karussell')
TRACK=KAR/'game'
SHARED=('engine','vd-woodland','vd-engines','vd-gloves','vd-materials','w11-data','rb20-data','mp421-data')
CREDITS=['Garage/CREDITS.md','Garage/THREE-LICENSE.txt','W14/CREDITS.md','W17/CREDITS.md','MAC26/CREDITS.md',
         'SF26/CREDITS.md','R26/source/assets/CREDITS.md','RB22/CREDITS.md','RB14/sources.html',
         'Circuit/source/vendor/meshoptimizer/LICENSE.md','LICENSE']
NOTICE="""Red Bull RB14  ·  2018  /  Vale Dourado

请完整解压，保留目录结构。在支持 WebGL 2 和 DecompressionStream 的浏览器里打开下列文件。

Play/RB14D.html       3 号 Disruptobull，白色标记光头胎
Play/RB14.html        33 号赛季版，黄色标记光头胎
Play/RB14-Race.html   3 号与 33 号同场正赛
Play/RB14-TV.html     两车同场观赛
Garage/index.html     选择赛道、车型或进入展厅
Hall/index.html       步行参观 14 辆展车
index.html            Vale Dourado 主游戏

按 P 返回赛道。按 W 加速，按 S 制动，使用 A 和 D 转向。按 C 切换机位，驾驶舱内按住 Z 查看仪表。
按住 X 请求电机助推。在高速直道符合游戏条件时按住 Shift 开启后翼 DRS，制动或转弯后自动关闭。
在发车位按 J 调整车手、圈数或观赛方式，按 V 切换赛车，按 U 进入 Karussell 练习段。
按 Esc 暂停。按 K 切换画质。按 H 隐藏或恢复界面。

注意许可。完整车库包含采用 CC BY-NC-SA 4.0 的模型和改编图像，仅供非商业使用。
请一并保留 RB14/sources.html、Garage/CREDITS.md、Hall/credits.html、LICENSE 和各项署名。
"""


def launcher(model,mode='studio'):
    key=model.lower()
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{NAMES[model]} · Vale Dourado</title>
<style>html{{color-scheme:dark;font:16px system-ui;background:#091020;text-align:center;padding:10vh 1rem}}a{{color:#9ad9ff}}</style>
<a href="../index.html#{key}-{mode}">{NAMES[model]}　/　打开游戏</a>
<script>
const hash=location.hash.slice(1);
const view=/^(grid|race|spectate|inspect|cockpit|pit|wing|tyre|driver|helmet|dashboard|service|tail|studio|left|right|front|rear|top|grove|forest)$/.test(hash)?hash:'{mode}';
location.replace('../index.html#{key}'+(view==='grid'?'':'-'+view))
</script></html>"""


def garage():
    source=(ROOT/'Garage/index.html').read_text()
    # Every photo album in the working repository is optional. The game
    # package always points at its own interactive inspection cameras.
    source=source.replace('../Nordschleife/Karussell/index.html','../Play/Karussell-Photo.html')
    source=source.replace('航片对比 ↗','赛道摄影 ↗')
    # The full Nordschleife has a separate distribution. Keep its hidden
    # status element for the track switcher without shipping dangling links.
    source=re.sub(r'<p id="ringInfo" hidden>.*?</p>','<p id="ringInfo" hidden></p>',source)
    source=source.replace("const full=!!document.querySelector('#intro a[href^=\"../Nordschleife/\"]');","const full=false;")
    source=source.replace('<a href="CREDITS.md">模型来源与授权</a>',
       '<a href="../RB14/sources.html">RB14 来源与许可</a>　<a href="CREDITS.md">全部车型授权</a>')
    i=source.index('${id==="rb14"')
    j=source.index('<a href="${path}-inspect">查看',i)
    return source[:i]+'''${["rb14d","rb14","rb22","sf26","w17","w14","mac26"].includes(id)?'<a href="'+path+'-studio">摄影棚</a>':""}'''+source[j:]


def adapt_script(body:bytes,key:str)->bytes:
    """Offer the same UTF-8 data to the two native offline loaders."""
    target='window.krHybridSource' if key.endswith('-data') else f'window.krRuntime["{key}"]'
    value='text' if key=='vd-woodland' else 'JSON.parse(text)'
    return (b'(()=>{const text='+json.dumps(body.decode(),ensure_ascii=True).encode()+
            f';const tag=document.getElementById("{key}");if(tag)tag.textContent=text;else {target}={value}}})();'.encode())


def share_assets(dst):
    parts=[]
    with (ROOT/'index.html').open('rb') as file,mmap.mmap(file.fileno(),0,access=mmap.ACCESS_READ) as raw:
        cursor=0
        for key in SHARED:
            a=raw.find(b'<script>' if key=='engine' else f'<script id="{key}"'.encode(),cursor)
            b=raw.find(b'>',a)+1
            end=raw.find(b'</script>',b)
            assert cursor<=a<b<=end
            body=raw[b:end]
            parts.append(raw[cursor:a])
            source=TRACK/'assets'/(key+'.js')
            original=(ROOT/source).read_bytes()
            # Never coalesce two assets using a name alone.
            if key=='engine':
                assert original==body
                data=body
            else:
                assert body in original
                parts.append(raw[a:b]+b'</script>')
                data=adapt_script(body,key)
            parts.append(f'<script src="{source.as_posix()}"></script>'.encode())
            cursor=end+len(b'</script>')
            (dst/source).parent.mkdir(exist_ok=True,parents=True)
            (dst/source).write_bytes(data)
        parts.append(raw[cursor:])
    (dst/'index.html').write_bytes(b''.join(parts))


def prepare(dst):
    dst.mkdir(exist_ok=True,parents=True)
    def write(name,text):
        f=dst/name
        f.parent.mkdir(exist_ok=True,parents=True)
        f.write_text(text)
    write('打开说明.txt',NOTICE)
    for name in NAMES:
        write('Play/'+name+'.html',launcher(name))
    for name,mode in [('RB14-Race','race'),('RB14-TV','spectate')]:
        write('Play/'+name+'.html',launcher('RB14D',mode))
    write('Garage/index.html',garage())
    write('Garage/CREDITS.md',(ROOT/'Garage/CREDITS.md').read_text().replace('../RB14/CREDITS.md','../RB14/sources.html'))
    # All photography included in the distribution comes from the game.
    script=(ROOT/TRACK/'assets/race.js').read_text()
    script=script.replace('../Nordschleife/Karussell/index.html','Karussell-Photo.html').replace('查看实测模型与航片','赛道摄影')
    write(TRACK/'assets/race.js',script)
    readme=(ROOT/TRACK/'README.md').read_text()
    guide=readme.split('## 测绘与物理')[0].replace('　[实测模型与航片](../index.html)','')
    guide=guide.replace('或航片页面','或赛道摄影').replace('RB22 和两辆 R26','RB22、两辆 RB14 和两辆 R26')
    credit=readme[readme.index('## 资料与署名'):]
    credit=credit.replace('[测绘与材质来源](../README.md#资料及授权) · ','')
    credit=credit.replace('[Vale Dourado 林地](../../../Circuit/woodland.md)','Vale Dourado 林地')
    write(TRACK/'README.md',guide+credit)
    share_assets(dst)


def source_files():
    files=[Path(s) for s in CREDITS+['Play/Race.html','Play/Spectate.html','Play/Hall.html',
           'Play/Karussell.html','Play/Karussell-Photo.html','Hall/index.html','Hall/gallery.js',
           'Hall/exhibit.css','Hall/credits.html','Hall/Gallery.jpg',
           'Hall/THREE-LICENSE.txt','Hall/MESHOPTIMIZER-LICENSE.txt']]
    files.extend(Path('Garage/data')/(n+'.js') for n in CARS)
    for directory,extensions in [('Garage/previews',{'.jpg'}),('Hall/plates',{'.webp'}),
                                  ('Hall/assets',{'.js','.png','.webp'}),(TRACK/'assets',{'.js'})]:
        for f in sorted((ROOT/directory).iterdir()):
            if f.is_file() and not f.name.startswith('.') and f.suffix in extensions:
                files.append(f.relative_to(ROOT))
    return files


def catalog(files):
    cars=json.loads((ROOT/'Hall/src/collection.json').read_text())
    keys={a['key'] for a in cars}
    assert len(keys)==14 and {'rb14','rb14d'}<=keys
    required=set()
    for key in keys:
        for suffix in ('-small','_portrait','_plan','_wing','_front','_cockpit','_tail'):
            required.add(Path('Hall/plates')/(key+suffix+'.webp'))
        for suffix in ('-detail.js','-hall.js','-shadow.png'):
            required.add(Path('Hall/assets')/(key+suffix))
    for name in ['Arrival','Balcony','East','Hall','Six','Timeline','Twins','West']:
        required.add(Path('Hall/plates')/(name+'.webp'))
    missing=required.difference(files)
    if missing:
        raise FileNotFoundError('Awaiting current Hall assets: '+str(sorted(str(p) for p in missing)))
    return sorted(keys)


def verify(zipfile):
    with ZipFile(zipfile) as z:
        names=z.namelist()
        assert len(set(names))==len(names)
        assert all(not p.startswith(('/', 'RB14/reference/', 'RB14/original/', 'RB14/work/')) and '..' not in Path(p).parts for p in names)
        assert all(Path(p).suffix.lower() not in {'.glb','.blend','.npz','.mov'} for p in names)
        manifest=z.read('SHA256SUMS').decode().strip().splitlines()
        assert len(manifest)==len(names)-1
        for row in manifest:
            checksum,name=row.split('  ',1)
            h=sha256()
            with z.open(name) as f:
                while data:=f.read(1024**2):h.update(data)
            assert h.hexdigest()==checksum,name
        keys=catalog({Path(p) for p in names})
        assert b'rb14d' in z.read('Hall/gallery.js')
        assert b'../RB14/sources.html' in z.read('Garage/index.html')
        assert b'../RB14/index.html' not in z.read('Garage/index.html')
        assert b'function makeRB14(' in z.read('index.html')
        return dict(entries=len(names),cars=keys,plates=sum(p.startswith('Hall/plates/') for p in names),
          expandedBytes=sum(i.file_size for i in z.infolist()),zipBytes=zipfile.stat().st_size,sha256=digest(zipfile))


def release():
    initial=source_files()
    catalog(set(initial))
    baseline={p:stamp(ROOT/p) for p in initial+[Path('index.html'),Path('Garage/index.html'),TRACK/'README.md']}
    archive=PLAY/'RB14.zip'
    with tempfile.TemporaryDirectory(prefix='.rb14-offline-',dir=PLAY) as folder:
        temp=Path(folder)
        dst=temp/'content'
        prepare(dst)
        paths={name:ROOT/name for name in initial}
        paths.update({f.relative_to(dst):f for f in dst.rglob('*') if f.is_file()})
        draft=temp/archive.name
        lines=[]
        with ZipFile(draft,'w',ZIP_DEFLATED,compresslevel=2) as z:
            for name,path in sorted(paths.items()):
                lines.append(digest(path)+'  '+name.as_posix()+'\n')
                z.write(path,name.as_posix(),compress_type=ZIP_STORED if name.suffix in ('.webp','.png','.jpg') else ZIP_DEFLATED,compresslevel=2)
            z.writestr('SHA256SUMS',''.join(lines))
        report=verify(draft)
        if any(stamp(ROOT/p)!=t for p,t in baseline.items()) or initial!=source_files():
            raise RuntimeError('Concurrent changes to the release. Run release.py again.')
        draft.replace(archive)
        (ROOT/'RB14/checks/game/archive.json').write_text(json.dumps(report,indent=2)+'\n')
        archive.with_suffix('.zip.sha256').write_text(report['sha256']+'  '+archive.name+'\n')
        print(json.dumps(report))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--check',action='store_true')
    group.add_argument('--probe',action='store_true',help='Test the shared game scripts in work/, without creating a ZIP.')
    a=parser.parse_args()
    if a.check:
        print(json.dumps(verify(PLAY/'RB14.zip')))
    elif a.probe:
        tmp=WORK/'archive-probe'
        prepare(tmp)
        for name in source_files():
            p=tmp/name
            if not p.exists():
                p.parent.mkdir(exist_ok=True,parents=True)
                p.symlink_to(ROOT/name)
        print(tmp)
    else:release()
