"""Assemble a local-only candidate. Work on copies of the shared files."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import hashlib,os,sys,json,re,stat,tempfile,shutil
base=Path(__file__).resolve().parents[1]
top=base.parent
work=base/'work'
staged=work/'release/SF26.zip'
final=top/'Play/SF26.zip'
dest=work/'Play/离线 验收'
staged.parent.mkdir(exist_ok=True,parents=True)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def replace(b,a,c):
    a=a.encode();c=c.encode()
    assert b.count(a)==1,(a,b.count(a))
    return b.replace(a,c)
def standalone(b):
    # The only runnable game document in the archive sits next to Garage.
    # Use its relative location even if an ancestor folder is named Play.
    return replace(b,r"(/\/Play\//.test(location.pathname)?'../':'')+'Garage/data/'","'Garage/data/'")
def offline(name,b):
    if name=='index.html':
        b=standalone(b)
        b=replace(b,'href="Hall/index.html" target="_blank" rel="noopener" title="WASD 步行 · 鼠标转向">赛车展厅　↗','href="SF26/index.html" target="_blank" rel="noopener" title="查看 SF-26 原车与重制版">SF-26 图集　↗')
    if name=='Garage/source/cars.js':b=standalone(b)
    if name=='SF26/index.html':
        a=b.index(b'<a id="zip"');c=b.index(b'</a>',a)+4
        link='<a id="zip" href="../SHA256SUMS" download><span>离线文件校验表<small>逐项核对模型、游戏、图集、录像和源码</small></span><i>SHA-256</i><svg><use href="#save"/></svg></a>'
        b=b[:a]+link.encode()+b[c:]
    if name=='Garage/index.html':
        a=b.index(b'<a class="hallDoor"');c=b.index(b'</a>',a)+4
        b=b[:a]+b[c:]
        b=replace(b,'<a href="../RB22/index.html">图集</a>','<a href="../RB22/CREDITS.md">来源</a>')
    return b
def names():
    files={'LICENSE','index.html','Garage/index.html','Garage/CREDITS.md','Garage/THREE-LICENSE.txt',
      'R26/source/assets/CREDITS.md','RB22/CREDITS.md','Garage/models/ferrari_sf26.glb',
      'SF26/SF26.blend','SF26/SF26.glb','SF26/index.html','SF26/README.md','SF26/CREDITS.md',
      'Play/Race.html','Garage/source/cars.js','Garage/source/loader.js'}
    release=json.loads((base/'checks/integration.json').read_text())
    for name in release['isolated']:
        files.add(name)
    files.update(release['shared'])
    for folder in ['SF26/checks','SF26/game','SF26/gallery','SF26/textures','SF26/source','SF26/previews']:
        for p in (top/folder).rglob('*'):
            if not p.is_file() or p.is_symlink():continue
            if any(s.startswith('.') or s in ('__pycache__','node_modules') for s in p.relative_to(top).parts):continue
            files.add(p.relative_to(top).as_posix())
    for p in (top/'Garage/data').glob('*.js'):
        if p.name!='rb22_2026.js':files.add(p.relative_to(top).as_posix())
    for p in (top/'Garage/previews').glob('*.jpg'):
        files.add(p.relative_to(top).as_posix())
    return sorted(files)
opening="""Ferrari SF-26  ·  44

请先完整解压，再用支持 WebGL 2 的桌面浏览器打开本地页面。

Play/SF26-Cockpit.html    驾驶舱起步
Play/SF26.html            环绕摄影棚
Play/SF26-Pit.html        进站练习
SF26/index.html           摄影棚成图、原车对比和游戏实录
SF26/SF26.blend           Blender 原生工程
SF26/SF26.glb             静止三维模型
SF26/README.md            操作与校验说明

按住 W 加速，S 制动，A 和 D 转向，Shift 调整翼片，X 请求额外电力。
静止时按 P 查看模型，L 切换灯光，G 查看前后翼，C 切换机位。
在驾驶舱按 Z 低头查看仪表。按 J 设置正赛。

