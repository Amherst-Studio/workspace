"""Generate paired TerrainProbe cases and reconcile their Unity logs.

python3 world_routes.py plan STREAM NEW_DIR [--crossings test_crossings.csv]
Run each CSV named in manifest.json through a graphics-enabled AMHERST_TESTS
player with AMHERST_SHOTS pointing at the CSV, -amherstTest -shotTour
-logFile LOG_DIR/<batch>.log. Use an empty log directory per player build.
python3 world_routes.py check NEW_DIR LOG_DIR results.csv

These are independent straight coasts, not continuous steering or traffic
tests. Crossing mode walks both ways automatically. Short links that cannot
be tested safely by TerrainProbe are recorded separately for manual review.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
import re

HEADER = 'name eyeX eyeZ aimX aimZ eyeHeightAboveGround fovDegrees hour weather mode settleSeconds'.split()


def segments(source, coords, skipped):
    if len(coords) < 4 or len(coords) % 2 or not all(map(math.isfinite, coords)):
        raise ValueError(f'invalid polyline {source}')
    points = list(zip(coords[::2], coords[1::2]))
    for edge, (a, b) in enumerate(zip(points, points[1:])):
        length = math.dist(a, b)
        # Leave float32 rounding headroom above the 1 m player minimum.
        # Do not extend through an intersection or a building to reach it.
        if length < 1.01:
            skipped.writerow([source, edge, *a, *b, round(length, 4)])
            continue
        pieces = math.ceil(length / 20)
        start = a
        for j in range(1, pieces + 1):
            if j == pieces:
                end = b
            else:
                end = tuple(round(x + (y-x)*j/pieces, 3) for x, y in zip(a, b))
            yield (f'{source}_{edge}_{j}', start, end)
            start = end


def buried_ids(stream, roads):
    """Match the service spurs WorldData removes from routing and ground paint."""
    path = stream/'overpasses.bin'
    if not path.exists():
        return set()
    ids = json.loads(path.read_bytes()).get('buried', [])
    if not isinstance(ids, list) or any(type(i) is not int or not 0 <= i < len(roads) for i in ids):
        raise ValueError('invalid buried road indices')
    if len(set(ids)) != len(ids) or any(roads[i][1] != 0 or len(roads[i][2]) != 4 for i in ids):
        raise ValueError('review underground links')
    return set(ids)


def plan(stream, out, pairs=64, crossings=None):
    if pairs < 1:
        raise ValueError('pairs must be positive')
    records = json.loads((stream/'routes.bin').read_text())['roads']
    buried = buried_ids(stream, records)
    roads = [r[2] for r in records]
    # Mirror Lake27Data.AddRoads, preserving the player's route indices.
    lake = stream/'lake'/'places.json'
    if lake.exists():
        roads.extend(r[3] for r in json.loads(lake.read_text())['roads'])
    tracks = json.loads((stream/'rural.json').read_text())['tracks']
    if not roads or not tracks:
        raise ValueError('missing road or farm network')
    out.mkdir(parents=True)
    batches = {}
    counts = Counter()

    def export(group, spans, mode):
        spans.sort(key=lambda s: (s[1][1]//144, s[1][0]//144, s[0]))
        counts[group] = len(spans)*2
        for offset in range(0, len(spans), pairs):
            name = f'{group}-{offset//pairs:05d}'
            batch = out/(name+'.csv')
            with batch.open('x', newline='') as f:
                writer = csv.writer(f, lineterminator='\n')
                writer.writerow(HEADER)
                for key, a, b in spans[offset:offset+pairs]:
                    if mode == 'crossing':
                        writer.writerow([key, *a, *b, 2, 60, 14, 0, mode, 0])
                    else:
                        writer.writerow([key+'A', *a, *b, 2, 60, 14, 0, mode, 0])
                        writer.writerow([key+'B', *b, *a, 2, 60, 14, 0, mode, 0])
            batches[name] = hashlib.sha256(batch.read_bytes()).hexdigest()

    with (out/'short-links.csv').open('x', newline='') as f:
        skipped = csv.writer(f, lineterminator='\n')
        skipped.writerow('source edge x z endX endZ metres'.split())
        for label, paths in [('road', roads), ('farm', tracks)]:
            spans = [part for i, path in enumerate(paths)
                     if label != 'road' or i not in buried
                     for part in segments(f'{label}{i}', path, skipped)]
            export(label+'-drive', spans, 'coast')
            if label == 'farm':
                export('farm-walk', spans, 'crossing')
    if crossings:
        spans = []
        seen = set()
        with crossings.open() as f:
            for row in csv.DictReader(f):
                key = row['name']
                a, b = [(float(row[p+'X']), float(row[p+'Z'])) for p in ('eye', 'aim')]
                if (not re.fullmatch(r'\w+', key) or key in seen or row['mode'] != 'crossing'
                        or not 1.01 <= math.dist(a, b) <= 23.99):
                    raise ValueError(f'invalid crossing {key}')
                spans.append((key, a, b))
                seen.add(key)
        if not seen:
            raise ValueError('empty crossing list')
        export('terrain-walk', spans, 'crossing')
    if not batches:
        raise ValueError('no testable links')
    with (out/'short-links.csv').open() as f:
        short = sum(1 for _ in csv.DictReader(f))
    summary = dict(roads=len(roads), buried=sorted(buried), tracks=len(tracks), directions=counts, shortLinks=short)
    (out/'manifest.json').write_text(json.dumps(dict(**summary, batches=batches), indent=2)+'\n')
    return summary


def classify(mode, length, fields):
    """Use the survey's travel tolerances and capture limits, in metres."""
    def value(key):
        v = float(fields[key])
        if not math.isfinite(v) or (key != 'travel' and v < 0):
            raise ValueError(key)
        return v

    try:
        distance, side = value('travel'), value('side')
        if mode == 'crossing':
            reset, step, blocked = value('reset'), value('step'), value('blocked')
            if reset:
                return 'reset'
            if distance < length-.031:
                return 'blocked' if blocked else 'short'
            # A coarse mask hit alone does not mean the motor stopped.
            if step > .42 or side > .5:
                return 'deviation'
        else:
            measured, start = value('length'), value('start')
            hits, rules, air, loss = map(value, ['impacts', 'rules', 'air', 'loss'])
            if abs(length-measured) > .005 or start > .1:
                return 'misplaced'
            if hits:
                return 'impact'
            if rules:
                return 'blocked'
            if distance < measured-.01:
                return 'short'
            if air > 15 or side > 1 or loss > 2:
                return 'deviation'
    except (KeyError, ValueError):
        return 'invalid'
    return 'clear'


