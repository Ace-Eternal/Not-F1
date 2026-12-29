#!/usr/bin/env python3
"""Restore Not-F1 release assets; only Python 3.9+ standard library required."""
import argparse, concurrent.futures, hashlib, json, os, shutil, sys, tempfile, time
import urllib.request, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / 'project-assets.json'
BASE = 'https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/'
UPDATE = BASE.replace('project-assets-v1/', 'project-assets-v2/')
BLOCK = 1024 * 1024
KAR_SHARED = 'Nordschleife/Karussell/game/assets'
KAR_COVER = 'Nordschleife/Karussell/previews/Karussell-1.png'
KAR_FROM_PAGE = {KAR_SHARED+'/'+name+'.js' for name in (
    'engine','w11-data','rb20-data','mp421-data','vd-woodland','vd-engines','vd-gloves','vd-materials')}

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(BLOCK), b''):
            h.update(block)
    return h.hexdigest()

def safe(root, name):
    p = root / name
    if Path(name).is_absolute() or '..' in Path(name).parts or root not in p.resolve().parents or p.is_symlink():
        raise ValueError('Unsafe path: '+name)
    return p

def track_menu(page, row):
    from Circuit.source.game_script import with_karussell
    if hashlib.sha256(page).hexdigest() != row['base_sha256']:
        raise ValueError('Unexpected Vale Dourado base page')
    result = with_karussell(page)
    if len(result) != row['size'] or hashlib.sha256(result).hexdigest() != row['sha256']:
        raise ValueError('Invalid Karussell menu build')
    return result

def install_menu(path, row):
    # Only the byte-identical previous release is eligible for a local upgrade.
    stamp = path.stat().st_mtime_ns
    content = track_menu(path.read_bytes(), row)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(content)
            f.close()
            tmp.chmod(path.stat().st_mode & 0o777)
            if path.stat().st_mtime_ns != stamp or digest(path) != row['base_sha256']:
                raise RuntimeError('Local game changed during upgrade')
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)