原始模型作者为 Dave Love SketchFab，采用 CC BY 4.0 授权。
包内另含 VTX 的 W14、E20，遵守 CC BY-NC-SA 4.0，仅供非商业使用。
完整署名与改编说明见 SF26/CREDITS.md 和 Garage/CREDITS.md。
"""
def build():
    paths=names()
    recorded=json.loads((base/'checks/integration.json').read_text())
    agreed={**{k:v['after'] for k,v in recorded['shared'].items()},**recorded['isolated']}
    for k in ['geometry','bundle','media','blend','rebuild','helmet','isolation']:
        assert json.loads((base/'checks'/(k+'.json')).read_text())['passed'],k
    assert not json.loads((base/'checks/preserved.json').read_text())['changed']
    draft=staged.with_suffix('.tmp')
    hashes={};sources={}
    with ZipFile(draft,'w',ZIP_DEFLATED,compresslevel=2,allowZip64=True) as z:
        for name in paths:
            p=top/name
            assert not p.is_symlink() and p.resolve().is_relative_to(top)
            b=p.read_bytes();sources[name]=sha(b)
            if name in agreed:assert sources[name]==agreed[name],('Source changed, check current version',name)
            b=offline(name,b);hashes[name]=sha(b)
            method=ZIP_STORED if p.suffix.lower() in {'.png','.jpg','.mp4','.webp','.blend'} else ZIP_DEFLATED
            z.writestr(name,b,compress_type=method,compresslevel=2 if method==ZIP_DEFLATED else None)
            del b
        ins='打开说明.txt';z.writestr(ins,opening);hashes[ins]=sha(opening.encode())
        manifest=''.join(hashes[n]+'  '+n+'\n' for n in sorted(hashes))
        z.writestr('SHA256SUMS',manifest)
    draft.replace(staged)
    (staged.parent/'inputs.json').write_text(json.dumps(sources,indent=1))
    print('Built',staged,staged.stat().st_size,'bytes',len(hashes)+1,'members',flush=True)
def extract():
    # Only replace our own previous acceptance directory.
    if dest.is_symlink() or dest.parent.is_symlink():raise ValueError(dest)
    if dest.exists():
        assert (dest/'SHA256SUMS').is_file() and (dest/'SF26/index.html').is_file()
        assert dest.parent.resolve()==work.resolve()/'Play'
        shutil.rmtree(dest)
    dest.mkdir(exist_ok=False,parents=True)
    with ZipFile(staged) as z:
        assert len(z.namelist())==len(set(z.namelist()))
        assert z.testzip() is None
        for row in z.infolist():
            name=row.filename
            assert (dest/name).resolve().is_relative_to(dest.resolve()) and not stat.S_ISLNK(row.external_attr>>16)
            if name.endswith('.sh') and (name.startswith('SF26/game/') or name.startswith('SF26/source/')):
                z.extract(row,dest);(dest/name).chmod(0o755)
            else:z.extract(row,dest)
        hashes={name:value for value,name in (line.split('  ',1) for line in z.read('SHA256SUMS').decode().splitlines())}
        assert set(hashes)==set(z.namelist())-{'SHA256SUMS'}
        for name,value in hashes.items():assert digest(dest/name)==value,name
        checks=dict(members=len(z.namelist()),files_hashed=len(hashes),uncompressed_bytes=sum(s.file_size for s in z.infolist()),crc=True,sha256_all=True)
    for name in ['SF26/SF26.blend','SF26/SF26.glb','Garage/models/ferrari_sf26.glb','Garage/data/ferrari_sf26.js','Garage/data/ferrari_sf26_44.js']:
        assert hashes[name]==digest(top/name)
    checks.update(sha256=digest(staged),archive_bytes=staged.stat().st_size)
    (staged.parent/'verified.json').write_text(json.dumps(checks,indent=2));print('Extraction OK',checks,flush=True)
def publish():
    tested=json.loads((staged.parent/'verified.json').read_text())
    assert tested['sha256']==digest(staged)
    for k in ['links','entry','gallery','driving','pit','race','garage','geometry']:
        log=(staged.parent/(k+'.log')).read_text()
        assert 'OK' in log.splitlines()[-1],(k,log[-330:])
    for name,old in json.loads((staged.parent/'inputs.json').read_text()).items():
        assert digest(top/name)==old,('Changed after packaging',name)
    staged.replace(final)
    assert tested['sha256']==digest(final)
    (base/'SHA256SUMS').write_text(tested['sha256']+'  ../Play/SF26.zip\n')
    tested.update(tests=['links','entry','gallery','driving','pit','race','garage','geometry'])
    (base/'RELEASE.json').write_text(json.dumps(tested,indent=2))
    print('ZIP OK',final,tested['archive_bytes'],tested['sha256'])
if __name__=='__main__':
    if '--publish' in sys.argv:publish()
    elif '--extract' in sys.argv:extract()
    else:build();extract()
