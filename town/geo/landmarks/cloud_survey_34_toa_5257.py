"""Amherst Zion Church, the former North Amherst Congregational Church.

MEASURED: nave roof, lower east addition and three tower levels.
FOUND: Federal pediment, triple recessed arches, dark shutters and tiered tower.
https://npgallery.nps.gov/AssetDetail/NRIS/91001824
INFERRED: colors from recent aerial and historic tonal contrast.
MADE UP: east annex openings and minor rear fittings.
"""
import math
import sys
from pathlib import Path

from shapely import box, orient_polygons
from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import panel, shell
from old_campus_common import Mesh, W, arc, bays, bx, face, q, uv, wall

NAME = 'cloud_survey_34_toa_5257'
IDS = ['toa-5257']

WHITE = '#deded5'
TRIM = '#ece9da'
SHUTTER = '#383e39'
ROOF = '#777b77'
STONE = '#97958a'


def windows(positions, h0, h1, width=1.15):
    return [W(x, width, h0, h1, frame=TRIM, bars=(1, 2), head=None,
              depth=.16) for x in positions]


def side_shutters(m, positions, low, high):
    for x in positions:
        for start in (x - .92, x + .60):
            bx(m, start, start + .32, .022, .065, low, high, SHUTTER, 'wood', '')


def nave_face(model, start, end, h0, h1, lod):
    if max(start[0], end[0]) < -12.1:
        return  # The continuous entrance wall is laid out separately.

    def draw(m, length):
        eave = min(h0, h1)
        side = abs(start[0] - end[0]) > 14
        positions = bays(length, 6, .72) if side else []
        ops = windows(positions, 1.32, 3.22) + windows(positions, 5.22, 7.38)
        if not side and length > 4.2 and eave < 6:
            ops = windows(bays(length, max(1, round(length / 3.5)), .35), 1.00, 2.40)
        wall(m, length, -1.45, .58, STONE, lod=lod, slot='stone')
        wall(m, length, .58, eave, WHITE, ops, lod, 'clapboard')
        panel(m, [(0, 0, eave), (length, 0, eave), (length, 0, h1), (0, 0, h0)],
              'clapboard', WHITE)
        if not lod:
            side_shutters(m, positions, 1.32, 3.22)
            side_shutters(m, positions, 5.22, 7.38)
        if side:
            m.poly([(0, -.36, h0 - .18), (length, -.36, h1 - .18),
                    (length, 0, h1), (0, 0, h0)], 'roof_asphalt', ROOF)
            bx(m, 0, length, .29, .36, eave - .43, eave - .18, TRIM, 'wood', '')

    face(model, start, end, draw)


def painted_arch(m, opening):
    inside, outside = arc(opening), arc(opening, grow=.34)
    for left, right, upper_right, upper_left in zip(inside, inside[1:], outside[1:], outside):
        m.poly([(x, -.047, z) for x, z in (upper_left, left, right, upper_right)],
               'wood', TRIM)
    x = (opening['x0'] + opening['x1']) / 2
    z = opening['z1']
    q(m, x-.16, x+.16, z-.02, z+.46, .106, TRIM, 'wood')


def entrance(m, length):
    center = length / 2
    starts = [center - 2.90, center, center + 2.90]
    doors = [W(x, 1.33, .38, 2.67, arch=True, door=True, frame=TRIM,
               leaf='#736c5d', depth=.40) for x in starts]
    lights = windows(starts, 5.02, 7.09, 1.23)
    wall(m, length, -1.06, .38, STONE, slot='stone')
    wall(m, length, .38, 9.0, WHITE, doors + lights, slot='clapboard')
    for door in doors:
        painted_arch(m, door)
    q(m, 0, length, 8.66, 9.05, .12, TRIM, 'wood')
    for x in (center - 4.43, center - 1.52, center + 1.52, center + 4.43):
        bx(m, x - .16, x + .16, .01, .14, .42, 8.66, TRIM, 'wood', '')
    side_shutters(m, starts, 5.02, 7.09)
    for ix, depth in enumerate((1.10, .82, .53)):
        bx(m, center - 3.78, center + 3.78, 0, depth,
           -.24 + ix * .19, .00 + ix * .19, STONE, 'stone', '')


