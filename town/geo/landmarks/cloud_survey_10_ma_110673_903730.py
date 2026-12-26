"""North Hadley Sugar Shack.

MEASURED: Ring, grade and asymmetric gable over a lower roof from lidar.
FOUND: The OpenStreetMap business node lies in this ring. MassGIS imagery
shows a red roof, west parking approach and separate east-side access.
INFERRED: The exact public entrance, wall materials and window rhythm.
MADE UP: Door assemblies, trim, downspouts and unpictured service details.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_10_ma_110673_903730'
IDS = ['ma-110673_903730']
GROUND = (-.13, -.17, -.35, -.24, -.17, -.05, -.05, -.13, -.15, -.16)
ROOF = '#bd705a'
TRIM = '#d4c6ae'
SIDING = '#825347'
BASE = '#8b8478'


def height(x, y):
    u = x - .12*y - .698
    ridge = 6.188 + .0302*y
    return max(min(ridge + .525*u, ridge - .757*u), 2.79 - .01875*y)


def roof_patches(ring):
    def west(y):
        return .698+.12*y-(3.398+.04895*y)/.525

    def east(y):
        return .698+.12*y+(3.398+.04895*y)/.757

    patches = [Polygon(ring)]
    for cut in (west, lambda y: .698+.12*y, east):
        line = LineString([(cut(y), y) for y in (-40, 40)])
        patches = [piece for patch in patches for piece in split(patch, line).geoms]
    return patches


def build(record, lod, mesh, pieces):
    ring = record['ring']
    patches = roof_patches(ring)
    corners = {p for patch in patches for p in patch.exterior.coords[:-1]}
    for patch in patches:
        mesh.poly([(x, y, height(x, y)) for x, y in orient(patch).exterior.coords[:-1]],
                  'roof_seam', ROOF)

    for edge, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        line = LineString([a, b])
        stations = sorted((line.project(Point(p)), height(*p))
                          for p in corners if line.distance(Point(p)) < 1e-6)
        low = min(h for _, h in stations)
        ground = GROUND[edge]

        def facade(f, span):
            q(f, 0, span, ground-.43, ground+.13, 0, BASE, 'concrete')
            ops = []
            window_centres = {1: (.21, .55, .78), 2: (.15, .36, .72, .89),
                              4: (.24, .74), 6: (.18, .48, .8), 8: (.25, .74),
                              9: (.25, .74)}
            for t in window_centres.get(edge, ()):
                ops.append(W(t*span, 1.01 if edge == 2 else .82,
                             ground+1.02, min(ground+2.18, low-.18),
                             bars=(1, 1), depth=.13, frame=TRIM, head=None))
            door = {2: (.54, 1.85), 5: (.57, .99), 8: (.47, .93)}.get(edge)
            if door:
                t, width = door
                top = min(ground+2.19, low-.08)
                ops.append(W(t*span, width, ground+.13, top,
                             door=True, bars=(1, 0), frame=TRIM, head=None))
                if not lod:
                    bx(f, t*span-width/2-.1, t*span+width/2+.1,
                       .01, .34, ground-.09, ground+.13, BASE, 'concrete')
            wall(f, span, ground+.13, low, SIDING, ops, lod, slot='board_batten')
            for (u, za), (v, zb) in zip(stations, stations[1:]):
                if v-u < .002:
                    continue
                panel = [(u, 0, low), (v, 0, low)]
                if zb > low+.002:
                    panel.append((v, 0, zb))
                if za > low+.002:
                    panel.append((u, 0, za))
                if len(panel) > 2:
                    f.poly(panel, 'board_batten', SIDING)
                f.poly([(u, -.025, za-.11), (v, -.025, zb-.11),
                        (v, -.025, zb), (u, -.025, za)], 'wood', TRIM)
        face(mesh, a, b, facade)

    for x, y, rise in ((.55, 1.1, 1.02), (.24, -10.9, .4)):
        z = height(x, y)
        mesh.box(x-.21, x+.21, y-.25, y+.25, z-.32, z+rise,
                 'metal', '#6a5a50')
