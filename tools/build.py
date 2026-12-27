"""Builds the map data in data/ from the files that sources/download.py put into sources/files.

Run: python3 tools/build.py
"""
import json
import math
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import geometry as g
import shapefile
from insets import INSETS

ROOT = Path(__file__).resolve().parent.parent
FILES = ROOT / 'sources' / 'files'
DATA = ROOT / 'data'
NOTICE = [
    'For reference only. Copy this file into your own project and serve it from there. Do not load it from the repository, or from a CDN that serves GitHub.',
    'No warranty. Nobody guarantees that the borders, names, places or any other data are correct, complete or up to date.',
]
NATURAL_EARTH = {'name': 'Natural Earth', 'url': 'https://www.naturalearthdata.com', 'license': 'Public domain'}
GEONAMES = {'name': 'GeoNames', 'url': 'https://www.geonames.org', 'license': 'CC BY 4.0'}
CENSUS = {'name': 'United States Census Bureau, cartographic boundary files 2024', 'url': 'https://www.census.gov', 'license': 'Public domain'}
# Licenses that ask for a credit at most. Data under any other license stays out.
CREDIT_ONLY = ('public domain', 'cc0', 'creative commons attribution 2.5', 'creative commons attribution 3.0', 'creative commons attribution 4.0', 'etalab')
# Areas that Natural Earth lists on their own, and the country that ISO 3166 counts them to. The others of this kind have no country in ISO 3166.
WITHOUT_CODE = {
    'Somaliland': 'SO',
    'Northern Cyprus': 'CY',
    'Baykonur Cosmodrome': 'KZ',
    'US Naval Base Guantanamo Bay': 'CU',
    'Cocos (Keeling) Islands': 'CC',
    'Christmas Island': 'CX',
    'Coral Sea Islands': 'AU',
    'Clipperton Island': 'FR',
}
# Regions with a country code of their own in ISO 3166-1, which Natural Earth lists as a part of another country.
OWN_COUNTRY = {
    'FR-GF': 'GF', 'FR-GP': 'GP', 'FR-MQ': 'MQ', 'FR-RE': 'RE', 'FR-YT': 'YT',
    'NL-BQ1': 'BQ', 'NL-BQ2': 'BQ', 'NL-BQ3': 'BQ', 'NO-21': 'SJ', 'NO-X01~': 'BV', 'US-PR': 'PR', 'NL-SX': 'SX',
}
WORLD_TOLERANCE = 0.05
WORLD_CITY = 1_000_000
CITY = 15_000
CITIES_OF_A_REGION = 5


def load(path: str) -> list[dict]:
    return json.loads((FILES / path).read_text('utf8'))['features']


def table(path: str) -> list[list[str]]:
    """The rows of a file with tabs between its fields. A zip archive holds one such file."""
    if path.endswith('.zip'):
        with zipfile.ZipFile(FILES / path) as archive:
            text = archive.read(archive.namelist()[0]).decode('utf8')
    else:
        text = (FILES / path).read_text('utf8')
    lines = text.split('\n')
    return [line.split('\t') for line in lines if line and not line.startswith('#')]


def country_of(p: dict) -> str | None:
    """The country of a region by its ISO 3166-2 code, which starts with the code of the country."""
    code = p['iso_3166_2'] or ''
    if code in OWN_COUNTRY:
        return OWN_COUNTRY[code]
    if code[:2].isalpha():
        return code[:2]
    return WITHOUT_CODE.get(p['name']) or WITHOUT_CODE.get(p['admin'])


def natural_earth() -> tuple[dict[str, list[dict]], list[dict]]:
    """The regions of Natural Earth by country, and those that belong to no country in ISO 3166."""
    found, alone = defaultdict(list), []
    features = load('natural-earth/ne_10m_admin_1_states_provinces.geojson')
    codes = Counter(f['properties']['iso_3166_2'] for f in features)
    borders = g.borders_of({f['properties']['adm1_code']: g.rings_of(f['geometry']) for f in features})
    for f in features:
        p = f['properties']
        iso = p['iso_3166_2']
        is_code = bool(iso) and '~' not in iso and codes[iso] == 1 and not iso.endswith('-X00')
        region = {
            'id': iso if is_code else p['adm1_code'],
            'iso': iso if is_code else None,
            'name': p['name_en'] or p['name'] or p['gn_name'],
            'local': p['name'],
            'kind': p['type_en'],
            'group': p['region'],
            'group_id': p['region_cod'],
            'borders': borders[p['adm1_code']],
        }
        country = country_of(p)
        if country:
            found[country].append(region)
        else:
            alone.append({**region, 'name': p['admin']})
    return found, alone


