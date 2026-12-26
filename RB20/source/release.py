"""Build the two offline editions from the same complete circuit and vehicles."""
from pathlib import Path
import zipfile, argparse
root=Path(__file__).resolve().parents[2]
def package(name, game):
    out=root/'Play'/(name+'.html')
    out.parent.mkdir(exist_ok=True)
    out.write_text(game)
    with zipfile.ZipFile(out.with_suffix('.zip'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as archive:
        archive.write(out,arcname=out.name)
    with zipfile.ZipFile(out.with_suffix('.zip')) as archive:
        assert archive.namelist()==[out.name] and archive.read(out.name)==game.encode()
    print('Verified',out)

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--textures-only',action='store_true',help='Leave all existing game editions untouched.')
if not parser.parse_args().textures_only:
    game=(root/'index.html').read_text()
    package('W11',game)
    for old,new in [
        ('<title>VALE DOURADO — 1997</title>','<title>RB20 • Launch 2024 | Vale Dourado</title>'),
        ("const garageKey='vale-dourado.1997.garage';","const garageKey='vale-dourado.1997.garage.rb20';"),
        ('let selection=initialCar>=0?initialCar:3;','let selection=initialCar>=0?initialCar:4;')]:
        assert game.count(old)==1,old
        game=game.replace(old,new)
    package('RB20',game)

# Keep the texture masters available separately from the playable release.
vehicle=root/'RB20'
textures=vehicle/'textures'
files=sorted(textures.glob('*.png'))+[textures/'layout.json']
assert len(files)==34
archive_path=vehicle/'RB20-textures.zip'
notes="""# RB20 · 1 号车 · 2024 发布会涂装

33 张 PNG 原图分为 11 组，每组包含颜色、法线和材质数据。

- FrontWing.png 存放四层前翼的连续文字与斜纹碳纤维，颜色分辨率为 4096 × 4096，法线和材质贴图各为 2048 × 2048。
- Slick.png 使用 4096 × 768 像素记录整圈胎面，Sidewall.png 使用 2048 × 2048 像素记录胎侧。
- 基础颜色使用 sRGB。Body_L 和 Body_R 分别对应左侧和右侧车身。
- 后缀 _N 表示切线空间法线，按 OpenGL 方向读取。
- 后缀 _MR 表示合并贴图。绿色通道保存粗糙度，蓝色通道保存金属度。
- 其余六组用后缀 _R 单独记录粗糙度。Body_R 是右侧车身的颜色贴图。
- 法线、粗糙度和金属度按线性数据读取。
- layout.json 中的 MainL、MainR、FoilL、FoilR 属于 FrontWing.png，其余区域属于 Markings.png。文件记录了各区域的左上角横坐标、纵坐标、宽度与高度，单位为像素。

涂装依据公开照片重绘。各商标及标识的权利归相应权利人所有。
"""
with zipfile.ZipFile(archive_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as archive:
    archive.writestr('RB20-textures/README.md',notes)
    for f in files:
        archive.write(f,'RB20-textures/'+f.name)
with zipfile.ZipFile(archive_path) as archive:
    for f in files:
        assert archive.read('RB20-textures/'+f.name)==f.read_bytes()
print('Verified',archive_path)
