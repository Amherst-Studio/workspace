"""Measure generated map footprints against the committed R13L traffic paths."""
import json
import math
from pathlib import Path
import struct
import zlib

import numpy as np
import shapely as shp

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


def main():
    graph = list(tracks((ROOT / 'town/people/out/roads.bin').read_bytes()))
    index = shp.STRtree([t[3] for t in graph])
    district = read('town/malls/out/malls.json')
    for i, row in enumerate(district['placements']):
        solid = footprint(row, district['models'][row[0]])
        if solid.is_empty:
            continue
        j = index.nearest(solid)
        gap = solid.distance(graph[j][3]) - HALF
        if gap < 0:
            print(i, row[:3], j, graph[j][0], round(gap, 4))


if __name__ == '__main__':
    main()