def grouped(regions: list[dict]) -> list[dict]:
    """The larger regions that the regions of Natural Earth belong to."""
    groups = defaultdict(list)
    for region in regions:
        groups[region['group']].append(region)
    joined = []
    for name, members in groups.items():
        code = members[0]['group_id'] or name
        borders = g.join([line for member in members for line in member['borders']])
        joined.append({'id': code, 'iso': None, 'name': name, 'local': name, 'kind': 'Region', 'borders': borders})
    return joined


def geo_boundaries(codes: dict[str, str]) -> dict[str, dict]:
    """The files of geoBoundaries with a license that asks for a credit at most: how many regions, and where they come from."""
    manifest = json.loads((ROOT / 'sources' / 'manifest.json').read_text('utf8'))
    found = {}
    for one in manifest:
        folder, _, name = one['file'].rpartition('/')
        if folder != 'geoboundaries/ADM1' or not one['license'].lower().startswith(CREDIT_ONLY) or 'share' in one['license'].lower():
            continue
        source = f"geoBoundaries ({one.get('source', 'unknown source')}, {one.get('year', 'no year')})"
        found[codes.get(name[:3], name[:3])] = {
            'file': one['file'],
            'count': int(one['units']),
            'source': {'name': source, 'url': 'https://www.geoboundaries.org', 'license': one['license']},
        }
    return found


def is_whole(regions: list[dict]) -> bool:
    """Whether every region has a name and an area. Some files hold a region that is only a splinter."""
    sizes = [sum(abs(g.area_of(ring)) for ring in g.rings_from(region['borders'])) for region in regions]
    return all(region['name'] for region in regions) and min(sizes) > max(sizes) / 1_000_000


def regions_of_file(file: str, country: str) -> list[dict]:
    features = load(file)
    borders = g.borders_of({f['properties']['shapeID']: g.rings_of(f['geometry']) for f in features})
    regions = []
    codes = Counter(f['properties'].get('shapeISO') for f in features)
    for f in features:
        p = f['properties']
        iso = p.get('shapeISO') or ''
        is_code = iso.startswith(f'{country}-') and codes[iso] == 1
        name = p['shapeName'].strip()
        regions.append({
            'id': iso if is_code else f"{country}-{name}",
            'iso': iso if is_code else None,
            'name': name,
            'local': name,
            'kind': None,
            'borders': borders[p['shapeID']],
        })
    return regions


def census(file: str) -> list[tuple[dict, list]]:
    shapes = shapefile.read(FILES / 'us-census' / file)
    borders = g.borders_of({p['GEOID']: g.rings_of(shape) for p, shape in shapes})
    return [(p, borders[p['GEOID']]) for p, _ in shapes]


# The territories have a country code, and a file, of their own.
TERRITORIES = {'AS', 'GU', 'MP', 'PR', 'VI'}


def states() -> list[dict]:
    return [
        {'id': f"US-{p['STUSPS']}", 'iso': f"US-{p['STUSPS']}", 'name': p['NAME'], 'local': p['NAME'], 'kind': 'State', 'borders': borders}
        for p, borders in census('cb_2024_us_state_500k.zip')
        if p['STUSPS'] not in TERRITORIES
    ]


