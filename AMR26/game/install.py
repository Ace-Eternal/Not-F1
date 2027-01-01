"""2026-12-26 · Codex。按 R26 的分段方式更新本地游戏，保留页面的其他车辆及所有内嵌资源。"""
import hashlib
import re
import sys
from pathlib import Path

game = Path(__file__).resolve().parent
car = game.parent
root = car.parent
work = car / 'work'
entry = root / 'index.html'


def read(path):
    return path.read_text(encoding='utf-8').strip()


def replace_once(text, old, new):
    if new in text:
        return text
    if text.count(old) != 1:
        raise ValueError(f'游戏入口标记不唯一 {old} × {text.count(old)}')
    return text.replace(old, new)


def module():
    # 游戏内置 Three.js。沿用展厅的图形与仪表函数，赛道使用自己的反射调度器。
    instruments = read(car / 'viewer/instruments.js')
    studio = read(car / 'viewer/studio.js')
    ui = instruments[instruments.index('const mint='):instruments.index('export function mirrors(')]
    ui += studio[studio.index('export function ground('):studio.index('export function optimise(')]
    reuse = 'const amr26Viewer=(()=>{\nconst T=THREE;\n' + ui.replace('export function ', 'function ')
    reuse += '\nreturn {instruments,ground}\n})();'
    return '\n'.join([reuse, read(game / 'pilot.js'), read(game / 'vehicle.js')])


def build(src):
    start, finish = '// AMR26 car module begin', '// AMR26 car module end'
    if start not in src:
        src = replace_once(src, '// Audi R26 end', '// Audi R26 end\n' + start + '\n' + finish)
    src = src[:src.index(start)+len(start)] + '\n' + module() + '\n' + src[src.index(finish):]
    # 与现有车库和赛道构建工具共用源文件。只允许变更与本车有关的行。
    def sync(left, right, path):
        import difflib
        nonlocal src
        i = src.index(left) + len(left)
        j = src.index(right, i)
        old, new = src[i:j].strip(), read(path)
        if path.name == 'cars.js':
            old = old[old.index('// key, source, display, year,'):]
        before, after = old.splitlines(), new.splitlines()
        for tag, a, b, c, d in difflib.SequenceMatcher(None, before, after, autojunk=False).get_opcodes():
            if tag == 'equal':
                continue
            changes = '\n'.join(before[a:b] + after[c:d])
            if not re.search(r'\bamr\b|amr26', changes, re.I):
                raise ValueError(f'{path.name} 检测到其他变更，先核对再更新 {changes[:120]}')
        src = src[:i] + src[i:j].replace(old, new) + src[j:]
    for name in ('dynamics','acoustics','camera','pitcrew','pitmap','grandprix','raceui'):
        sync('// VD:' + name + '\n', '// /VD:' + name, root/'Circuit/source'/f'{name}.js')
    sync('// Garage additions begin', '// Garage additions end', root/'Garage/source/cars.js')
    edits = [
        ('p.sf26?1.28:p.r26?1.47:', 'p.amr26?1.28:p.sf26?1.28:p.r26?1.47:'),
        ('p.sf26?3.532977:p.r26?3.4:', 'p.amr26?3.398967:p.sf26?3.532977:p.r26?3.4:'),
        ('const initialCar=sf26Link?', "const initialCar=amr26Link?carKeys.indexOf('amr26'):sf26Link?"),
        ('if(sf26Link||w17Link||', 'if(amr26Link||sf26Link||w17Link||'),
        ("if(model==='sf26'||model==='w17'", "if(model==='amr26'||model==='sf26'||model==='w17'"),
        ("view:sf26Link?.[1]==='cockpit'", "view:amr26Link?.[1]==='cockpit'||sf26Link?.[1]==='cockpit'"),
        ("if(sf26Link?.[1]==='pit'||", "if(amr26Link?.[1]==='pit'||sf26Link?.[1]==='pit'||"),
        ('if(w17Active())await prepareW17();', "if(carKeys[selection]==='amr26')await prepareAMR26();\nif(w17Active())await prepareW17();"),
        ('if(audiKey(key)&&!audiAssets.has(key)){', """if(key==='amr26'&&!amr26Asset){
   const current=selection;
   if(!await selectAMR26()||current!==selection||grandPrix||(state.started&&!options.paused&&!options.watch))return;
 }
 if(audiKey(key)&&!audiAssets.has(key)){"""),
        ('if(w14Original)nextVehicle[', """const astonIndex=carKeys.indexOf('amr26');
 nextVehicle[astonIndex]=nextVehicle[lastAudi];nextVehicle[lastAudi]=astonIndex;
 if(w14Original)nextVehicle["""),
        ("views.push(spec[0]==='sf26'?", "views.push(spec[0]==='amr26'?amr26Views():spec[0]==='sf26'?"),
        ("a[0]==='rb22'||audiKey", "a[0]==='amr26'||a[0]==='rb22'||audiKey"),
        ("studioButton.hidden=!s.sf26", "studioButton.hidden=!s.amr26&&!s.sf26"),
        ("if((s.sf26||s.w17||s.mac26", "if((s.amr26||s.sf26||s.w17||s.mac26"),
        ("if((!state.sf26&&!state.w17", "if((!state.amr26&&!state.sf26&&!state.w17"),
        ("if(state.w17&&options.inspect&&options.studio){", """if(state.amr26&&options.inspect&&options.studio){
   (amr26Studio??=makeW17Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.w17&&options.inspect&&options.studio){"""),
        ("if(state.sf26&&(part===7||n===7))cut=true;", "if((state.amr26||state.sf26)&&(part===7||n===7))cut=true;"),
        ('const dist=state.w14&&part===7?', 'const dist=state.amr26&&part===7?.315:state.w14&&part===7?'),
        ('return {toggle,orbit,stop,sf26View:', 'return {toggle,orbit,stop,amr26View:i=>setView(i,true),sf26View:'),
        ("if(w17Link?.[1]==='studio'){", """if(amr26Link?.[1]==='studio'){inspection.toggle();options.studio=true}
if(amr26Link&&['wing','tyre','tail','controls'].includes(amr26Link[1])){
 inspection.toggle();inspection.amr26View({wing:11,tyre:15,tail:12,controls:7}[amr26Link[1]])
}
if(w17Link?.[1]==='studio'){"""),
    ]
    for old, new in edits:
        src = replace_once(src, old, new)
    return src


