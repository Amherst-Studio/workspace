"""Measure generated map footprints against the committed R13L traffic paths."""
import argparse
import csv
from collections import Counter, defaultdict
from functools import cache
import json
import math
from pathlib import Path
import struct
import zlib

import numpy as np
import shapely as shp
from shapely.affinity import translate

ROOT = Path(__file__).resolve().parents[2]
HALF = 1.85 / 2


def read(path):
    return json.loads((ROOT / path).read_bytes())


def tracks(data):
    """Follow town/people/lanes.py. Track index is the ID in this bake."""
    magic, version, size, packed = struct.unpack_from('<4siii', data)
    if (magic, version, packed) != (b'R13L', 1, len(data) - 16):
        raise ValueError('unexpected traffic header')
    raw = zlib.decompress(data[16:], -15)
    if len(raw) != size:
        raise ValueError('wrong traffic size')
    offset = 0
    for stride in (10, 25):  # nodes, directed edges
        count, = struct.unpack_from('<I', raw, offset)
        offset += 4 + count * stride
    count, = struct.unpack_from('<I', raw, offset)
    offset += 4
    for _ in range(count):
        kind, a, b, n = struct.unpack_from('<BiiH', raw, offset)
        offset += 11
        if kind > 4 or n < 2:
            raise ValueError('invalid track')
        xy = np.frombuffer(raw, '<i4', 2 * n, offset).reshape(n, 2)
        offset += 8 * n
        yield kind, a, b, shp.LineString(xy.cumsum(axis=0) / 100)


def footprint(row, model):
    """dt.outline uses minus right and minus forward for local X and Y."""
    _, x, y, heading, _, scale, *_ = row
    angle = math.radians(heading)
    c, s = scale * math.cos(angle), scale * math.sin(angle)
    parts = []
    for left, right, front, back in model['solid']:
        corners = ((left, front), (right, front), (right, back), (left, back))
        parts.append(shp.Polygon([(x-c*u-s*v, y-s*u+c*v) for u, v in corners]))
    return shp.union_all(parts)


@cache
def trunk_ratio(name):
    """Radius of buried stem base per metre of height, excluding low branches."""
    folder = ROOT / 'town/flora/out3' / name
    data = (folder / 'lod0.glb').read_bytes()
    size, = struct.unpack_from('<I', data, 12)
    doc = json.loads(data[20:20+size])
    bark = doc['meshes'][0]['primitives'][0]
    acc = doc['accessors'][bark['attributes']['POSITION']]
    view = doc['bufferViews'][acc['bufferView']]
    if (acc['type'], acc['componentType'], view.get('byteStride', 12)) != ('VEC3', 5126, 12):
        raise ValueError('unexpected tree vertices')
    start = 28 + size + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    p = np.frombuffer(data, '<f4', 3 * acc['count'], start).reshape(-1, 3)
    base = p[p[:, 1] < -.2]
    return float(np.hypot(base[:, 0], base[:, 2]).max()) / read(folder / 'tree.json')['height']


def districts():
    for name in ('malls', 'downtown', 'campus', 'streets'):
        folder = ROOT / 'town' / name / 'out'
        data = read(folder / (name + '.json'))
        if name != 'streets':
            yield name, data
        for square in data.get('squares', []):
            yield 'streets/' + Path(square['file']).stem, read(folder / square['file'])


def polygon(points):
    return shp.Polygon(np.reshape(points, (-1, 2))).buffer(0)


def crossing(layers, axes, name, line, half):
    layers['crossing'].append((name, line.buffer(half)))
    if axes is not None:
        axes[name] = line, half


def inventory(layers, axes=None):
    for site, data in districts():
        for i, row in enumerate(data['placements']):
            model = data['models'][row[0]]
            if not model['solid']:
                continue
            flags = row[7]
            context = 'drive-through' if flags.get('block', '').startswith('drive-through') else '-'
            yield site, f'p{i}', row, footprint(row, model), context
        for i, row in enumerate(data.get('trees', [])):
            radius = trunk_ratio(row[0]) * row[4]
            yield site, f't{i}', row, shp.Point(row[1:3]).buffer(radius), 'tree'
        for i, path in enumerate(data.get('paths', [])):
            if path['c'] == 'crossing':
                line = shp.LineString(np.reshape(path['p'], (-1, 2)))
                crossing(layers, axes, f'{site}/path{i}', line, path['w']/2)
        for i, points in enumerate(data['mouths']):
            layers['entrance'].append((f'{site}/mouth{i}', polygon(points)))
        for i, flat in enumerate(data['flats']):
            if flat.get('raised') or flat.get('apron'):
                key = 'island' if flat.get('raised') else 'entrance'
                layers[key].append((f'{site}/flat{i}', polygon(flat['p'])))
        for i, walk in enumerate(data['walks']):
            if walk['use'] == 'drive':
                layers['drive'].append((f'{site}/walk{i}', polygon(walk['p'])))


