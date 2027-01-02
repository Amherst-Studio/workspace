"""Resolve the approved fade entrance from the protected GAME mesh. Never edit it."""
import json
import math
import struct
import zlib
from pathlib import Path

OUTLINE = [(-3.7, .85), (3.7, .85), (3.7, 5.2), (9, 5.2), (9, 10.5),
           (14, 10.5), (14, 19.25), (-14, 19.25), (-14, 10.5),
           (-9, 10.5), (-9, 5.2), (-3.7, 5.2)]


def placement(folder):
    from shapely.geometry import Polygon
    record = 'toa-9503'
    root = Path(__file__).resolve().parents[3]
    table = json.loads((root / 'town/geo/records/buildings.json').read_text())
    item = next(b for b in table if b['id'] == record)
    (anchor,) = item['game']
    folder = Path(folder)
    index = json.loads((folder / 'index.bin').read_text())
    key = ','.join(str(math.floor(v / 144)) for v in anchor)
    offset, length, _ = index[key]
    with (folder / 'world.bin').open('rb') as stream:
        stream.seek(offset)
        tile = zlib.decompress(stream.read(length))
    n, = struct.unpack_from('<I', tile)
    boxes = json.loads(tile[4:4+n])[1]
    (box,) = [b for b in boxes if math.dist(b[:2], anchor) < .05]
    points = list(zip(box[5][::2], box[5][1::2]))
    if len(points) != 16:
        raise ValueError('Review the changed exterior before packing Number 47')
    a, b = points[5:7]
    span = math.dist(a, b)
    c, s = (b[0]-a[0])/span, (b[1]-a[1])/span
    origin = tuple((u+v)/2 for u, v in zip(a, b))
    shell = Polygon([((x-a[0])*c+(y-a[1])*s-span/2, (y-a[1])*c-(x-a[0])*s)
                     for x, y in points])
    if abs(span-9.184) > .02 or not shell.buffer(-.80).covers(Polygon(OUTLINE)):
        raise ValueError('Number 47 no longer fits this game shell')
    # The room frame starts at the facade. Its interior glass is .85 m in.
    # This protected exterior has an absolute model-floor datum.
    return record, origin, math.degrees(math.atan2(-s, -c)) % 360, 3.675
