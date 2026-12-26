"""2026-12-26 · Codex。装配当前主游戏快照、可编辑工程、原始素材和逐项验证记录。"""
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

root = Path(__file__).resolve().parents[1]
top = root.parent
archive = top / 'Play/MAC26.zip'
manifest_name = 'SHA256SUMS'


def digest(path):
    h = sha256()
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1048576), b''):
            h.update(data)
    return h.hexdigest()


def contents():
    names = {
        'index.html', 'LICENSE', 'Play/MAC26.html', 'Play/Race.html',
        'Garage/index.html', 'Garage/THREE-LICENSE.txt', 'Garage/CREDITS.md',
        'Garage/models/cadillac_mac26.glb', 'Garage/source/cars.js', 'Hall/src/collection.json',
        'MAC26/MAC26.blend', 'MAC26/MAC26.glb', 'MAC26/index.html', 'MAC26/work/full.glb',
        'MAC26/README.md', 'MAC26/CREDITS.md', 'MAC26/HANDOFF.md', 'R26/source/assets/CREDITS.md'
    }
    for model in ('W17', 'W14', 'RB22', 'RB20', 'E20', 'SF26'):
        credit = model + '/CREDITS.md'
        if (top / credit).is_file():
            names.add(credit)
    for name in ('dynamics', 'acoustics', 'camera', 'pitcrew', 'pitmap', 'rendering', 'grandprix', 'raceui'):
        names.add('Circuit/source/' + name + '.js')
    # 读取本次发布实际使用的选择表，另带原车通用资源与已经启用的车型回退资源。
    code = (top / 'Garage/source/cars.js').read_text(encoding='utf8')
    table = code.split('const additions=[')[1].split('];')[0]
    cars = dict(re.findall(r"\['([\w-]+)','([\w-]+)'", table))
    assert cars.get('mac26') == 'cadillac_mac26_detail' and len(cars) >= 8
    for key, asset in cars.items():
        names.add('Garage/data/' + asset + '.js')
        names.add('Garage/previews/' + key + '.jpg')
    names.add('Garage/data/cadillac_mac26.js')
    if 'mercedes_w14_detail' in code:
        names.add('Garage/data/mercedes_w14.js')
    for sub in ('previews', 'previews/game', 'reference', 'reference/game', 'textures', 'source', 'game'):
        for file in (root / sub).iterdir():
            if file.is_file() and not file.name.startswith('.') and file.suffix in (
                '.js', '.cjs', '.json', '.py', '.ps1', '.md', '.txt', '.png', '.jpg'
            ):
                names.add(file.relative_to(top).as_posix())
    for k in ('asset', 'axles', 'blend', 'calibration', 'clearance', 'geometry', 'lap', 'lod', 'maps', 'publish', 'seats'):
        names.add('MAC26/checks/' + k + '.json')
    for k in ('parts.csv', 'parts.log', 'REPORT.md', 'check.log', 'clearance.log', 'geometry.log', 'validate.log',
              'pack.log', 'bake.log', 'unit.log', 'entry.log', 'race.log', 'road.log', 'smoke.log', 'pit.log',
              'lap.log', 'detail.log', 'gallery.log', 'original.log', 'beauty.log', 'active.log', 'turn.log',
              'before.log', 'after.log', 'remastered.log'):
        names.add('MAC26/checks/' + k)
    missing = [name for name in names if not (top / name).is_file()]
    if missing:
        raise FileNotFoundError(missing)
    return sorted(names)


def special(name):
    # 离线包不附带独立步行展厅和其他车的图集，改为指向随包提供的选车页。
    if name == 'index.html':
        raw = (top / name).read_bytes()
        assert raw.count(b'function makeMAC26(remote=false)') == 1
        assert raw.count(b'// MAC26 car module begin') == 1
        assert b'window.checkMAC=' not in raw and b'window.macLap=' not in raw
        before = 'href="Hall/index.html" target="_blank" rel="noopener" title="WASD 步行 · 鼠标转向">赛车展厅　↗</a>'
        after = 'href="Garage/index.html" target="_blank" rel="noopener" title="查看与驾驶赛车">选择赛车　↗</a>'
        raw = raw.replace(before.encode(), after.encode())
        assert b'Hall/index.html' not in raw
        return raw
    if name == 'Garage/index.html':
        text = (top / name).read_text(encoding='utf8')
        text = re.sub(r'<a class="hallDoor".*?</a>\s*', '', text, flags=re.S)
        text = re.sub(r'<a href="\.\./(?!MAC26/)[\w-]+/index\.html">图集</a>', '', text)
        assert '../MAC26/index.html' in text
        return text.encode()
    if name.endswith('.log'):
        log = (top / name).read_text(encoding='utf-8-sig')
        return log.replace(str(top), '.').replace(top.as_posix(), '.').encode()
    return None


