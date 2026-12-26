"""2026-12-26 · Codex。打包本机游戏快照、可编辑工程、重建输入及全部对照照片。"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from hashlib import sha256
from datetime import datetime
import json, re, sys

base=Path(__file__).resolve().parents[1]
top=base.parent
archive=top/'Play/W17.zip'
unpacked=base/'work/unpacked'


def digest(path):
    with path.open('rb') as src:
        h=sha256()
        for part in iter(lambda:src.read(2**20),b''):h.update(part)
    return h.hexdigest()


def garage():
    # 仅裁剪独立压缩包内指向包外展厅和其他车型图集的链接。保留全部可驾驶车辆。
    html=(top/'Garage/index.html').read_text(encoding='utf-8')
    html=re.sub(r'<a class="hallDoor".*?</a>\s*','',html,flags=re.S)
    html=re.sub(r'<a href="\.\./(?!W17/)[A-Za-z0-9_-]+/index\.html">图集</a>','',html)
    assert '../W17/index.html' in html
    return html.encode('utf-8')


def members():
    files={'index.html','Play/W17.html','Play/Race.html','LICENSE','Garage/CREDITS.md',
           'Garage/THREE-LICENSE.txt','Garage/models/mercedes_w17.glb','Garage/data/mercedes_w17.js',
           'Garage/source/cars.js','Hall/src/collection.json','W17/W17.blend','W17/W17.glb',
           'W17/index.html','W17/gallery.css','W17/gallery.js','W17/CREDITS.md','W17/HANDOFF.md',
           'W17/README.md','W17/work/full.glb','R26/source/assets/CREDITS.md','RB22/CREDITS.md'}
    for name in ('dynamics','acoustics','pitcrew','rendering','grandprix','raceui'):
        files.add('Circuit/source/'+name+'.js')
    for folder in ('Garage/previews','W17/previews','W17/reference','W17/checks','W17/source','W17/game','W17/textures'):
        files.update(p.relative_to(top).as_posix() for p in (top/folder).iterdir()
                     if p.is_file() and not p.name.startswith('.') and p.suffix not in ('.tmp','.bak'))
    # 从当前选车表读取在用数据，避免其他车型更新后仍装入其旧依赖。
    table=(top/'Garage/source/cars.js').read_text(encoding='utf-8').split('const additions=[')[1].split('];')[0]
    keys=re.findall(r"\['([\w-]+)','([\w-]+)'",table)
    assert dict(keys)['w17']=='mercedes_w17_detail' and len(keys)>=8
    for key,asset in keys:
        files.add('Garage/data/'+asset+'.js')
        assert (top/('Garage/previews/'+key+'.jpg')).is_file()
    for other in ('MAC26','W14','SF26','E20'):
        if (top/other/'CREDITS.md').exists() and other.lower() in dict(keys) and 'detail' in dict(keys)[other.lower()]:
            files.add(other+'/CREDITS.md')
    return sorted(files)


def build():
    files=members()
    stamps={f:(top/f).stat().st_mtime_ns for f in files}
    for name in ('W17/W17.blend','W17/W17.glb','Garage/data/mercedes_w17_detail.js'):
        assert (top/name).stat().st_size>10**7
    summary=('Mercedes-AMG W17 · 63 号　|　2026-12-26　Codex\n\n'
        '请完整解压后再打开。需要支持 WebGL 2 的现代浏览器。\n'
        '打开 Play/W17.html 进入摄影棚。P 返回赛道，W 加速，C 切换镜头，B 进站，J 正赛。\n'
        '打开 W17/index.html 查看可拖动对照页和原尺寸渲染。W17/README.md 说明重建及验收方式。\n'
        '可编辑工程 W17/W17.blend 已内嵌贴图。W17/W17.glb 为中立姿态。\n'
        '原车署名 Dave Love SketchFab，CC BY 4.0。详见 W17/CREDITS.md、Garage/CREDITS.md 和 LICENSE。\n'
        '同包车库含仅供非商业用途的 W14 和 E20。包内提供游戏与 W17 制作资料，不含完整展厅和其他赛车图集。\n')
    small={'Garage/index.html':garage(),'打开说明.txt':summary.encode('utf-8-sig')}
    hashes={name:digest(top/name) for name in files}
    hashes.update({k:sha256(v).hexdigest() for k,v in small.items()})
    manifest=''.join(f'{v}  {k}\n' for k,v in sorted(hashes.items()))
    part=archive.with_suffix('.zip.part')
    with ZipFile(part,'w',ZIP_DEFLATED,compresslevel=2,allowZip64=True) as z:
        for f in files:
            z.write(top/f,f,compress_type=ZIP_STORED if f.endswith(('.jpg','.png','.webp','.blend')) else ZIP_DEFLATED)
        for k,v in small.items():z.writestr(k,v)
        z.writestr('SHA256SUMS',manifest)
    assert all((top/f).stat().st_mtime_ns==v for f,v in stamps.items()),'装包时公共文件发生变化，重新读取后再打包'
    with ZipFile(part) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(hashes)+1
        assert z.read('index.html').count(b'function makeW17(remote=false)')==1
    part.replace(archive)
    (base/'SHA256SUMS').write_text(manifest,encoding='utf-8',newline='\n')
    print('ZIP OK',len(hashes)+1,archive.stat().st_size,digest(archive),flush=True)


def verify():
    unpacked.mkdir(exist_ok=True,parents=True)
    with ZipFile(archive) as z:
        assert z.testzip() is None
        members=z.namelist()
        assert len(set(members))==len(members)
        assert all('\\' not in n and '..' not in n.split('/') and not n.startswith('/') for n in members)
        z.extractall(unpacked)
    hashes={k:v for v,k in (line.split('  ',1) for line in (unpacked/'SHA256SUMS').read_text(encoding='utf-8').splitlines())}
    assert set(members)==set(hashes)|{'SHA256SUMS'}
    for name,expected in hashes.items():
        assert digest(unpacked/name)==expected,name
    for name in ('W17/W17.glb','W17/W17.blend','W17/index.html','Play/W17.html','Garage/data/mercedes_w17_detail.js'):
        assert digest(top/name)==hashes[name],name
    info=dict(time=datetime.now().astimezone().isoformat(),author='Codex',archive=archive.name,
              bytes=archive.stat().st_size,sha256=digest(archive),files=len(members),members_verified=len(hashes),
              crc_errors=0,unpacked_bytes=sum((unpacked/k).stat().st_size for k in members))
    (base/'work/archive.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    print('EXTRACT OK',json.dumps(info),flush=True)


if __name__=='__main__':
    if '--verify' not in sys.argv:build()
    if '--verify' in sys.argv or '--extract' in sys.argv:verify()
