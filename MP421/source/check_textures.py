"""Decode and compare all game and GLB texture channels with the PNG masters."""
import base64
import io
import json
from pathlib import Path
import struct
import zipfile
from PIL import Image, ImageChops

car = Path(__file__).resolve().parents[1]
game = car.parent / 'index.html'
portable = car.parent / 'Play' / 'MP421.html'
masters = {p.stem: p for p in (car / 'textures').glob('*.png')}
assert len(masters) == 36

def embedded(page):
    with page.open('rb') as stream:
        for line in stream:
            if line.startswith(b'<script id="mp421-data"'):
                return line.split(b'>', 1)[1].rsplit(b'</script>', 1)[0]
    raise ValueError(f'No car data in {page}')

blob = embedded(game)
assert blob == embedded(portable)
with zipfile.ZipFile(portable.with_suffix('.zip')) as archive:
    assert archive.namelist() == [portable.name]
    with archive.open(portable.name) as source, portable.open('rb') as file:
        while chunk := file.read(1048576):
            assert source.read(len(chunk)) == chunk
        assert not source.read(1)
textures = json.loads(blob)['textures']
del blob
assert set(textures) == set(masters)

model = (car / 'MP421.glb').read_bytes()
offset = 20 + struct.unpack_from('<I', model, 12)[0]
gltf = json.loads(model[20:offset])
images = {i['name']: gltf['bufferViews'][i['bufferView']] for i in gltf['images']}
assert set(images) == set(masters)
pixel_count = 0
for name, path in masters.items():
    view = images[name]
    start = offset + 8 + view.get('byteOffset', 0)
    payload = model[start:start + view['byteLength']]
    webp = base64.b64decode(textures[name].split(',', 1)[1], validate=True)
    assert webp[8:16] == b'WEBPVP8L', name
    with Image.open(path) as original, Image.open(io.BytesIO(webp)) as html, Image.open(io.BytesIO(payload)) as glb:
        assert original.size == html.size == glb.size, name
        pixel_count += original.width * original.height
        reference = original.convert('RGB')
        assert not ImageChops.difference(reference, html.convert('RGB')).getbbox(), name
        # glTF stores roughness in G and fills the unused R/B channels with 1.
        if name.endswith('_R') and name not in ("Body_R","Deck_R"):
            assert not ImageChops.difference(reference.getchannel('G'), glb.getchannel('G')).getbbox(), name
        else:
            assert not ImageChops.difference(reference, glb.convert('RGB')).getbbox(), name
print(f'{len(masters)} texture maps, {pixel_count:,} pixels. PNG, GLB, both HTML files and ZIP verified.')