def access(layers, axes=None):
    for i, (kind, _, rings) in enumerate(read('src/aprons.json')):
        if kind in ('drive', 'gravel', 'island'):
            key = 'island' if kind == 'island' else 'entrance'
            for j, ring in enumerate(rings):
                layers[key].append((f'apron{i}.{j}', polygon(ring)))
    for site in ('downtown', 'umass-core'):
        graph = read(f'town/people/out/ways-{site}.json')
        for i, (a, b, kind, half, mid) in enumerate(graph['links']):
            if graph['kinds'][kind] == 'cross':
                nodes = graph['nodes']
                path = shp.LineString([nodes[a], *np.reshape(mid, (-1, 2)), nodes[b]])
                crossing(layers, axes, f'{site}/link{i}', path, half)


def ribbons(points, widths):
    """Linearly taper pavement across each segment. No extrapolated end caps."""
    for a, b, u, v in zip(points, points[1:], widths, widths[1:]):
        dx, dy = b - a
        length = math.hypot(dx, dy)
        if length:
            normal = np.array([-dy, dx]) / (2 * length)
            yield shp.Polygon([a-u*normal, a+u*normal, b+v*normal, b-v*normal])


def roads(layers):
    survey = read('src/road-survey.json')
    ways = survey['wayIds']
    for node, x, y, tags in survey['points']:
        if tags.get('highway') == 'crossing':
            layers['crossing-node'].append((node, shp.Point(x, y)))
    elevated = set(read('src/bridges.json')['ways'])
    elevated.update(map(int, read('src/road-layers.json')['ways']))
    elevated.update(map(int, read('src/road-bridges.json')['records']))
    shifts = {(x, y): (a, b) for x, y, a, b in read('src/street-lines.json')['steps']}
    widths = {}
    for i, way, source, samples in read('src/street-widths.json')['streets']:
        if ways[i] != way:
            raise ValueError(f'width ID mismatch at {i}')
        widths[i] = source, samples
    profiles = {}
    skipped = []
    centers = []
    mapped = read('src/map.json')['roads']
    for i, way in enumerate(ways):
        _, kind, coords = mapped[i]
        xy = np.reshape(coords, (-1, 2))
        centers.append(shp.LineString(xy))
        if way in elevated:
            layers['grade'].append((way, centers[-1].buffer([2.85, 4.3, 5, 5.9, 7][kind])))
        if i not in widths:
            continue
        source, samples = widths[i]
        if len(xy) != len(samples):
            skipped.append(i)
            continue
        corrected = np.array([shifts.get(tuple(p), p) for p in xy])
        profiles[i] = source, shp.LineString(corrected), samples
        for part in ribbons(corrected, samples):
            layers[source].append((way, part))
    print('width rows', len(widths), 'unmatched indices', skipped)
    return ways, shp.STRtree(centers), profiles, elevated


def pavement(profile, solid, point):
    if profile is None:
        return 'width=unknown'
    source, line, samples = profile
    lengths = np.hypot(*np.diff(line.coords, axis=0).T).cumsum()
    width = np.interp(line.project(point), np.r_[0, lengths], samples)
    return f'width={source}/{width:.3f} edge-est={solid.distance(line)-width/2:+.3f}'


@cache
def tile(site):
    with np.load(ROOT / f'town/map/{site}.npz') as data:
        return float(data['x0']), float(data['y0']), data['height'], data['kind']


