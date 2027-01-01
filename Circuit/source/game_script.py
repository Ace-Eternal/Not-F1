"""Bundle the offline race renderer identically for the full and compact pages."""
from pathlib import Path


def game_script(path: Path) -> str:
    body = path.read_text(encoding='utf-8').strip()
    if path.name == 'x01.js':
        bake = (path.parent / 'occlusion.json').read_text(encoding='utf-8').strip()
        return 'const x01Bake=' + bake + ';\n' + body
    if path.name != 'racecars.js':
        return body

    # Vendored meshoptimizer 1.3.0, MIT. Keep its original module untouched
    # on disk. The offline page is a classic script, with no external imports.
    vendor = path.parent / 'vendor' / 'meshoptimizer'
    license_text = (vendor / 'LICENSE.md').read_text(encoding='utf-8')
    code = (vendor / 'meshopt_simplifier.js').read_text(encoding='utf-8').strip()
    export = 'export { MeshoptSimplifier };'
    marker = '/* MESHOPT_SIMPLIFIER */ return null'
    if not code.endswith(export) or body.count(marker) != 1:
        raise ValueError('Invalid race geometry reducer')
    code = '/*\n' + license_text + '*/\n' + code[:-len(export)] + 'return MeshoptSimplifier'
    return body.replace(marker, code)


def vehicle_script(folder: Path, installed: str = '') -> str:
    """Refresh the vehicle sources while keeping the installed rig's pose table."""
    import json

    car = folder.parent.name

    def code(name):
        return (folder / (name + '.js')).read_text(encoding='utf-8')

    def compact(path):
        data = json.loads(path.read_text(encoding='utf-8'))
        return json.dumps(data, separators=(',', ':'), ensure_ascii=car in ('SF26', 'RB22'))

    # These three model installers bake their arm tables using NumPy. A
    # renderer-only pack keeps those exact samples and needs no modelling
    # dependencies. Geometry/rig edits still go through the vehicle installer.
    def poses(marker):
        if installed.count(marker) != 1:
            raise ValueError(f'Missing or ambiguous pose table for {car}')
        rest = installed.split(marker, 1)[1]
        table, end = json.JSONDecoder().raw_decode(rest)
        if not table.get('poses') or not table.get('bones'):
            raise ValueError(f'Invalid pose table for {car}')
        return rest[:end]

    if car == 'RB14':
        # The dimensions and DRS linkage travel with each packed model.
        # Reuse the RB22 studio optics and glove mesh binding. Never share
        # its chassis or 2026 aero controls.
        cockpit = folder.parents[1] / 'RB22/game'
        studio = (cockpit / 'studio.js').read_text(encoding='utf-8')
        studio = studio.replace('RB22', 'RB14').replace('rb22', 'rb14')
        studio = studio.replace('if(!prepared){contacts();prepared=true}',
                                'if(prepared!==root){contacts();prepared=root;previous=null}')
        arms = (cockpit / 'arms.js').read_text(encoding='utf-8')
        return '\n'.join([code('decoder'), code('display'), studio,
                          code('vehicle').replace('/*ARM_KINEMATICS*/', arms)
                          .replace('/*FLEX*/', code('flex')).replace('/*CONTACT*/', code('contact'))])

    decoder = code('decoder')
    body = code('vehicle')
    for token, value in [('/*ASSEMBLIES*/null', compact(folder / 'groups.json')),
                         ('/*FLEX*/', code('flex')), ('/*ARM_KINEMATICS*/', code('arms')),
                         ('/*CONTACT*/', code('contact'))]:
        if body.count(token) != 1:
            raise ValueError(f'Missing or ambiguous {token} in {folder}')
        body = body.replace(token, value)
    if car == 'W17':
        decoder = decoder.replace('/*GEOMETRY*/null', compact(folder.parent / 'checks/axes.json'))
        decoder = decoder.replace('/*POSES*/null', poses('w17Arms='))
    elif car == 'W14':
        decoder = decoder.replace('/*W14_AXLES*/null', compact(folder.parent / 'checks/wheels.json'))
        decoder = decoder.replace('/*W14_ARMS*/null', poses('w14Arms='))
    elif car == 'MAC26':
        body = body.replace('/*ARM_TABLE*/null', poses('const arms='))
    separator = '' if car == 'RB22' else '\n'
    return separator.join([decoder, code('studio'), body])


def with_karussell(body: bytes) -> bytes:
    """Apply the native map button to a full game build or its archived base page."""
    path = Path(__file__).resolve().parents[2] / 'Nordschleife/Karussell/game/source/entry.js'
    marker = b" find('.broadcast').prepend(entry);\n"
    start = body.rfind(b'// VD:raceui\n')
    if start < 0 or body.find(b"// Garage additions begin", body.rfind(b'<script>')) < 0:
        return body
    i = body.index(marker, start) + len(marker)
    if body.startswith(b'// Karussell start\n', i):
        raise ValueError('The track selector has already been added')
    return b''.join([body[:i], b'// Karussell start\n', path.read_text(encoding='utf-8').strip().encode('utf-8'),
                     b'\n// Karussell end\n', body[i:]])