def choose(country: str, natural: list[dict], present: int, boundaries: dict[str, dict]) -> tuple[list[dict], dict, str | None]:
    """The regions of a country, their source, and what to know about them. `present` is the number of first-level regions that GeoNames lists today."""
    if country == 'US':
        return states(), CENSUS, None
    if present in (0, len(natural), sum(1 for region in natural if not region['name'].endswith(', other parts'))):
        return natural, NATURAL_EARTH, None
    other = boundaries.get(country)
    if other and other['count'] == present:
        regions = regions_of_file(other['file'], country)
        if is_whole(regions):
            return regions, other['source'], None
    groups = {region['group'] for region in natural}
    if len(groups) == present and all(groups):
        return grouped(natural), NATURAL_EARTH, None
    note = f'These may not be the present regions: the source has {len(natural)}, and GeoNames lists {present} at the first level.'
    return natural, NATURAL_EARTH, note


def tolerance_for(borders: list, steps: int = 2000) -> float:
    """The size of a country in so many steps: 2000 is half a pixel when it is drawn 1000 pixels wide or high. Places far away from the rest do not count."""
    points = [point for line in borders for point in line]
    near = len(points) // 50

    def reach(values) -> float:
        ordered = sorted(values)
        return ordered[-1 - near] - ordered[near]

    # A country on both sides of the date line is as wide as it is when the count starts at Greenwich and goes on past 180.
    width = min(reach(x for x, _ in points), reach(x % 360 for x, _ in points))
    size = max(width, reach(y for _, y in points))
    return min(WORLD_TOLERANCE, max(0.00005, size / steps))


def cities() -> dict[str, list[dict]]:
    """The cities of each country, the largest first."""
    found = defaultdict(list)
    for row in table('geonames/cities500.zip'):
        if row[7] in ('PPLX', 'PPLH', 'PPLQ', 'PPLW'):
            continue
        place = (round(float(row[5]), 4), round(float(row[4]), 4))
        found[row[8]].append({'id': int(row[0]), 'name': row[1], 'at': place, 'population': int(row[14]), 'capital': row[7] == 'PPLC'})
    return {country: sorted(all_of, key=lambda city: -city['population']) for country, all_of in found.items()}


def region_at(regions: list[dict], place: g.Point) -> str:
    """The region that holds a place, or else the one with the nearest point of its border: a harbor can lie outside a simplified coast."""
    for region in regions:
        for polygon, box in region['boxes']:
            if box[0] <= place[0] <= box[2] and box[1] <= place[1] <= box[3] and g.holds(polygon[0], place):
                if not any(g.holds(hole, place) for hole in polygon[1:]):
                    return region['id']
    return min(regions, key=lambda region: min(math.dist(place, p) for polygon, _ in region['boxes'] for p in polygon[0]))['id']


def chosen_cities(all_cities: list[dict], regions: list[dict]) -> list[dict]:
    """The cities of at least 15,000 people, the capital, and the largest cities of every region."""
    count, chosen = Counter(), []
    for city in all_cities:
        region = region_at(regions, city['at'])
        count[region] += 1
        if city['population'] >= CITY or city['capital'] or count[region] <= CITIES_OF_A_REGION:
            chosen.append({**city, 'region': region})
    return chosen


def feature(geometry: dict, **properties) -> dict:
    return {'type': 'Feature', 'properties': {k: v for k, v in properties.items() if v not in (None, '', False)}, 'geometry': geometry}


def city_feature(city: dict, **more) -> dict:
    point = {'type': 'Point', 'coordinates': list(city['at'])}
    return feature(point, type='city', id=city['id'], name=city['name'], population=city['population'], capital=city['capital'], **more)


def write(name: str, title: str, sources: list[dict], features: list[dict], note: str | None = None, insets: list | None = None) -> None:
    head = {'type': 'FeatureCollection', 'name': title, 'notice': NOTICE, 'sources': sources, **({'note': note} if note else {}),
            **({'insets': insets} if insets else {})}
    lines = ',\n'.join(json.dumps(one, ensure_ascii=False, separators=(',', ':')) for one in features)
    text = json.dumps(head, ensure_ascii=False, indent=1)[:-2] + ',\n "features": [\n' + lines + '\n]}\n'
    (DATA / name).write_text(text, 'utf8')


