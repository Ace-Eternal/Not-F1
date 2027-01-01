"""Compile the offline game report from saved test records. No screenshots change."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from install import ROOT, digest

GAME = Path(__file__).resolve().parent
CHECKS = GAME.parent/'checks/game'


def read(name: str):
    return json.loads((CHECKS/(name+'.json')).read_text())


def chart(rows: list, measured: dict):
    """Same complete 1-second windows as frame_stats.cjs, then keep local extrema.

    Two extrema per 0.3 seconds preserve brief dips and their real positions.
    No values are interpolated for the cursor.
    """
    us = [round(r[0]*1000) for r in rows]
    second = 1_000_000
    elapsed = total = first = below = count = 0
    points = []
    current = None
    lowest = float('inf')
    extremes = []
    for i, dt in enumerate(us):
        elapsed += dt
        total += dt
        while elapsed-us[first] >= second:
            elapsed -= us[first]
            first += 1
        if elapsed < second:
            continue
        fps = second*(i-first+1)/elapsed
        lowest = min(lowest, fps)
        count += 1
        below += fps < 60
        bucket = total//300_000
        row = rows[i]
        point = [round(total/second, 3), round(fps, 2), round(row[1]),
                 row[2], row[3], row[4], row[6], row[7], row[10], row[11]]
        if current != bucket:
            points.extend(sorted(extremes))
            extremes = [point]
            current = bucket
        else:
            pair = extremes+[point]
            extremes = [min(pair, key=lambda p:p[1]), max(pair, key=lambda p:p[1])]
            if extremes[0] == extremes[1]:
                extremes.pop()
    points.extend(sorted(extremes))
    assert count == measured['windows'] and below == measured['below60']
    assert abs(lowest-measured['low1s']) <= .005001
    assert abs(len(rows)*second/total-measured['fps']) <= .005001
    return round(total/second, 3), points


def traces():
    folder = CHECKS/'performance'
    result = {}
    hashes = {}
    for file in sorted(folder.glob('*-host.json')):
        name = file.name.removesuffix('-host.json')
        host = read('performance/'+name+'-host')
        for path, checksum in host['sources'].items():
            if path not in hashes:
                hashes[path] = digest(ROOT/path)
            assert hashes[path] == checksum, 'Benchmark predates '+path
        trace = read('performance/'+name)
        assert host['report'] == trace['report']
        data = trace['report']
        assert data['error'] == 0 and all(data['finish'])
        assert len(trace['rows']) == data['measured']['frames']
        runtime, samples = chart(trace['rows'], data['measured'])
        cpu = [s['counts'].get('blender', {}).get('cpu', 0) for s in host['workload']]
        blender = [s['counts'].get('blender', {}).get('count', 0) for s in host['workload']]
        result[name] = dict(trace=host['device'], host=host['host'], start=host['start'],
                            seconds=runtime, samplings=samples, data=data,
                            blender=[min(blender), max(blender), round(mean(cpu))])
    return result


def collect(complete=False):
    data = read('data')
    physics = read('physics')
    assert physics['road']['rb14'] == physics['road']['rb14d']
    cars = {}
    start = read('single-browser')
    for key, slug in [('rb14d','rb14_03'), ('rb14','rb14_33')]:
        model = data['models'][slug]
        actual = read(key+'-drive')['readings']
        assert all(s['source']==model['source'] and not s['error'] and not s['activeFront'] for s in actual.values())
        assert all(s['links']==27 and s['linkError'] < .000005 for s in actual.values())
        assert actual['driving']['drs'] > .995 and actual['braking']['drs'] == 0
        assert actual['cockpit']['mirrors'] == [True,True]
        assert any(s['stops'] == 1 for s in read('pit')[key])
        assert all(s['source'] == model['source'] for s in read('gallery') if s['key']==key)
        single = next(s for s in start if not s['alias'] and s['model']==key.upper())
        assert single['drs'] and single['offlineCredits'] and single['localFiles']==1
        cars[key] = dict(triangles=model['triangles'], draws=model['batches'],
                         merged=model['unmerged'], materials=model['materials'],
                         individually=model['inclSharedBytes'], textures=model['mipBytes'],
                         startup=single['readyMs'], peak=single['peakMiB'],
                         size=read('standalone')[key.upper()+'.html']['bytes'])
    results = {r['name']:[(t['id'],round(t['finish'],3)) for t in r['finish']]
               for r in read('race') if r['phase']=='results'}
    assert set(results) == {'result','tv-result'} and all(len(r)==5 for r in results.values())
    archive = read('archive') if (CHECKS/'archive.json').exists() else None
    measured = traces()
    if complete:
        assert {'race','rb14','rb14d'} <= measured.keys(), 'Missing FINE logs'
        assert archive and len(archive['cars'])==14 and archive['plates']>=106
        archive_browser=read('archive-browser')
        assert len(archive_browser)==4 and all(not row['errors'] for row in archive_browser)
        assert {r['launcher'] for r in archive_browser}=={'RB14D.html','RB14.html','RB14-Race.html','RB14-TV.html'}
        section=read('archive-section')
        assert all(s['cars']==14 and not s['errors'] for s in section)
        assert {'rb14','rb14d'} <= {s['id'] for s in section}
        hall=read('archive-gallery')
        assert hall['hall']==14 and len(hall['photo'])==12 and set(hall['hd'])=={'rb14d','rb14'}
        assert not hall['errors'] and {'rb14','rb14d'}<=set(hall['garage'])
    return dict(cars=cars, road=physics['road']['rb14d'], races=results,
                shared=data['models']['rb14_33']['sharedPositionBatches'],
                maps=data['models']['rb14_33']['sharedImages'],
                textures=data['uniqueTextures'], total=data['total'], bytes=data['jointTextureBytes'],
                traces=measured, archive=archive)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--complete', action='store_true', help='Require the ZIP and all FINE results')
    parser.add_argument('--check', action='store_true', help='Check the committed offline copy')
    cfg=parser.parse_args()
    info=collect(cfg.complete)
    output=GAME/'records.js'
    source='// Generated by report.py from ../checks/game.\nconst rb14Report='+json.dumps(info,separators=(',',':'))+';\n'
    if cfg.check:
        assert output.read_text()==source, 'Stale measurement data'
    else:
        output.write_text(source)
    print(output, len(source), 'bytes', list(info['traces']))
