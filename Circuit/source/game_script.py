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


def vehicle_script(folder: Path) -> str:
    """Assemble the same local parts as the two model-specific installers."""
    import json

    def code(name):
        return (folder / (name + '.js')).read_text(encoding='utf-8')

    groups = json.loads((folder / 'groups.json').read_text(encoding='utf-8'))
    body = code('vehicle')
    for token, value in [('/*ASSEMBLIES*/null', json.dumps(groups, separators=(',', ':'))),
                         ('/*FLEX*/', code('flex')), ('/*ARM_KINEMATICS*/', code('arms')),
                         ('/*CONTACT*/', code('contact'))]:
        if body.count(token) != 1:
            raise ValueError(f'Missing or ambiguous {token} in {folder}')
        body = body.replace(token, value)
    separator = '\n' if folder.parent.name == 'SF26' else ''
    return separator.join([code('decoder'), code('studio'), body])