def tower(m, lod):
    x, y = -9.85, -.25
    for half, low, high, opening in ((2.38, 10.20, 15.26, False),
                                      (1.82, 15.26, 20.19, True)):
        corners = [(x-half, y-half), (x+half, y-half),
                   (x+half, y+half), (x-half, y+half)]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            def draw(f, length):
                if opening:
                    ops = [W(length/2, 1.16, low+.82, high-.74, arch=True,
                             frame=TRIM, glass='#363b38', depth=.26, bars=(0, 3), head=None)]
                else:
                    ops = [W(length/2+dx, .52, low+1.02, high-.87,
                             frame=TRIM, glass='#363b38', depth=.20, bars=(0, 1), head=None)
                           for dx in (-.42, .42)]
                wall(f, length, low, high, WHITE, ops, lod, 'wood')
                if opening and not lod:
                    painted_arch(f, ops[0])
            face(m, a, b, draw)
        m.box(x-half-.19, x+half+.19, y-half-.19, y+half+.19,
              high-.18, high+.13, 'wood', TRIM)

    def octagon(radius, z):
        return [(x+radius*math.cos(k*math.tau/8), y+radius*math.sin(k*math.tau/8), z)
                for k in range(8)]

    rings = [octagon(1.50, 20.31), octagon(1.38, 22.54),
             octagon(1.53, 22.62), octagon(.18, 23.20)]
    for (low, high), material, color in zip(zip(rings, rings[1:]),
                                            ('wood', 'wood', 'metal'), (WHITE, TRIM, ROOF)):
        for i in range(8):
            k = (i+1)%8
            m.poly([low[i], low[k], high[k], high[i]], material, color)
    m.poly(rings[-1], 'metal', ROOF)
    m.tube((x, y, 23.18), (x, y, 23.86), .055, n=8, slot='metal', color=SHUTTER)


def build(record, lod, mesh, pieces):
    angle = 7.1
    ring = orient_polygons(Polygon(uv(record['ring'], angle)))
    model = Mesh()
    cells = [
        (box(-20, -12, 9.64, 13), [(0, .49, 12.96), (0, -.51, 12.69)]),
        (box(9.64, -12, 12.0, 5.22), [(0, .49, 10.52), (0, -.51, 10.25)]),
        (box(9.64, 5.22, 16, 13), [(0, 0, 4.12)]),
        (box(12.0, -12, 16, 5.22), [(0, 0, 4.12)]),
    ]
    shell(model, ring, cells, nave_face, ROOF, WHITE, lod, exact_walls=True)
    points = list(ring.exterior.coords)
    west = next((a, b) for a, b in zip(points, points[1:]) if max(a[0], b[0]) < -12.1)
    face(model, *west, entrance)
    a, b = west
    ridge = (12.69 - 12.96)
    t = (ridge - a[1]) / (b[1] - a[1])
    center = (a[0] + t * (b[0] - a[0]), ridge)
    height = lambda y: min(12.96+.49*y, 12.69-.51*y)
    model.poly([(*a, 9), (*b, 9), (*b, height(b[1])),
                (*center, height(ridge)), (*a, height(a[1]))], 'wood', WHITE)
    def fanlight(f, length):
        x = t * length
        for step in range(12):
            u, v = step * math.pi/12, (step+1)*math.pi/12
            f.poly([(x, -.026, 10.0),
                    (x+1.07*math.cos(v), -.026, 10.0+.55*math.sin(v)),
                    (x+1.07*math.cos(u), -.026, 10.0+.55*math.sin(u))],
                   'glass', '#4e544f')
        for u in (-.52, 0, .52):
            q(f, x+u-.018, x+u+.018, 10, 10+.55*math.sqrt(1-(u/1.07)**2),
              .034, TRIM, 'wood')
    face(model, *west, fanlight)
    tower(model, lod)
    mesh.add(model, yaw=math.radians(angle))