def extract_shared(rows):
    # The published Vale page already contains the renderer, driver and car files.
    # Reuse the exact bytes instead of downloading a second set of release parts.
    from Nordschleife.Karussell.game.source.share import assets
    def emit(path, data):
        row = rows.get(path.name)
        if row is None:return
        dest = safe(ROOT,row['path'])
        if len(data)!=row['size'] or hashlib.sha256(data).hexdigest()!=row['sha256']:
            raise ValueError('Incorrect shared file: '+row['path'])
        dest.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
            tmp=Path(f.name)
            try:
                f.write(data)
                f.close()
                tmp.chmod(row['mode']&0o777)
                if dest.exists():raise FileExistsError(dest)
                tmp.replace(dest)
            finally:
                tmp.unlink(missing_ok=True)
        rows.pop(path.name)
    assets(ROOT/'index.html',emit)
    if rows:raise ValueError('Missing shared files: '+str(list(rows)))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', nargs='*', help='Optional paths, such as W17 Garage/previews')
    parser.add_argument('--game', action='store_true', help='All playable tracks, car packs and garage previews')
    parser.add_argument('--verify', action='store_true', help='Check selected files without downloading')
    parser.add_argument('--cache', type=Path, default=ROOT/'.asset-cache')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--offline', action='store_true', help='Use only previously downloaded parts')
    parser.add_argument('--keep', action='store_true', help='Keep downloaded files after success')
    parser.add_argument('--list', action='store_true', help='List selected resources and exit')
    opts = parser.parse_args()
    cache = opts.cache.resolve()
    if not 1 <= opts.workers <= 12:
        parser.error('Choose 1–12 workers')
    data = json.loads(MANIFEST.read_text(encoding='utf-8'))
    pieces = data['pieces']
    prefixes = [str(Path(p).as_posix()).rstrip('/') for p in opts.paths]
    if opts.game:
        prefixes.extend(['index.html','Garage/data','Garage/previews',KAR_SHARED,KAR_COVER])
    rows = [r for r in data['files'] if not prefixes or any(r['path']==p or r['path'].startswith(p+'/') for p in prefixes)]
    if not rows:
        parser.error('No matching resources')
    if opts.list:
        for r in rows:print(r['path'],r['size'])
        return
    pending,conflicts=[],[]
    for r in rows:
        p = safe(ROOT,r['path'])
        if not p.exists():pending.append(r)
        elif not p.is_file() or p.stat().st_size!=r['size'] or digest(p)!=r['sha256']:
            if (not opts.verify and r.get('transform')=='karussell' and
                    p.is_file() and digest(p)==r['base_sha256']):
                install_menu(p,r)
                print('Updated track menu:',r['path'])
            else: conflicts.append(r['path'])
    for name in conflicts:print('Local changes preserved:',name,file=sys.stderr)
    if opts.verify:
        for r in pending:print('Missing:',r['path'],file=sys.stderr)
        print(len(rows)-len(pending)-len(conflicts),'of',len(rows),'verified')
        return int(bool(pending or conflicts))
    if not pending:return int(bool(conflicts))
    shared={}
    if opts.game and 'index.html' not in conflicts:
        shared={Path(r['path']).name:r for r in pending if r['path'] in KAR_FROM_PAGE}
        pending=[r for r in pending if r['path'] not in KAR_FROM_PAGE]
    parts = sorted({pieces[h][0] for r in pending for h in r['chunks']})
    cache.mkdir(exist_ok=True,parents=True)
    print(len(pending),'files,',len(parts),'parts,',sum(data['parts'][n][0] for n in parts),'bytes before cache',flush=True)
    def download(name):
        size,sha=data['parts'][name]
        dest=safe(cache,name)
        if dest.is_file() and dest.stat().st_size==size and digest(dest)==sha:return None
        if opts.offline or dest.exists():raise ValueError('Missing or invalid cached part: '+name)
        for trial in range(5):
            try:
                with tempfile.NamedTemporaryFile(dir=cache,delete=False) as f:
                    tmp=Path(f.name)
                    base = UPDATE if name.startswith('v2-') or (name.endswith('.zip') and name not in data.get('raw_parts', ())) else BASE
                    with urllib.request.urlopen(base+name,timeout=180) as response:
                        shutil.copyfileobj(response,f,BLOCK)
                if tmp.stat().st_size!=size or digest(tmp)!=sha:raise ValueError('Digest mismatch: '+name)
                tmp.replace(dest)
                print('Verified',name,flush=True)
                return dest
            except Exception:
                if trial==4:raise
                time.sleep(2**trial)
            finally:
                if 'tmp' in locals() and tmp.exists():tmp.unlink()
    with concurrent.futures.ThreadPoolExecutor(opts.workers) as pool:
        fresh=list(pool.map(download,parts))
    for r in pending:
        dest=safe(ROOT,r['path'])
        dest.parent.mkdir(exist_ok=True,parents=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
            tmp=Path(f.name)
            try:
                for h in r['chunks']:
                    part,off,size=pieces[h]
                    # 独立离线包直接按流复制，避免将整个压缩包读入内存。
                    if part.endswith('.zip') and part not in data.get('raw_parts', ()):
                        with safe(cache,part).open('rb') as src:
                            shutil.copyfileobj(src,f,BLOCK)
                        continue
                    with safe(cache,part).open('rb') as src:
                        src.seek(off);block=src.read(size)
                    if part in data.get('raw_parts', ()):
                        raw=block
                    else:
                        raw=zlib.decompress(block[1:]) if block[:1]==b'1' else block[1:]
                    if hashlib.sha256(raw).hexdigest()!=h:raise ValueError('Corrupt piece: '+h)
                    f.write(raw)
                f.close()
                # 在三车版网页上应用法拉利模块，最终结果仍按清单校验。
                if r.get('transform') == 'sf26':
                    from SF26.game.install import patch
                    tmp.write_bytes(patch(tmp.read_bytes(), 'index.html'))
                if r.get('transform') == 'karussell':
                    tmp.write_bytes(track_menu(tmp.read_bytes(),r))
                if tmp.stat().st_size!=r['size'] or digest(tmp)!=r['sha256']:raise ValueError('Bad file: '+str(dest))
                tmp.chmod(r['mode']&0o777)
                if dest.exists():raise FileExistsError(dest)
                tmp.replace(dest)
            finally:
                if tmp.exists():tmp.unlink()
    total=len(pending)+len(shared)
    if shared:extract_shared(shared)
    if not opts.keep:
        for p in fresh:
            if p:p.unlink()
    print('Restored',total,'files.')
    return int(bool(conflicts))
if __name__=='__main__':sys.exit(main())
