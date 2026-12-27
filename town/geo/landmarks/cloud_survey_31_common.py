"""Measured roofs and service courts of three like hipped blocks at The Boulders."""
import math
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_route9_common import Body, Polygon, W, at, bx, hipped, stand, tile

NAME, IDS = 'cloud_survey_31_common', []
TRIM = '#d6d2c7'
ROOF = '#88877d'
GLASS = '#38464b'
CONCRETE = '#9a978a'


def ground(id_):
    text = (Path(__file__).resolve().parents[1] / 'scan/ground-survey-31.txt').read_text()
    section = text.split(f'## {id_}\n', 1)[1].split('## ', 1)[0]
    points = []
    for match in re.finditer(r'\(([-\d.]+),([-\d.]+)\) to \(([-\d.]+),([-\d.]+)\): ([-\d. ]+)', section):
        x, y, a, b = map(float, match.groups()[:4])
        heights = [float(value) for value in match[5].split()]
        for i, z in enumerate(heights):
            t = i / max(1, len(heights) - 1)
            points.append((x + (a - x) * t, y + (b - y) * t, z))

    def at_ground(x, y):
        p = min(points, key=lambda p: (p[0] - x)**2 + (p[1] - y)**2)
        return p[2]

    return at_ground


def draw(record, lod, mesh, *, courts, color, hips, link, cap):
    ring = record['ring']
    gz = ground(record['id'])
    low_ridge, ridge_x = link
    pitch = .55
    eaves = Polygon(ring).buffer(.15, join_style=2)
    lower = Body(eaves,
                 [(pitch, 0, low_ridge - pitch * ridge_x),
                  (-pitch, 0, low_ridge + pitch * ridge_x), (0, 0, low_ridge)],
                 color=ROOF)
    # The square entry enclosure and link lean-tos sit below the continuous spine.
    entry = Body((-8.38, 8.38, -1.74, 1.82), [(0, 0, 3.24)],
                 slot='roof_membrane', color='#78776e', thick=.12)
    roofs = [lower, entry]
    for u0, u1, y0, y1, eave, peak in hips:
        roofs.append(hipped(u0, u1, y0, y1, eave, .52, cap=peak,
                            over=.18, color=cap))

    # The aerial resolves two small gabled interruptions on each link slope.
    rear = -courts
    for y in (-12.85, -8.98, 8.81, 12.67):
        u0, u1 = sorted((rear * 1.35, rear * 4.58))
        roofs.append(Body((u0, u1, y - .89, y + .89),
                          [(0, .56, 5.58 - .56 * y),
                           (0, -.56, 5.58 + .56 * y)],
                          color=ROOF, thick=.14))

    def look(zone, neighbour, length, side, a, b):
        lengthwise = side in ('E', 'W')
        service = side == ('W' if courts < 0 else 'E')
        middle = abs((a[1] + b[1]) / 2) < 3.5
        ops = []
        doors = []
        if length > 1.65:
            count = max(1, round(length / (3.85 if lengthwise else 3.25)))
            for i in range(count):
                x = (i + .5) * length / count
                t = x / length
                u = a[0] + (b[0] - a[0]) * t
                v = a[1] + (b[1] - a[1]) * t
                z = max(-1.1, gz(u, v) + .10)
                if (service and lengthwise and (middle or i % 2 == 0)) or (
                    lengthwise and middle and length < 4.5
                ):
                    width = 1.7 if not middle else 1.14
                    ops.append(W(x, width, z, z + 2.10, depth=.17, bars=(1, 1),
                                 frame=TRIM, glass=GLASS, sill=False))
                    doors.append((x, z, width))
                else:
                    ops.append(W(x, 1.22, z + .77, z + 2.03, bars=(0, 1),
                                 depth=.14, frame=TRIM, glass=GLASS))
                if not middle:
                    ops.append(W(x, 1.16, 3.45, 4.64, bars=(0, 1),
                                 depth=.14, frame=TRIM, glass=GLASS))

        def details(f, length, kept):
            if lod:
                return
            for x, z, width in doors:
                if not any(abs(o['x0'] - (x - width / 2)) < .02 for o in kept):
                    continue
                bx(f, x - width / 2 - .14, x + width / 2 + .14, 0, .67,
                   z - .18, z - .015, CONCRETE, 'concrete', 'b')
                bx(f, x + .13, x + .17, -.13, -.07, z + .95, z + 1.1, '#524f45', 'metal')
                if at(f.top, x) > z + 2.61:
                    bx(f, x - .16, x + .16, .03, .17, z + 2.29, z + 2.47, TRIM, 'metal')

        return dict(color=color, slot='clapboard', ops=ops,
                    base=(.35, 'brick', '#82695b'), extra=details)

    zones = tile(ring, [], ('block', 0, dict(bodies=roofs)))
    stand(mesh, zones, lod, -1.42, look)
