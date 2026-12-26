"""The Trolley Barn, Mill District, North Amherst.

MEASURED: survey ring, lidar roof planes and central raised roof, terrain.
FOUND: Mill District's 3 Amigos photo and Amherst Indy's earlier Cisco's
Cafe photo show blue lap siding, dark trim, paired storefront panes,
matte black awnings and gooseneck lamps.
INFERRED: opening spacing outside the photographed span.
MADE UP: rear and end openings, utility details.
"""
import os
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, turned, uv, wall
from letters import sign

NAME = 'cloud_survey_22_ma_115200_907720'
IDS = ['ma-115200_907720']
ANGLE = -18.06
RIDGE = -1.38
CLAP = '#587884'
TRIM = '#383536'
GLASS = '#536a72'
AWNING = '#3c3b3b'
ROOF = '#676968'


def roof_height(u, v):
    return 12.55 + .002 * u - .421 * abs(v - RIDGE)


def window(center, width, low, high, bars=(0, 1)):
    return W(center, width, low, high, bars=bars, depth=.14,
             frame=TRIM, glass=GLASS, head=None, sill=False)


def facade(mesh, a, b, side, lod):
    def finish(m, length):
        za, zb = roof_height(*a), roof_height(*b)
        eave = min(za, zb)
        doors = []
        lights = []
        if side == 'street':
            for x in (3.1, 11.8, 19.5, 29.9):
                doors.append(W(x, 1.25, .05, 2.15, door=True, depth=.19,
                               frame=TRIM, leaf=TRIM, glass=GLASS, head=None, sill=False))
            for x, width in ((6.6, 4.6), (15.7, 3.9), (22.7, 4.5), (26.8, 3.5), (32.8, 2.6)):
                doors.append(window(x, width, .70, 3.13, (1, 0)))
                lights.append((x, width))
            for x in (2.6, 6.2, 9.9, 13.3, 16.5, 20.2, 23.6, 27, 30.5, 33):
                doors.append(window(x, 1.46, 5.35, 7.72))
        elif side == 'rear':
            for x in (4, 10, 16, 22, 28, 32):
                doors.extend([window(x, 1.7, 1.22, 3.04), window(x, 1.4, 5.4, 7.65)])
            doors.append(W(19, 1.05, .04, 2.14, door=True, head=None,
                           leaf=TRIM, frame=TRIM, sill=False))
        else:
            for x in (length * .30, length * .69):
                doors.extend([window(x, 1.25, 1.01, 2.55), window(x, 1.40, 5.48, 7.70)])
        wall(m, length, -1.03, eave - .055, CLAP, doors, lod, 'clapboard')
        if side in ('east', 'west'):
            va, vb = a[1], b[1]
            ratio = (RIDGE - va) / (vb - va)
            u = a[0] + ratio * (b[0] - a[0])
            peak = (length * ratio, 0, roof_height(u, RIDGE))
            m.poly([(0, 0, eave - .055), (length, 0, eave - .055),
                    (length, 0, zb), peak, (0, 0, za)], 'clapboard', CLAP)
        else:
            m.poly([(0, 0, eave - .055), (length, 0, eave - .055),
                    (length, 0, zb), (0, 0, za)], 'clapboard', CLAP)
        if lod:
            return
        for x, width in lights:
            left, right = x - width / 2 - .13, x + width / 2 + .13
            m.poly([(left, -1.06, 2.75), (right, -1.06, 2.75),
                    (right, -.07, 4.02), (left, -.07, 4.02)], 'paint', AWNING)
            m.poly([(right, -1.06, 2.725), (left, -1.06, 2.725),
                    (left, -.07, 3.995), (right, -.07, 3.995)], 'paint', AWNING)
            bx(m, left, right, 0, .075, 4.03, 4.72, AWNING, 'metal_panel', 'b')
            for lamp in (x - width * .27, x + width * .27):
                bx(m, lamp - .095, lamp + .095, 0, .045, 4.58, 4.83, TRIM, 'metal', 'b')
                points = [(lamp, -.04, 4.73), (lamp, -.18, 4.91),
                          (lamp, -.38, 4.90), (lamp, -.51, 4.64)]
                for p, q in zip(points, points[1:]):
                    m.tube(p, q, .026, n=6, slot='metal', color=TRIM)
                m.tube((lamp, -.51, 4.64), (lamp, -.51, 4.54), .14,
                       n=10, slot='metal', color=TRIM)
        if side == 'street':
            # The photographed entrance has a shallow shingled hood, heavy
            # brackets and glazed sidelights beside its door.
            for center in (11.8, 19.5):
                left, right = center - 1.10, center + 1.10
                m.poly([(left, -1.05, 2.88), (right, -1.05, 2.88),
                        (right, 0, 3.32), (left, 0, 3.32)], 'roof_asphalt', ROOF)
                m.poly([(right, -1.05, 2.85), (left, -1.05, 2.85),
                        (left, 0, 3.29), (right, 0, 3.29)], 'wood', TRIM)
                bx(m, left, right, .98, 1.08, 2.81, 2.91, TRIM, 'wood', 'b')
                for x in (left + .14, right - .14):
                    m.tube((x, -.09, 2.08), (x, -.94, 2.87), .065,
                           n=4, slot='wood', color=TRIM)
                bx(m, left + .24, right - .24, 0, .28, -.09, .055,
                   '#9e9b8e', 'concrete', 'b')
            sign(m, '3 AMIGOS', 24.5, -.082, 4.25, .37, 0, .05, 'paint', '#e4dfcd', lod=lod)
        for x in (.14, length - .14):
            bx(m, x - .055, x + .055, 0, .078, -.21, eave - .08, TRIM, 'metal', 'b')
    face(mesh, a, b, finish)


def draw(mesh, record, lod, pieces):
    footprint = orient(Polygon(uv(record['ring'], ANGLE)), sign=1)
    ring = list(footprint.exterior.coords)[:-1]
    for low, high in ((-15, RIDGE), (RIDGE, 15)):
        panel = orient(footprint.intersection(box(-25, low, 25, high)), sign=1)
        mesh.poly([(u, v, roof_height(u, v)) for u, v in list(panel.exterior.coords)[:-1]],
                  'roof_asphalt', ROOF)
    sides = ('rear', 'east', 'street', 'west')
    for a, b, side in zip(ring, ring[1:] + ring[:1], sides):
        facade(mesh, a, b, side, lod)
    # Central raised roof recorded by the lidar.
    mesh.box(-1.1, 1.25, -2.9, .65, 11.68, 13.6, 'clapboard', CLAP, 'du')
    for a, b in ((-1.1, .075), (.075, 1.25)):
        def top(x):
            return 14.56 - .82 * abs(x - .075)
        mesh.poly([(a, -2.95, top(a)), (b, -2.95, top(b)),
                   (b, .70, top(b)), (a, .70, top(a))], 'roof_asphalt', ROOF)
    for v, order in ((-2.9, (-1.1, 1.25)), (.65, (1.25, -1.1))):
        a, b = order
        mesh.poly([(a, v, 13.59), (b, v, 13.59), (.075, v, 14.56)], 'clapboard', CLAP)


draw.angle = ANGLE
build = turned(draw)
