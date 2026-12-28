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