def build():
    files = contents()
    stamps = {f: (top / f).stat().st_mtime_ns for f in files}
    note = (
        'Cadillac MAC-26 · 11 号　/　Vale Dourado\r\n'
        '2026-12-26 · Codex\r\n\r\n'
        '请先完整解压，保持所有文件夹的相对位置。\r\n'
        '用桌面 Chrome 或 Edge 打开 Play/MAC26.html 进入摄影棚。P 返回赛道，W 加速，C 切换视角。\r\n'
        '图集和对照在 MAC26/index.html，可编辑工程和中立模型在 MAC26 文件夹。\r\n'
        '说明、检查结果及重建步骤分别在 MAC26/README.md、MAC26/checks/REPORT.md 与 MAC26/source/BUILD.md。\r\n'
        '此包保留选车功能，不含步行展厅与其他车型图集。游戏和图集运行无需联网或安装开发工具。\r\n'
        '原车 Dave Love SketchFab，CC BY 4.0。车库另含仅限非商业用途的 W14、E20。\r\n'
        '授权和改编记录见 Garage/CREDITS.md、MAC26/CREDITS.md、LICENSE 及各车型署名。\r\n'
    ).encode('utf-8-sig')
    hashes = {'打开说明.txt': sha256(note).hexdigest()}
    temp = archive.with_suffix('.zip.part')
    with ZipFile(temp, 'w', ZIP_DEFLATED, compresslevel=2, allowZip64=True) as z:
        for name in files:
            content = special(name)
            if content is not None:
                hashes[name] = sha256(content).hexdigest()
                z.writestr(name, content)
                del content
            else:
                path = top / name
                hashes[name] = digest(path)
                mode = ZIP_STORED if name.lower().endswith(('.png', '.jpg', '.blend')) else ZIP_DEFLATED
                z.write(path, name, compress_type=mode)
        z.writestr('打开说明.txt', note)
        manifest = ''.join(f'{v}  {name}\n' for name, v in sorted(hashes.items()))
        z.writestr(manifest_name, manifest)
    changed = [name for name in files if stamps[name] != (top / name).stat().st_mtime_ns]
    if changed:
        raise RuntimeError(f'装包中有源文件变化，需要重新读取 {changed}')
    with ZipFile(temp) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == set(hashes) | {manifest_name}
        assert len(z.namelist()) == len(hashes) + 1
    temp.replace(archive)
    (root / manifest_name).write_text(manifest, encoding='utf8', newline='\n')
    summary = digest(archive)
    archive.with_suffix('.zip.sha256').write_text(summary + '  MAC26.zip\n', encoding='ascii')
    print('ZIP OK', len(hashes) + 1, archive.stat().st_size, summary, flush=True)

def unpack():
    checksum = archive.with_suffix('.zip.sha256').read_text(encoding='ascii').split()[0]
    assert digest(archive) == checksum
    out = root / 'work/unpacked'
    if out.exists():
        out = root / 'work' / ('unpacked-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    out.mkdir(parents=True)
    with ZipFile(archive) as z:
        z.extractall(out)
        expected = {line[66:]: line[:64] for line in z.read(manifest_name).decode().splitlines()}
        assert set(z.namelist()) == set(expected) | {manifest_name}
    actual = {p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()}
    assert actual == set(expected) | {manifest_name}
    for name, value in expected.items():
        if digest(out / name) != value:
            raise ValueError('解压校验失败 ' + name)
    assert (out / manifest_name).read_bytes() == (root / manifest_name).read_bytes()
    report = dict(time=datetime.now().astimezone().isoformat(), by='Codex', bytes=archive.stat().st_size,
                  sha256=checksum, archive_members=len(actual), match=len(expected),
                  extracted=out.relative_to(root).as_posix())
    (root / 'checks/package.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    print('UNPACK OK', len(expected), 'hashes', out, flush=True)


if __name__ == '__main__':
    if '--unpack' in sys.argv:
        unpack()
    else:
        build()