def country_file(code: str, name: str, regions: list[dict], source: dict, note: str | None, places: list[dict]) -> None:
    tolerance = tolerance_for([line for region in regions for line in region['borders']])
    for region in regions:
        region['geometry'] = g.shape(region['borders'], tolerance)
        polygons = [[tuple(tuple(p) for p in ring) for ring in polygon] for polygon in region['geometry']['coordinates']]
        region['boxes'] = [(polygon, g.box_of(polygon[0])) for polygon in polygons]
    drawn = [
        feature(r['geometry'], type='region', id=r['id'], iso=r['iso'], name=r['name'], local=r['local'] if r['local'] != r['name'] else None, kind=r['kind'])
        for r in sorted(regions, key=lambda region: region['name'])
    ]
    chosen = [city_feature(city, region=city['region']) for city in chosen_cities(places, regions)]
    write(f'{code.lower()}.json', name, [source, GEONAMES], drawn + chosen, note, INSETS.get(code))


def counties() -> None:
    """The counties of the United States, each with the state it belongs to."""
    found = sorted(census('cb_2024_us_county_500k.zip'), key=lambda one: one[0]['GEOID'])
    drawn = [
        feature(g.shape(borders, 0.01), type='region', id=p['GEOID'], name=p['NAMELSAD'], region=f"US-{p['STUSPS']}")
        for p, borders in found
        if p['STUSPS'] not in TERRITORIES
    ]
    write('us-counties.json', 'Counties of the United States', [CENSUS], drawn, insets=INSETS['US'])


def main() -> None:
    DATA.mkdir(exist_ok=True)
    info = {row[0]: row for row in table('geonames/countryInfo.txt')}
    names = {row[0]: row[4] for row in info.values()}
    outlines = [f['properties'] for f in load('natural-earth/ne_10m_admin_0_countries.geojson')]
    # Two outlines can have the same code, such as France and Clipperton Island. The one with the most people comes last, and gives the name.
    names |= {p['ISO_A2_EH']: p['NAME_EN'] for p in sorted(outlines, key=lambda p: p['POP_EST']) if p['ISO_A2_EH'] in names}
    present = Counter(row[0].split('.')[0] for row in table('geonames/admin1CodesASCII.txt'))
    boundaries = geo_boundaries({row[1]: code for code, row in info.items()})
    natural, alone = natural_earth()
    places = cities()
    world, index = [], []
    used = Counter(line for regions in natural.values() for line in g.join([line for region in regions for line in region['borders']]))
    for code, regions in sorted(natural.items()):
        borders = g.join([line for region in regions for line in region['borders']])
        is_alone = all(used[line] == 1 for line in borders)
        outline = g.shape(borders, tolerance_for(borders, 200) if is_alone else WORLD_TOLERANCE)
        world.append(feature(outline, type='country', id=code, name=names[code], continent=info[code][8]))
        named = [{**region, 'name': region['name'] or f'{names[code]}, other parts'} for region in regions]
        chosen, source, note = choose(code, named, present[code], boundaries)
        country_file(code, names[code], chosen, source, note, places.get(code, []))
        index.append({'id': code, 'name': names[code], 'file': f'{code.lower()}.json', 'regions': len(chosen), 'source': source['name'], 'note': note})
        print(code, len(chosen), source['name'][:40], note or '', flush=True)
    world += [feature(g.shape(one['borders'], WORLD_TOLERANCE), type='area', id=one['id'], name=one['name']) for one in alone]
    large = [(city, code) for code, all_of in places.items() for city in all_of if city['population'] >= WORLD_CITY or city['capital']]
    world += [city_feature(city, region=code) for city, code in sorted(large, key=lambda one: -one[0]['population'])]
    write('world.json', 'World', [NATURAL_EARTH, GEONAMES], world)
    counties()
    listed = [{k: v for k, v in one.items() if v is not None} for one in index]
    more = [{'id': 'world', 'name': 'World', 'file': 'world.json'}, {'id': 'us-counties', 'name': 'Counties of the United States', 'file': 'us-counties.json'}]
    (DATA / 'index.json').write_text(json.dumps({'notice': NOTICE, 'files': more, 'countries': listed}, ensure_ascii=False, indent=1) + '\n', 'utf8')


if __name__ == '__main__':
    main()
