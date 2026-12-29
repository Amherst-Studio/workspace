"""Turn inspector edges within 4 m of a road into bidirectional player probes.

Run road_edge_probes.py STREAM INSPECTION OUTPUT. Requires routes.bin,
the inspector's edges.csv and a new output directory. The report groups
junctions by edge, retaining all matching road IDs. These are straight
crossings of the flagged mesh edges, not drives along the road.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import shapely as sh

from world_routes import HEADER, buried_ids

DELTAS = {'E': (3, 0), 'S': (0, 3), 'SW': (-3, 3)}


def close_edges(edges, roads):
    # Keep original route indices, including gaps where a path was skipped.
    lines = []
    ids = []
    for i, coords in enumerate(roads):
        if coords is None:
            continue
        points = np.asarray(coords, dtype=float).reshape(-1, 2)
        if len(points) < 2 or not np.isfinite(points).all():
            raise ValueError(f'Invalid route {i}')
        lines.append(sh.LineString(points))
        ids.append(i)
    if not lines:
        raise ValueError('No road geometry')
    tree = sh.STRtree(lines)
    seen = set()
    for edge in edges:
        x, z, direction = int(edge['x']), int(edge['z']), edge['direction']
        key = x, z, direction
        if key in seen or direction not in DELTAS:
            raise ValueError(f'Duplicate or invalid edge {key}')
        seen.add(key)
        dx, dz = DELTAS[direction]
        span = sh.LineString([(x, z), (x+dx, z+dz)])
        hits = tree.query(span, predicate='dwithin', distance=4)
        if len(hits):
            matches = sorted((span.distance(lines[i]), ids[i]) for i in hits)
            yield key, matches


def export(stream, inspection, output):
    records = json.loads((stream/'routes.bin').read_bytes())['roads']
    buried = buried_ids(stream, records)
    roads = [r[2] if r[1] >= 0 and i not in buried else None for i,r in enumerate(records)]
    lake = stream/'lake/places.json'
    if lake.exists():
        roads.extend(r[3] for r in json.loads(lake.read_bytes())['roads'])
    with (inspection/'edges.csv').open() as f:
        matches = sorted(close_edges(csv.DictReader(f), roads),
                         key=lambda item: (item[0][1], item[0][0], item[0][2]))
    output.mkdir(parents=True, exist_ok=False)
    with (output/'roads.csv').open('x', newline='') as report, (output/'walk.csv').open('x', newline='') as probes:
        near = csv.writer(report, lineterminator='\n')
        walk = csv.writer(probes, lineterminator='\n')
        near.writerow(['name', 'x', 'z', 'direction', 'gap_m', 'roads'])
        walk.writerow(HEADER)
        for i, ((x, z, direction), hits) in enumerate(matches):
            dx, dz = DELTAS[direction]
            name = f'cut{i}{direction}'
            near.writerow([name, x, z, direction, round(hits[0][0], 4),
                           ' '.join(str(road) for _, road in hits)])
            walk.writerow([name, x, z, x+dx, z+dz, 2, 60, 14, 0, 'crossing', 0])
    return len(matches)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stream', 'inspection', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    n = export(args.stream, args.inspection, args.output)
    print(n, 'road-adjacent edges,', 2*n, 'walking directions')
