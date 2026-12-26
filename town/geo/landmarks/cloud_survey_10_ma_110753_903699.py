"""White-roof yard building east of the North Hadley Sugar Shack.

MEASURED: Sloped outer wings and a steeper central gable from the scan.
FOUND: MassGIS and Esri aerials show the white multi-plane roof and open
yard to the west and south. The operator of this footprint is unverified.
INFERRED: South gable access and west vehicle bays.
MADE UP: Panel color, door spacing and exterior fixtures.
"""
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_10_ma_110753_903699'
IDS = ['ma-110753_903699']
GROUND = (-.30, -.14, .04, -.14)
ROOF = '#dedbd3'
TRIM = '#c6c2b8'
SIDING = '#a9a499'
BASE = '#807d75'


def section(x, y):
    return x - .2755*y - .297


def height(x, y):
    u = section(x, y)
    central = 8.401 - (.642 if u > 0 else .631)*abs(u)
    return max(central, 5.243 - .0809*abs(u))


def roof_patches(ring):
    patches = [Polygon(ring)]
    for u in (-3.158/.5501, 0, 3.158/.5611):
        line = LineString([(u+.297+.2755*y, y) for y in (-40, 40)])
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
            if edge in (1, 3):
                positions = (.18, .80) if edge == 1 else (.22, .73)
                ops.extend(W(t*span, .84, ground+1.32, ground+2.24,
                             bars=(0, 1), depth=.14, frame=TRIM, head=None)
                           for t in positions)
            if edge == 1:
                ops.append(W(.32*span, 1.02, ground+.13, ground+2.23,
                             door=True, frame=TRIM, head=None, depth=.16))
            wall(f, span, ground+.13, low, SIDING, ops, lod, slot='metal_panel')
            bays = {0: ((.38, 3.18), (.71, 3.18)), 1: ((.55, 3.48),)}.get(edge, ())
            for t, door_height in bays:
                left, right = t*span-1.72, t*span+1.72
                q(f, left, right, ground+.12, ground+door_height,
                  .04, '#797a73', 'metal_panel')
                if not lod:
                    for frame in (left-.09, right):
                        bx(f, frame, frame+.09, .03, .145, ground+.12,
                           ground+door_height, TRIM, 'metal')
                    bx(f, left-.09, right+.09, .03, .145, ground+door_height,
                       ground+door_height+.095, TRIM, 'metal')
                    for h in (.6, 1.12, 1.64, 2.16, 2.68):
                        q(f, left, right, ground+h, ground+h+.021,
                          .049, '#63655f', 'metal')
            for (u, za), (v, zb) in zip(stations, stations[1:]):
                if v-u < .002:
                    continue
                panel = [(u, 0, low), (v, 0, low)]
                if zb > low+.002:
                    panel.append((v, 0, zb))
                if za > low+.002:
                    panel.append((u, 0, za))
                if len(panel) > 2:
                    f.poly(panel, 'metal_panel', SIDING)
                f.poly([(u, -.025, za-.11), (v, -.025, zb-.11),
                        (v, -.025, zb), (u, -.025, za)], 'wood', TRIM)
        face(mesh, a, b, facade)
