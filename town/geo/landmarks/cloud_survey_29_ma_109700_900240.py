"""Two perpendicular farm-building roofs near West Street, Hadley.

MEASURED: two ridge axes, pitches, and footprints from scan and MassGIS.
FOUND: the buildings are still present in the spring 2025 orthophoto.
INFERRED: muted corrugated siding and equipment access on the field sides.
MADE UP: door positions, trim, vents and hardware. LOOKS UNPROVEN.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import flat
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_29_ma_109700_900240'
IDS = ['ma-109700_900240']
ANGLE = 4.7
WALL = '#8b897f'
TRIM = '#6c6b62'
ROOF = '#b9b9b3'


def barn(mesh, outline, axis, ridge, peak, pitch, lod, loft):
    def roof_height(u, v):
        return peak - pitch * abs((u, v)[axis] - ridge)

    eaves = outline.buffer(.18, join_style=2)
    planes = (box(-40, -40, ridge, 40), box(ridge, -40, 40, 40)) if axis == 0 else (
        box(-40, -40, 40, ridge), box(-40, ridge, 40, 40))
    for section, half in enumerate(planes):
        metal = '#999b97' if not loft and section == 1 else ROOF
        flat(mesh, eaves.intersection(half), roof_height, 'roof_seam', metal)

    ring = list(orient(outline).exterior.coords)
    for side, (a, b) in enumerate(zip(ring, ring[1:])):
        length = math.dist(a, b)
        za, zb = roof_height(*a), roof_height(*b)
        top = min(za, zb) - .06
        ridge_split = (ridge - a[axis]) / (b[axis] - a[axis]) if abs(b[axis]-a[axis]) > .001 else -1
        breaks = [a]
        if 0 < ridge_split < 1:
            breaks.append(tuple(a[i] + (b[i]-a[i])*ridge_split for i in range(2)))
        breaks.append(b)
        for p, q in zip(breaks, breaks[1:]):
            mesh.poly([(*p, top), (*q, top), (*q, roof_height(*q)), (*p, roof_height(*p))],
                      'metal_panel', WALL)

        def walls(f, width):
            nx, ny = (b[1]-a[1])/length, (a[0]-b[0])/length
            opening = []
            if width > 6 and ((loft and ny < -.7) or (not loft and nx < -.7)):
                opening = [W(width*.53, 3.8, .02, 3.45, depth=.14,
                             sill=False, head=None, door=True, frame=TRIM)]
            elif width > 7 and ny < -.7:
                opening = [W(width*.28, 1.0, .03, 2.13, depth=.14,
                             sill=False, head=None, door=True, frame=TRIM)]
            wall(f, width, -.8, top, WALL, opening, lod, 'metal_panel')
            if lod:
                return
            bx(f, 0, width, .01, .10, top-.18, top, TRIM, 'metal', 'b')
            for o in opening:
                x, y = o['x0'], o['x1']
                bx(f, x, y, 0, .045, o['z1']+.08, o['z1']+.18, TRIM, 'metal', 'b')
                if y-x > 3:
                    bx(f, x+.05, y-.05, -.10, -.056, o['z0']+.03,
                       o['z1']-.04, '#777970', 'metal_panel', 'b')
                    bx(f, (x+y)/2-.033, (x+y)/2+.033, -.055, -.027,
                       o['z0']+.10, o['z1']-.10, TRIM, 'metal', 'b')
            for x in (.13, width-.13):
                if width > .55:
                    bx(f, x-.055, x+.055, .01, .069, -.05, top-.14,
                       TRIM, 'metal', 'b')

        face(mesh, a, b, walls)


def draw(mesh, record, lod, pieces):
    ring = Polygon(uv(record['ring'], ANGLE))
    division = 4.64
    west = ring.intersection(box(-40, -40, division, 40))
    east = ring.intersection(box(division, -40, 40, 40))
    barn(mesh, west, 1, -.49, 8.12, .64, lod, False)
    barn(mesh, east, 0, 11.37, 8.44, .51, lod, True)


draw.angle = ANGLE
build = turned(draw)