def install():
    publish = '--publish' in sys.argv
    snapshot = entry.stat()
    chunks, lines = [], []
    with entry.open('rb') as source:
        for line in source:
            if len(line)>200000:
                lines.append(f'@@AMRDATA{len(chunks)}@@\n')
                chunks.append(line)
            else:
                lines.append(line.decode('utf-8'))
    original = ''.join(lines)
    text = build(original)
    assert build(text) == text
    if not publish:
        text = replace_once(text, '<head>', '<head><base href="../../">')
        if (game/'probe.js').exists():
            text = replace_once(text, 'tick(0);', read(game/'probe.js') + '\ntick(0);')
    temp = work / 'amr26-install.tmp'
    target = entry if publish else work / 'game-preview.html'
    with temp.open('wb') as output:
        for part in re.split(r'(@@AMRDATA\d+@@\n)', text):
            output.write(chunks[int(part[9:-3])] if part.startswith('@@AMRDATA') else part.encode())
    if entry.stat().st_mtime_ns != snapshot.st_mtime_ns:
        raise RuntimeError('游戏入口已被其他会话更新，请以新文件重新生成')
    if not (root/'Garage/data/aston_martin_amr26_14.js').is_file():
        raise FileNotFoundError('请先执行 node AMR26/game/pack.cjs 并安装 AMR26 数据文件')
    if publish and original==text:
        print('入口已同步')
        temp.unlink()
    else:
        temp.replace(target)
    print(target, target.stat().st_size, 'bytes, preserved', len(chunks), 'blocks', sum(map(len,chunks)), 'bytes')
    with target.open('rb') as stream:
        print('SHA256',hashlib.file_digest(stream, 'sha256').hexdigest())


if __name__ == '__main__':
    install()