def terrain(site, solid, point, offset):
    if site.startswith('streets/'):
        return 'terrain=unknown'
    x, y, heights, cells = tile('umass-core' if site == 'campus' else site)

    def sample(p):
        u, v = (p.x-x)/4, (p.y-y)/4
        i, j = math.floor(u), math.floor(v)
        if not (0 <= i < heights.shape[1]-1 and 0 <= j < heights.shape[0]-1):
            return math.nan
        a, b = u-i, v-j
        return np.array([1-b, b]) @ heights[j:j+2, i:i+2] @ [1-a, a]

    center = solid.representative_point()
    r, c = math.floor((center.y-y)*2), math.floor((center.x-x)*2)
    cell = cells[r, c] if 0 <= r < len(cells) and 0 <= c < cells.shape[1] else '?'
    return f'cell={cell} ground-dz={sample(center)+offset-sample(point):+.3f}'


def classify(gap, tags, separate, raised):
    if separate or 'grade' in tags or raised:
        return 'level-review'
    if gap < 0:
        return 'track-overlap'
    if 'entrance' in tags or 'crossing' in tags or 'crossing-node' in tags:
        return 'access-review'
    if 'island' in tags:
        return 'on-island' if tags['island'][2] else 'island-edge'
    if tags:
        return 'pavement-only'
    return 'outside'


def contacts(features, shapes):
    """One largest positive intersection per footprint per layer."""
    labels, polygons = zip(*features)
    tree = shp.STRtree(polygons)
    items, refs = tree.query(shapes, predicate='intersects')
    areas = shp.area(shp.intersection(shapes[items], tree.geometries[refs]))
    best = {}
    for i, j, area in zip(items, refs, areas):
        if area > 0 and (i not in best or best[i][1] < area):
            best[i] = labels[j], area, polygons[j].covers(shapes[i])
    return best


def free_space(area, obstacles, radius):
    """Locations of a disc centre after subtracting all overlapping solids."""
    ids = obstacles.query(area, predicate='intersects')
    return area.difference(shp.union_all(obstacles.geometries[ids])).buffer(-radius)


def passage(area, obstacles, line, half, radius):
    """One connected component must reach into both crossing end caps."""
    ends = [shp.Point(line.coords[i]) for i in (0, -1)]
    return any(all(part.distance(end) <= half-radius+1e-6 for end in ends)
               for part in shp.get_parts(free_space(area, obstacles, radius)))


def decisions():
    path = ROOT / 'town/review/road-clearance/review.tsv'
    result = {}
    with path.open(encoding='utf-8', newline='') as stream:
        for entry in csv.DictReader(stream, delimiter='\t'):
            name = entry['object']
            changed = position(entry, 'before') != position(entry, 'after')
            if (name in result or not entry['reason'].strip()
                    or entry['decision'] != ('move' if changed else 'stay')):
                raise ValueError(f'invalid decision for {name}')
            result[name] = entry
    return result


def position(entry, stage):
    return [float(entry[stage + '_' + axis]) for axis in 'xy']


def original(obj, review):
    site, key, row, solid, context = obj
    entry = review.get(site + '/' + key)
    if not entry or entry['decision'] == 'stay':
        return obj
    if row[1:3] != position(entry, 'after'):
        raise ValueError(f'unexpected current position for {site}/{key}')
    x, y = position(entry, 'before')
    return (site, key, [row[0], x, y, *row[3:]],
            translate(solid, x-row[1], y-row[2]), context)