def reconcile(rows, lines):
    expected = {}
    names = set()
    for row in rows:
        name, mode = row.get('name'), row.get('mode')
        if not isinstance(name, str) or not re.fullmatch(r'\w+', name) or mode not in ('coast', 'crossing'):
            raise ValueError('invalid probe metadata')
        if name in names:
            raise ValueError('duplicate probe name')
        names.add(name)
        try:
            eye_x, eye_z, aim_x, aim_z = (float(row[key]) for key in ('eyeX', 'eyeZ', 'aimX', 'aimZ'))
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            raise ValueError('invalid probe coordinates') from exc
        length = math.hypot(eye_x - aim_x, eye_z - aim_z)
        if not math.isfinite(length) or length <= 0:
            raise ValueError('invalid probe length')
        for sign in (['1', '-1'] if mode == 'crossing' else ['']):
            expected[name, sign] = mode, length
    results = {}
    recorded = []
    truncated = False
    for line in lines:
        if 'AMHERST terrain ' not in line:
            continue
        parts = line.split('AMHERST terrain ', 1)[1].split()
        if parts[:2] == ['survey', 'recorded']:
            recorded.append(parts[2:])
            continue
        if parts[:1] not in (['leg'], ['coast']):
            continue
        walk = parts[0] == 'leg'
        field_start = 3 if walk else 2
        if len(parts) < field_start:
            truncated = True
            continue
        key = parts[1], parts[2] if walk else ''
        if key not in expected or key in results:
            raise ValueError(f'unexpected or duplicate probe {key}')
        data = {}
        for token in parts[field_start:]:
            field, _, value = token.partition('=')
            if not field or not value:
                results[key] = 'invalid'
                break
            if field in data:
                raise ValueError('duplicate probe field')
            data[field] = value
        else:
            mode, length = expected[key]
            results[key] = classify(mode, length, data)
    complete = (not truncated and results.keys() == expected.keys()
                and recorded == [[str(len(names)), 'segments']])
    for key in expected:
        status = results.get(key, 'missing')
        yield (*key, 'incomplete' if status == 'clear' and not complete else status)


def check(plan_dir, logs, report):
    manifest = json.loads((plan_dir/'manifest.json').read_text())
    counts = Counter()
    with report.open('x', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['batch', 'name', 'direction', 'result'])
        for name, digest in manifest['batches'].items():
            batch = plan_dir/(name+'.csv')
            if hashlib.sha256(batch.read_bytes()).hexdigest() != digest:
                raise ValueError(f'changed batch {name}')
            with batch.open() as shots:
                rows = list(csv.DictReader(shots))
            log = logs/(name+'.log')
            lines = log.read_text(errors='replace').splitlines() if log.exists() else []
            for key, sign, status in reconcile(rows, lines):
                counts[status] += 1
                writer.writerow([name, key, sign, status])
    if not counts or sum(counts.values()) != sum(manifest['directions'].values()):
        raise ValueError('probe coverage disagrees with manifest')
    return counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='action', required=True)
    make = sub.add_parser('plan')
    make.add_argument('stream', type=Path)
    make.add_argument('out', type=Path)
    make.add_argument('--pairs', type=int, default=64)
    make.add_argument('--crossings', type=Path)
    verify = sub.add_parser('check')
    for name in ('plan_dir', 'logs', 'report'):
        verify.add_argument(name, type=Path)
    args = vars(parser.parse_args())
    if args.pop('action') == 'plan':
        print(json.dumps(plan(**args)))
    else:
        counts = check(**args)
        print(json.dumps(counts))
        raise SystemExit(0 if set(counts) == {'clear'} else 1)
