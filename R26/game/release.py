"""Assemble the current driving game, two launchers, and its offline dependencies."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import os,tempfile,re,hashlib
root=Path(__file__).resolve().parents[2]
def sha(p):
 with p.open('rb') as f:
  h=hashlib.sha256()
  for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
  return h.digest()
def release():
 page=root/'index.html'
 manifest={}
 hashes={}
 with page.open('rb') as src:
  for line in src:
   if line.startswith(b'const additions='):break
  for line in src:
   if line.strip()==b'];':break
   row=re.search(rb"\['([^']+)','([^']+)'",line)
   if row:manifest[row[1].decode()]=row[2].decode()
 assert all(k in manifest for k in ('r26','r26-27'))
 paths=['index.html','Garage/index.html','Garage/THREE-LICENSE.txt','Garage/CREDITS.md','R26/source/assets/CREDITS.md']
 paths+=['Garage/data/'+name+'.js' for name in manifest.values()]
 paths+=['Garage/previews/'+k+'.jpg' for k in manifest if (root/('Garage/previews/'+k+'.jpg')).exists()]
 dest=root/'Play'/'R26.zip'
 with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
  out=Path(tmp)/dest.name
  with ZipFile(out,'w',ZIP_DEFLATED,compresslevel=2) as z:
   for p in paths:
    hashes[p]=sha(root/p)
    z.write(root/p,p)
   for launch in ('R26','R26-27'):
    data=(root/'Play'/(launch+'.html')).read_bytes().replace(b'../index.html',b'index.html')
    z.writestr(launch+'.html',data)
   z.writestr('使用说明.txt','请完整解压，保留 Garage 目录。\nR26.html 打开柏林发布版，R26-27.html 打开 27 号赛车。\nW 加速，S 制动，A 和 D 转向，C 切换视角。\n发车前按 V 换车，按 P 查看，按 J 进入正赛，按 B 练习进站。\n直线加速超过 120 km/h 后按住 Shift 降低前后翼阻力。按住 X 请求电动助推。\n两车共用游戏设定的动力参数，分别记录圈速。\n署名与许可见 Garage/CREDITS.md 和 R26/source/assets/CREDITS.md。\n')
  with ZipFile(out) as z:
   for name in z.namelist():
    h=hashlib.sha256()
    with z.open(name) as fh:
     for b in iter(lambda:fh.read(2**20),b''):h.update(b)
    if name in hashes:assert h.digest()==hashes[name] and sha(root/name)==hashes[name],name
   print(len(z.namelist()),'files verified')
  os.replace(out,dest)
 print(dest,dest.stat().st_size)
if __name__=='__main__':release()
