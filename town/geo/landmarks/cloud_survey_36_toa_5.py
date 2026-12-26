"""Notch Visitors Center, Mount Holyoke Range State Park.

Measured: ring and grade from the survey, roof breaks from lidar cross-sections.
Found: low wings, raised gable, block chimney, dark fascia and timber-clad
entrance in the exterior photo. The path approaches from the southwest.
Inferred: exact opening widths, chimney offset and roof vent sizes.
Invented: modest service door and openings on the unphotographed sides.
"""
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_36_toa_5'
IDS = ['toa-5']
ANGLE = 33.04
WOOD = '#8c765e'
FASCIA = '#955f41'
GLASS = '#252a28'
BLOCK = '#99958f'
LOW_ROOF = '#4a4946'
HIGH_ROOF = '#6a665e'
EAVE = 4.18
WEST_BREAK, RIDGE, EAST_BREAK = -2.9, 1.7, 5.9
PEAK = 6.89


def roof_height(v):
    if v < RIDGE:
        fraction = (v - WEST_BREAK) / (RIDGE - WEST_BREAK)
    else:
        fraction = (EAST_BREAK - v) / (EAST_BREAK - RIDGE)
    return EAVE + max(0, fraction) * (PEAK - EAVE)


def roof(mesh, footprint):
    outline = footprint.buffer(.24, join_style=2)
    strips = (-20, WEST_BREAK, RIDGE, EAST_BREAK, 20)
    for index, (lo, hi) in enumerate(zip(strips, strips[1:])):
        poly = orient(outline.intersection(box(-20, lo, 20, hi)))
        points = list(poly.exterior.coords)[:-1]
        top = [(u, v, roof_height(v)) for u, v in points]
        pitched = index in (1, 2)
        mesh.poly(top, 'roof_asphalt' if pitched else 'roof_membrane',
                  HIGH_ROOF if pitched else LOW_ROOF)
        for a, b in zip(top, top[1:] + top[:1]):
            if (abs(a[1] - b[1]) < .001 and
                    any(abs(a[1] - split) < .001 for split in strips[1:-1])):
                continue
            mesh.poly([(a[0], a[1], a[2] - .23),
                       (b[0], b[1], b[2] - .23), b, a], 'wood', FASCIA)
            midpoint = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            nearest = footprint.exterior.interpolate(footprint.exterior.project(
                Point(*midpoint)))
            delta = (nearest.x - midpoint[0], nearest.y - midpoint[1])
            mesh.poly([(a[0]+delta[0], a[1]+delta[1], a[2]-.23),
                       (b[0]+delta[0], b[1]+delta[1], b[2]-.23),
                       (b[0], b[1], b[2]-.23),
                       (a[0], a[1], a[2]-.23)], 'wood', FASCIA)


def pane(x, width, low, high, bars=1):
    return W(x, width, low, high, bars=(bars, 0), depth=.21,
             frame=FASCIA, glass=GLASS, head=None, sill=False)


def facade(mesh, index, a, b, lod):
    def draw(f, length):
        openings = []
        if index == 4:
            openings = [
                W(4.5, 1.77, -.13, 2.10, door=True, bars=(1, 0),
                  frame=FASCIA, glass=GLASS, depth=.28),
                pane(4.25, 7.25, 2.48, 3.80, 4),
            ]
        elif index == 3:
            openings = [pane(length * .5, length * .88, 1.7, 3.98, 0)]
        elif index == 5:
            openings = [pane(length * .25, 4.1, 2.55, 3.73, 2),
                        pane(length * .68, 5.1, 2.55, 3.73, 3)]
        elif index == 11:
            openings = [pane(length * .35, 5.1, 2.55, 3.73, 3)]
        elif index == 6:
            openings = [pane(length * .45, 3.1, 1.85, 3.52, 2)]
        elif index == 12:
            openings = [pane(length * .58, 2.2, 2.55, 3.73)]
        elif index == 10:
            openings = [W(length * .56, 1.02, .14, 2.25, door=True,
                          frame=WOOD, glass=GLASS, depth=.14)]
        wall(f, length, -1.18, EAVE, WOOD, openings, lod, 'clapboard')
        splits = {0, 1}
        if abs(b[1] - a[1]) > .001:
            for v in (WEST_BREAK, RIDGE, EAST_BREAK):
                t = (v - a[1]) / (b[1] - a[1])
                if .001 < t < .999:
                    splits.add(t)
        ts = sorted(splits)
        for s, t in zip(ts, ts[1:]):
            zs = roof_height(a[1] + s * (b[1] - a[1]))
            zt = roof_height(a[1] + t * (b[1] - a[1]))
            if max(zs, zt) > EAVE + .002:
                profile = [(length*s, 0, EAVE), (length*t, 0, EAVE)]
                if zt > EAVE + .002:
                    profile.append((length*t, 0, zt))
                if zs > EAVE + .002:
                    profile.append((length*s, 0, zs))
                f.poly(profile,
                       'glass' if index in (2, 3, 7, 8, 9) else 'wood',
                       GLASS if index in (2, 3, 7, 8, 9) else WOOD)
        if lod or index != 4:
            return
        # Threshold, paired push handles and low timber approach rail.
        bx(f, 3.48, 5.53, 0, .5, -.28, -.12, '#817c72', 'concrete', '')
        for x in (4.38, 4.62):
            bx(f, x, x+.045, -.11, -.04, .8, 1.11, '#9f9886', 'metal', '')
        for x in (.55, 3.09, 5.81, 7.8):
            bx(f, x, x+.13, .67, .8, -.38, .88, FASCIA, 'wood', '')
        for x0, x1 in ((.68, 3.09), (5.94, 7.8)):
            bx(f, x0, x1, .685, .785, .73, .87, FASCIA, 'wood', '')
            bx(f, x0, x1, .685, .785, .32, .42, WOOD, 'wood', '')
    face(mesh, a, b, draw)


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    roof(mesh, Polygon(ring))
    for index, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        facade(mesh, index, a, b, lod)
    # The block mass and its pale cap are visible above the gable end.
    mesh.box(-10.58, -8.68, .94, 2.55, -1.14, 7.14, 'block', BLOCK, 'd')
    mesh.box(-10.64, -8.62, .88, 2.61, 7.14, 7.26,
             'concrete', '#a5a19a', 'd')
    mesh.box(3.75, 4.38, 8.25, 8.77, 4.1, 4.65,
             'metal_panel', '#85817a', 'd')


draw.angle = ANGLE
build = turned(draw)
