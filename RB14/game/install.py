"""Insert the two RB14 routes in the live offline game, preserving unrelated code.

The world packer is the only assembler for the shared vehicle, physics and
circuit modules. Use --check to verify a publication, --publish to commit it.
"""
import argparse
import hashlib
import mmap
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
DATA = ('rb14_shared', 'rb14_33', 'rb14_03')


def routes(js: str, garage: str) -> str:
    def once(before, after):
        nonlocal js
        if js.count(after) == 1:
            return
        if js.count(before) != 1:
            raise ValueError(f'Unexpected game launcher at {before!r}')
        js = js.replace(before, after)

    def insert(before, code):
        once(before, code + before)

    # The catalog is a single source of truth. Keep any independent changes
    # made outside the catalog and the dedicated RB14 factory entry.
    a, b = 'const additions=[', 'const importsPending='
    if js.count(a) != 1 or js.count(b) != 1:
        raise ValueError('Missing installed vehicle catalog')
    installed = js[js.index(a):js.index(b)]
    target = garage[garage.index(a):garage.index(b)]
    before = '\n'.join(line for line in target.split('\n')
                       if not line.lstrip().startswith(("['rb14'", "['rb14d'")))
    before = before.replace(',\n];','\n];')
    if installed not in (before, target):
        raise ValueError('Garage/source/cars.js and installed catalog have diverged')
    js = js.replace(installed, target)
    insert("if(spec[0]==='rb22')return makeRB22();",
           "if(rb14Key(spec[0]))return makeRB14(spec[0]);\n ")
    if '// RB14 car module begin' not in js:
        insert('// RB22 car module begin',
               '// RB14 car module begin\n// RB14 car module end\n')
    once('>赛车展厅　↗</a>', '>赛车展厅 · 14 辆　↗</a>')
    insert('p.w14?3.5904123:', 'p.rb14?3.55:')
    once("letters(c,s.gear<0?'R':s.gear||'N',", "letters(c,s.rb14&&!s.started?'N':s.gear<0?'R':s.gear||'N',")
    once('s.hybrid?9900+i*310:', 's.rb14?9400+i*336:s.hybrid?9900+i*310:')
    once("a[0]==='e20'?18700:12600,a[0]==='e20'?20000:16000",
         "a[0]==='e20'?18700:rb14Key(a[0])?12424:12600,a[0]==='e20'?20000:rb14Key(a[0])?15000:16000")
    insert("a[0]==='w14'?'2023", "rb14Key(a[0])?'2018  /  V6 HYBRID  /  8 SPEED':")
    once('selection>=4&&!s.r26&&!s.w14||', 'selection>=4&&!s.r26&&!s.w14&&!s.rb14||')
    for slot in ["find('inspectWing').innerHTML=", "find('inspectWing').title=",
                 'hint.lastElementChild.innerHTML=', 'setText(flap,']:
        once(slot+'s.w14?', slot+'s.rb14||s.w14?')
    once("lastElementChild.hidden=!(s.w14||", "lastElementChild.hidden=!(s.rb14||s.w14||")
    once("find('inspectWing').hidden=!(s.w14||", "find('inspectWing').hidden=!(s.rb14||s.w14||")
    once('studioButton.hidden=!s.sf26&&', 'studioButton.hidden=!s.rb14&&!s.sf26&&')
    once('if((s.sf26||s.w17||', 'if((s.rb14||s.sf26||s.w17||')
    once('if((!state.sf26&&!state.w17', 'if((!state.rb14&&!state.sf26&&!state.w17')
    once('if(!(state.w14||state.r26||', 'if(!(state.rb14||state.w14||state.r26||')
    insert("spec[0]==='rb22'?rb22Views():", 'rb14Key(spec[0])?rb14Views():')
    once('if(state.w14||state.r26){setView(', 'if(state.rb14||state.w14||state.r26){setView(')
    once('if(state.w14&&(part===7||', 'if((state.rb14||state.w14)&&(part===7||')
    once('const dist=state.w14&&part===7?', 'const dist=state.rb14&&part===7?.395:state.w14&&part===7?')
    insert('rb22View:i=>setView(i,true),', 'rb14View:i=>setView(i,true),rb14Part:()=>part,')
    once('tyre:()=>setView(state.sf26?', 'tyre:()=>setView(state.rb14?15:state.sf26?')
    insert(' if(w14Original)nextVehicle[', """ const rb14Start=carKeys.indexOf('rb14'),rb14End=carKeys.indexOf('rb14d');
 nextVehicle[rb14End]=nextVehicle[lastAudi];nextVehicle[lastAudi]=rb14Start;nextVehicle[rb14Start]=rb14End;
""")
    insert("rb22Link?carKeys.indexOf('rb22'):", 'rb14Link?carKeys.indexOf(rb14Link[1]):')
    insert("rb22Link?.[1]==='cockpit'||", "rb14Link?.[2]==='cockpit'||")
    insert("rb22Link?.[1]==='pit'||", "rb14Link?.[2]==='pit'||")
    insert('rb22Link||audiStart||garageLink', 'rb14Link||')
    once("if(model==='sf26'||model==='w17'||", "if(rb14Key(model)||model==='sf26'||model==='w17'||")
    insert('if(rb22Active())await prepareRB22();',
           'if(rb14Key(carKeys[selection]))await prepareRB14(carKeys[selection]);\n')
    insert("if(rb22Link?.[1]==='studio')", """if(rb14Link){
 const id=rb14Link[2];
 const angle={studio:0,left:1,right:18,front:3,rear:8,top:10,wing:11,tail:12,driver:6,helmet:13,dashboard:7,service:16};
 if(Object.hasOwn(angle,id)){
   inspection.toggle();inspection.rb14View(angle[id]);options.studio=true
 }
}
""")
    insert("if(key==='rb22'&&!rb22Asset){", """if(rb14Key(key)&&!rb14Assets.has(key)){
   const before=selection;audiSwitching=true;
   try{await selectRB14(key)}
   catch(e){console.error(e);return}
   finally{audiSwitching=false}
   if(before!==selection||grandPrix||(state.started&&!options.paused&&!options.watch))return
 }
 """)
    return js


