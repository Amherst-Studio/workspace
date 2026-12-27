"""Pitched-roof retail block off Russell Street, Hadley.

MEASURED: two roof axes, ridge heights and the lower west extension from lidar.
FOUND: MassGIS 2025 shows the gray roofs, stepped plan and south parking apron.
INFERRED: southwest facade as customer approach, based on the parking layout.
MADE UP: tenant openings, trim, fixtures, service doors and wall finish.
"""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

from cloud_downtown_2_common import Body, W, bx, cells, stand, tile
from old_campus_common import uv

NAME = "Russell Street pitched-roof retail block"
IDS = ["ma-111729_900191"]
TRIM = "#eee3cd"
SIDING = "#b9af91"
ROOF = "#a59e8d"
GLASS = "#506a71"
STOREFRONT = ("#416567", "#695249", "#4b596c")


def ridge_planes(angle, axis, center, height, low_slope, high_slope, drift=0):
    """Construct the roof's two planes in record coordinates."""
    c, s = cos(radians(angle)), sin(radians(angle))
    u, v = (c, s), (-s, c)
    across, along = (u, v) if axis == "u" else (v, u)
    return [
        (k * across[0] + drift * along[0], k * across[1] + drift * along[1],
         height - k * center)
        for k in (low_slope, -high_slope)
    ]


def build(record, lod, mesh, pieces):
    ring = record["ring"]
    foot = Polygon(ring)
    south = Polygon(uv(list(box(-30, -30, 30, 1.65).exterior.coords), -15.32))
    west = Polygon(uv(list(box(-30, 1.65, -8.3, 8).exterior.coords), -15.32))
    rear_tip = Polygon(uv(list(box(1.9, 10.0, 20, 20).exterior.coords), -32.46))
    outline = foot.buffer(.31, join_style=2)
    main = Body(outline.intersection(south), ridge_planes(15.32, "v", -4.18, 6.73, .365, .349, -.005), color=ROOF, trim=TRIM, thick=0)
    back = Body(outline.difference(south).difference(west),
                ridge_planes(32.46, "v", 8.97, 6.12, .655, .565, .015),
                color="#a09a89", trim=TRIM, thick=0)
    tip = Body(outline.intersection(rear_tip),
               ridge_planes(32.46, "u", 5.61, 5.65, .69, .75, -.025),
               color="#a49b89", trim=TRIM, thick=0)
    lean = Body(outline.intersection(west), [(.45, .10, 6.64)],
                color="#a09a89", trim=TRIM, thick=0)
    zones = tile(ring, [
        ("front shop", south, 0, {"bodies": [main]}),
        ("west link", west, 0, {"bodies": [lean]}),
    ], ("rear shop", 0, {"bodies": [back, tip]}))

    def look(zone, neighbour, length, side, start, end):
        south_front = min(start[1], end[1]) < -7 and length > 20
        ops = []
        if south_front:
            for i, (x, width, mullions) in enumerate(((4.6, 2.58, 1), (12.0, 2.93, 2), (19.1, 2.43, 1))):
                ops.append(W(x, 1.20, -.24, 1.91, door=True, frame=TRIM,
                             glass=GLASS, leaf=STOREFRONT[i], depth=.16, bars=(0, 1)))
                ops.append(W(x-2.28, width, .39, 2.20, frame=STOREFRONT[i],
                             glass=GLASS, depth=.15, bars=(mullions, 0), case=TRIM))
        elif length > 6:
            ops.append(W(length*.56, 1.02, -.16, 1.98, door=True, solid=True,
                         leaf="#706e65", frame=TRIM, depth=.16))
            if length > 10:
                ops.append(W(length*.23, 1.25, 1.14, 2.27, frame=TRIM,
                             glass=GLASS, depth=.14, bars=(0, 1), sill=True))

        def detail(face, span, openings):
            if lod:
                return
            for opening in openings:
                if opening.get("door"):
                    x0, x1, z0 = opening["x0"], opening["x1"], opening["z0"]
                    bx(face, x0-.12, x1+.12, .005, .63, z0-.18, z0,
                       "#a7a39b", "concrete")
                    bx(face, x1+.13, x1+.29, .01, .15, 2.10, 2.31,
                       "#423f39", "metal")
            if south_front:
                for x, reach, color in zip((4.6,12.0,19.1),(3.82,3.97,3.74),STOREFRONT):
                    face.extrude([(-.72,2.40),(0,2.66),(0,2.73),(-.72,2.47)],
                                 x-reach,x+.79,"metal",color)
                    bx(face,x-reach+.024,x+.766,.69,.76,2.37,2.47,color,"metal","b")
                    bx(face,x-2.92,x+.45,.005,.075,2.81,3.13,TRIM,"wood")
            if span > 3:
                bx(face, span-.30, span-.23, .025, .11, .08, 2.85,
                   "#a09e92", "metal")

        return dict(color=SIDING, slot="clapboard", ops=ops, extra=detail,
                    base=(.16, "concrete", "#8b877c"))

    bodies = stand(mesh, zones, lod, -.47, look)
    # Constrain triangulation to each clipped roof plane so a narrow cut
    # cannot leave a collinear triangle along a valley or change of pitch.
    mesh.f[:] = [face for face in mesh.f if face[1] != "roof_asphalt"]
    for body, (a, b, c), plane in cells(bodies):
        for triangle in constrained_delaunay_triangles(plane.simplify(.002)).geoms:
            if triangle.area >= .00002:
                mesh.poly([(x, y, a*x+b*y+c) for x, y in orient(triangle).exterior.coords[:-1]],
                          body.slot, body.color)
