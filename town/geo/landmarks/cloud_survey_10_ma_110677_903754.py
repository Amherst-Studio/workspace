"""North Hadley Sugar Shack complex, north block.

MEASURED: Survey footprint, ground profiles and two lidar gable planes.
FOUND: MassGIS 2023 shows a red gable, two ridge penetrations and vehicle
access from the west yard. The business site confirms the complex.
INFERRED: The building's west end faces the drive. The south side faces
the adjoining block. Exact wall materials and openings are unverified.
MADE UP: Door leaves, window layout, sill trim and fixtures.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_10_ma_110677_903754'
IDS = ['ma-110677_903754']

SIDING = '#795249'
ROOF = '#bd705a'
TRIM = '#d0c5ae'
PLINTH = '#888276'
GROUND = (-.09, -.06, -.06, -.06, -.02, -.10)


def ridge(x):
    return -.127 * x - .81


def roof_height(x, y):
    return 7.105 + .0072 * x - .490 * abs(y - ridge(x))


def openings(edge, span, ground):
    positions = {0: (.22, .72), 3: (.16, .35, .73, .89),
                 4: (.29, .70), 5: (.13, .32, .52, .72, .89)}
    result = [W(span*t, .87, 1.46+ground, 2.44+ground,
                bars=(0, 1), frame=TRIM, head=None, depth=.12)
              for t in positions.get(edge, ())]
    if edge in (0, 3):
        centre = span*(.49 if edge == 0 else .53)
        result.append(W(centre, 1.13, ground+.05, ground+2.15,
                        door=True, frame=TRIM, depth=.18, head=None))
    return result


def build(record, lod, mesh, pieces):
    ring = record['ring']
    crease = LineString([(-30, ridge(-30)), (30, ridge(30))])
    for roof in split(Polygon(ring), crease).geoms:
        mesh.poly([(x, y, roof_height(x, y))
                   for x, y in orient(roof).exterior.coords[:-1]],
                  'roof_seam', ROOF)

    for edge, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        da, db = a[1]-ridge(a[0]), b[1]-ridge(b[0])
        points = [a]
        if da*db < 0:
            t = da/(da-db)
            points.append([a[j]+t*(b[j]-a[j]) for j in range(2)])
        points.append(b)
        along = [math.dist(a, p) for p in points]
        heights = [roof_height(*p) for p in points]
        eave = min(heights)
        ground = GROUND[edge]

        def facade(f, span):
            q(f, 0, span, ground-.43, ground+.24, 0, PLINTH, 'concrete')
            wall(f, span, ground+.24, eave, SIDING,
                 openings(edge, span, ground), lod, slot='board_batten')
            for left, right, z0, z1 in zip(along, along[1:], heights, heights[1:]):
                panel = [(left, 0, eave), (right, 0, eave)]
                if z1 > eave+.002:
                    panel.append((right, 0, z1))
                if z0 > eave+.002:
                    panel.append((left, 0, z0))
                if len(panel) > 2:
                    f.poly(panel, 'board_batten', SIDING)
                f.poly([(left, -.035, z0-.13), (right, -.035, z1-.13),
                        (right, -.035, z1), (left, -.035, z0)], 'wood', TRIM)
            if not lod and edge in (0, 3):
                centre = span*(.49 if edge == 0 else .53)
                bx(f, centre-.63, centre+.63, .01, .32,
                   ground-.12, ground+.045, PLINTH, 'concrete')
                bx(f, centre+.37, centre+.42, -.10, -.034,
                   ground+.97, ground+1.10, '#3e3c36', 'metal')
        face(mesh, a, b, facade)

    for x, y in [(-3.8, .03), (2.0, -1.75)]:
        z = roof_height(x, y)
        mesh.box(x-.15, x+.15, y-.14, y+.14, z-.21, z+.46,
                 'metal', '#655b51')
