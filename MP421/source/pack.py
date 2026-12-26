"""Pack MP421 meshes into the single-file game using the common pivot/LOD codec."""
import sys,json,hashlib
from pathlib import Path
from PIL import Image
from wing_trace import reflection_tree
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
COMMON=ROOT.parent/'W11/source'
sys.path.insert(0,str(COMMON))
import pack as codec
assert Path(codec.__file__).resolve()==COMMON/'pack.py'
cache=codec.CACHE
def texture(path):
    # Cache compression if only geometry or game code changed.
    key=hashlib.sha256(path.read_bytes()+b'webp-lossless-92-m5').hexdigest()[:22]
    out=cache/(key+'.webp')
    if not out.exists():
        im=Image.open(path).convert('RGB')
        # Preserve the original RGB channels, including fine normal gradients
        # and small lettering on the 6144 × 3072 nose sheet.
        im.save(out,lossless=True,quality=92,method=5)
        with Image.open(out) as packed:
            assert packed.size==im.size and packed.convert('RGB').tobytes()==im.tobytes(),path
    return 'data:image/webp;base64,'+codec.b64(out.read_bytes())
def build():
    asset={'normal16':['Body_L','Body_R','Nose','Deck_L','Deck_R','Markings','Silver','Nickel','WingMirror'],'lod':[],'arms':codec.arms.payload()}
    for i in range(3):
        f=cache/('MP421.glb' if i==2 else f'MP421-{i}.glb')
        groups,mats,plain,models=codec.meshes(f,i,precision=True,fixed_dash=True,fine_normals=('WingMirror',))
        if i:
            assert groups==asset['groups'] and plain==asset['plain']
        asset.update(groups=groups,materials=mats,plain=plain)
        asset['lod'].append(models)
    asset['wingTrace']=reflection_tree(cache/'MP421.glb')
    asset['textures']={p.stem:texture(p) for p in sorted((ROOT/'textures').glob('*.png'))}
    (cache/'mp421.json').write_text(json.dumps(asset,separators=(',',':')))
def publish():
    from integration import integrate
    stamp=codec.GAME.stat().st_mtime_ns
    html=integrate(codec.GAME.read_text())
    if '<!-- MP421:asset -->' not in html:
        assert html.count('<!-- /RB20:asset -->')==1
        html=html.replace('<!-- /RB20:asset -->','<!-- /RB20:asset -->\n<!-- MP421:asset -->\n<!-- /MP421:asset -->')
    html=codec.swap(html,'<!-- MP421:asset -->','<!-- /MP421:asset -->','<script id="mp421-data" type="application/json">'+(cache/'mp421.json').read_text()+'</script>')
    html=codec.swap(html,'// W11:renderer','// /W11:renderer',(COMMON/'w11.js').read_text().rstrip())
    print('Offline game',len(html.encode()),'bytes')
    # Replace all world modules in one pass, independent of the asset size.
    import re
    sources={p.stem:p.read_text().strip() for p in (ROOT.parent/'Circuit/source').glob('*.js')}
    def module(m):
        name=m[1]
        return '// VD:'+name+'\n\n'+sources.pop(name)+'\n// /VD:'+name
    html=re.sub(r'(?ms)^// VD:(\w+)\n.*?^// /VD:\1$',module,html)
    assert not sources,sources.keys()
    dest=codec.GAME.with_suffix('.mp421.tmp')
    dest.write_text(html)
    assert stamp==codec.GAME.stat().st_mtime_ns,'Game was updated while packing. Retry --sync.'
    dest.replace(codec.GAME)
if __name__=='__main__':
    if '--sync' not in sys.argv:build()
    if '--cache' not in sys.argv:publish()