def verify(entry, row, j, gap, tags, stage):
    name = entry['object']
    if (entry['model'] != row[0] or position(entry, stage) != row[1:3]
            or round(gap, 4) != float(entry[stage + '_gap'])):
        raise ValueError(f'changed placement or clearance for {name}')
    layer = entry['layer']
    if stage == 'after' and entry['decision'] == 'move':
        if gap <= 0 or tags.keys() & {'entrance', 'crossing', 'survey', 'state', 'crossing-node'}:
            raise ValueError(f'unresolved move for {name}')
    elif layer in ('track', 'support'):
        if str(j) != entry['feature'] or tags.keys() & {'entrance', 'crossing'}:
            raise ValueError(f'changed track or access for {name}')
        if entry['decision'] == 'stay' and tags.keys() & {'survey', 'state'}:
            raise ValueError(f'new pavement conflict for {name}')
    elif layer in ('entrance', 'crossing'):
        if layer not in tags or tags[layer][0] != entry['feature']:
            raise ValueError(f'changed access contact for {name}')
    else:
        raise ValueError(f'unknown review layer for {name}')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true', help='include pavement and access contacts')
    parser.add_argument('--verify', action='store_true', help='require the reviewed placements and gaps')
    parser.add_argument('--before', action='store_true', help='replay the reviewed original coordinates')
    args = parser.parse_args(argv)
    review = decisions() if args.verify or args.before else {}
    stage = 'before' if args.before else 'after'
    checked = Counter()
    graph = list(tracks((ROOT / 'town/people/out/roads.bin').read_bytes()))
    index = shp.STRtree([t[3] for t in graph])
    print('tracks by kind', dict(sorted(Counter(t[0] for t in graph).items())))
    layers = defaultdict(list)
    objects = list(inventory(layers))
    if args.before:
        objects = [original(obj, review) for obj in objects]
    access(layers)
    ways, centers, profiles, elevated = roads(layers)
    shapes = np.array([obj[3] for obj in objects])
    hits = defaultdict(dict)
    for key, features in layers.items():
        if key == 'crossing-node':
            # Survey nodes alone have no direction or width. Screen a 1 m vicinity.
            features = [(node, point.buffer(1)) for node, point in features]
        matches = contacts(features, shapes)
        print(key, len(features), 'features', len(matches), 'footprints')
        for i, result in matches.items():
            hits[i][key] = result
    nearest, distances = index.query_nearest(shapes, return_distance=True)
    totals = defaultdict(Counter)
    # Resolve equal distances by track ID, independently of STRtree traversal order.
    order = np.lexsort((nearest[1], nearest[0]))
    seen = set()
    classes = Counter()
    access_counts = Counter()
    for i, j, distance in zip(*nearest[:, order], distances[order]):
        if i in seen:
            continue
        seen.add(i)
        site, key, row, solid, context = objects[i]
        counts = totals[site.split('/')[0]]
        counts['trees' if key.startswith('t') else 'props'] += 1
        tags = hits.get(i, {})
        counts.update(tags.keys())
        gap = distance - HALF
        kind, a, b, line = graph[j]
        if gap < 0:
            counts['connector' if kind else 'lane'] += 1
        show_bar = site == 'malls' and row[0] == 'clear_bar'
        name = site + '/' + key
        entry = review.get(name)
        focus = gap < 0 or show_bar or bool(tags.keys() & {'entrance', 'crossing', 'crossing-node'})
        if entry:
            verify(entry, row, j, gap, tags, stage)
            checked[entry['decision']] += 1
        elif args.verify and focus:
            raise ValueError(f'unreviewed contact for {name}')
        if gap >= 0 and not tags:
            counts['outside'] += 1
            if not show_bar and not entry:
                continue
        point = shp.Point(shp.shortest_line(solid, line).coords[-1])
        road = centers.nearest(point)
        way = ways[road]
        offset = 0 if context == 'tree' else row[4]
        label = classify(gap, tags, way in elevated, offset != 0)
        if tags or gap < 0:
            classes[label] += 1
        for layer in ('entrance', 'crossing'):
            if layer in tags:
                access_counts[(layer, 'tree' if context == 'tree' else 'prop')] += 1
        if gap >= 0 and not show_bar and not args.all:
            continue
        details = ' '.join(f'{k}={ref}/{area:.5f}' for k, (ref, area, _) in tags.items())
        if entry:
            details += f" {entry['decision']}={entry['reason']}"
        elif not focus:
            if label == 'level-review':
                details += ' stay=Grade or height offset uncertain and no track or access conflict.'
            elif 'island' in tags:
                details += ' stay=Island contact clear of tracks and access corridors.'
            else:
                details += ' stay=Paving contact alone without a track or access conflict.'
        print(site, key, *row[:3], context, label, f'track={j} kind={kind} refs={a},{b}',
              f'gap={gap:+.4f} nearest-way={way} road-index={road} offset={offset:+.3f}',
              pavement(profiles.get(road), solid, point), terrain(site, solid, point, offset), details)
    if len(seen) != len(objects):
        raise ValueError('unmeasured footprint')
    if sum(checked.values()) != len(review):
        raise ValueError('missing reviewed placement')
    if review:
        print(stage, 'reviewed', sum(checked.values()), 'move', checked['move'], 'stay', checked['stay'])
    print('contact classes', dict(classes), 'access', dict(access_counts))
    for site, counts in totals.items():
        print(site, dict(counts))


if __name__ == '__main__':
    main()