def digest(path):
    with path.open('rb') as fh:
        h=hashlib.sha256()
        while data:=fh.read(1024*1024):
            h.update(data)
        return h.hexdigest()


def stamp(path):
    return path.stat().st_mtime_ns if path.is_file() else None


def assemble(root, publish, check):
    page = root/'index.html'
    target = page if publish or check else root/'.rb14-preview.html'
    source_stamp = stamp(page)
    garage = (root/'Garage/source/cars.js').read_text()
    ready = []
    for key in DATA:
        src = root/'RB14/work/game'/(key+'.js')
        dst = root/'Garage/data'/src.name
        if src.exists() and (not dst.exists() or digest(dst) != digest(src)):
            if check:
                raise ValueError(f'Outdated game data {dst}')
            ready.append((src,dst,stamp(dst)))
        elif not dst.exists():
            raise FileNotFoundError(f'Missing {src}. Run prepare.py and pack.cjs first.')
    with tempfile.TemporaryDirectory(prefix='.rb14-build-',dir=root) as tmp:
        tmp=Path(tmp)
        new=tmp/'index.html'
        with page.open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as data:
            mark=data.rfind(b'<script>')
            if mark==-1:
                raise ValueError('No game script')
            patched=routes(data[mark:].decode(),garage)
            assert routes(patched,garage)==patched, 'Duplicate route'
            with new.open('wb') as out:
                for start in range(0,mark,4*1024*1024):
                    out.write(data[start:min(mark,start+4*1024*1024)])
                out.write(patched.encode())
        subprocess.run([sys.executable,root/'Circuit/source/pack.py','--entry',new,'--js'],check=True)
        if check:
            assert digest(new)==digest(page), 'Game data differs from source'
            print('Verified both RB14 routes and data.')
            return
        for src,dst,_ in ready:
            shutil.copyfile(src,tmp/src.name)
        if stamp(page)!=source_stamp or any(stamp(dst)!=t for _,dst,t in ready):
            raise RuntimeError('Concurrent game build. Rerun install.py')
        for src,dst,_ in ready:
            (tmp/src.name).replace(dst)
        if not target.exists() or digest(new)!=digest(target):
            new.replace(target)
        print('Published' if publish else 'Preview',target,digest(target))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--publish',action='store_true')
    group.add_argument('--check',action='store_true')
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args()
    assemble(args.root.resolve(),args.publish,args.check)
