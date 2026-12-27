"""Checks every file in data/. Needs no source file, so it runs anywhere. Run: python3 tools/check.py"""
import json
import sys
from collections import Counter
from pathlib import Path

import geometry as g
import insets

DATA = Path(__file__).resolve().parent.parent / 'data'
KINDS = {'country', 'area', 'region', 'city'}


def faults_of_shape(geometry: dict) -> list[str]:
    faults = []
    for polygon in geometry['coordinates']:
        for i, ring in enumerate(polygon):
            if len(ring) < 4 or ring[0] != ring[-1]:
                faults.append('a ring is not closed')
            elif (g.area_of([tuple(p) for p in ring]) > 0) != (i == 0):
                faults.append('a ring runs the wrong way')
            if any(not (-180.001 <= x <= 180.001 and -90.001 <= y <= 90.001) for x, y in ring):
                faults.append('a point is not on the globe')
    return faults if geometry['coordinates'] else ['the outline is empty']


def faults_of(content: dict) -> list[str]:
    faults = []
    if len(content['notice']) != 2 or not content['sources']:
        faults.append('the notices or the sources are missing')
    features = content['features']
    ids = Counter((f['properties']['type'], f['properties']['id']) for f in features)
    faults += [f'the id {one} is there {times} times' for one, times in ids.items() if times > 1]
    faults += insets.faults_of(content.get('insets', []), features)
    known = {f['properties']['id'] for f in features if f['properties']['type'] in ('region', 'country')}
    for f in features:
        p = f['properties']
        if p['type'] not in KINDS or not p.get('name'):
            faults.append(f"{p['id']}: no name, or a type nobody knows")
        if p['type'] == 'city' and p['region'] not in known:
            faults.append(f"{p['name']}: its region {p['region']} is not in the file")
        if p['type'] != 'city':
            faults += [f"{p['id']}: {fault}" for fault in faults_of_shape(f['geometry'])]
    return faults


def main() -> int:
    index = json.loads((DATA / 'index.json').read_text('utf8'))
    listed = {one['file'] for one in index['countries'] + index['files']}
    faults = [f'{name}: listed, or there, but not both' for name in listed ^ {p.name for p in DATA.glob('*.json') if p.name != 'index.json'}]
    for name in sorted(listed):
        faults += [f'{name}: {fault}' for fault in faults_of(json.loads((DATA / name).read_text('utf8')))]
    print('\n'.join(faults) or f'{len(listed)} files, no fault')
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main())
