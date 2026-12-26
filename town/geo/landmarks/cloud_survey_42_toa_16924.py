"""Former restaurant building on the Belchertown Road side of Alpine Commons.

MEASURED: broad main gable, southwest entry cross-gable and rear projections.
FOUND: 2025 aerial confirms a standing mass with tan-grey shingle roofs
and an entrance apron to the southwest.
INFERRED: commercial glazing layout from the record and paved approach.
MADE UP: exact tenant use, wall finish, doors, windows and fixtures.
"""
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, box
from shapely.geometry.polygon import orient
from cloud_common import parts, tile
from cloud_downtown_route9_common import Body, cells, profile, stand, upwall
from old_campus_common import W, bx, face, turned, uv

NAME = "cloud_survey_42_toa_16924"
IDS = ["toa-16924"]

ROOF = "#877a6a"
WALL = "#b7a38b"
TRIM = "#d1c5b1"
GLASS = "#52605b"


def draw(mesh, record, lod, pieces):
    ring = uv(record["ring"], draw.angle)
    zone = tile(ring, [], ("restaurant", 0, {}))[0]
    footprint = zone["poly"]
    bodies = [Body(footprint, [(.0332, .6593, 9.3344), (-.0313, -.6461, 8.1544)],
                   color=ROOF, thick=0)]
    cross_roofs = [
        ((-10, -12.5, 3, -.5), [(.6438, -.0358, 9.5984), (-.6275, .0563, 4.8246)]),
        ((-16, .4, -4, 14.0), [(.64, .01, 14.89), (-.64, -.02, 1.85)]),
        ((-4, .25, 9, 9.8), [(.59, -.035, 6.43), (-.5152, -.0905, 7.3227)]),
    ]
    for extent, planes in cross_roofs:
        region = footprint.intersection(box(*extent))
        if not region.is_empty:
            bodies.append(Body(region, planes, color=ROOF, thick=0))
    zone["o"] = dict(bodies=bodies)

    def facade(_, neighbor, length, side, a, b):
        ops = []
        if side == "S" and length > 3.6:
            if (a[0]+b[0])/2 < 0:
                ops.append(W(length*.47, 1.48, .08, 2.18, door=True,
                             frame=TRIM, glass=GLASS, case=TRIM, depth=.23))
            for t in ((.20, .77) if length > 7 else (.77,)):
                ops.append(W(length*t, min(1.52, length*.23), .81, 2.38,
                             frame=TRIM, glass=GLASS, depth=.22, bars=(1, 1)))
        elif length > 4.3:
            ops.append(W(length*.33, 1.29, 1.08, 2.46, frame=TRIM,
                         glass=GLASS, bars=(1, 0), depth=.18))
            if length > 7:
                ops.append(W(length*.69, 1.02, .05, 2.15, door=True, leaf="#7d7464",
                             glass=GLASS, frame=TRIM, depth=.18))

        def detail(face, width, openings):
            if lod:
                return
            for opening in openings:
                if opening.get("door"):
                    l, r = opening["x0"], opening["x1"]
                    bx(face, l-.10, r+.10, 0, .31, -.14, .08, "#aaa193", "concrete", "")
                    bx(face, r+.13, r+.26, 0, .13, 1.88, 2.09, "#66635b", "metal", "")

        return dict(color=WALL, slot="clapboard", ops=ops,
                    base=(.55, "stone", "#9d9385"), extra=detail)

    stand(mesh, [zone], lod, -.34, facade)
    # The clipped gable masks have exposed cheeks where a roof ends
    # above the main roof, away from the outside footprint wall.
    for body in bodies[1:]:
        for part in parts(body.poly):
            ring = list(orient(part).exterior.coords)
            for a, b in zip(ring, ring[1:]):
                length = dist(a, b)
                middle = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
                if length < .10 or footprint.boundary.distance(middle) < .035:
                    continue
                nx, ny = (b[1]-a[1])*.05/length, (a[0]-b[0])*.05/length
                exterior = [other for other in bodies if other is not body]
                top = profile([body], a, b)
                low = profile(exterior, (a[0]+nx,a[1]+ny), (b[0]+nx,b[1]+ny))
                if low and min(z for span in low for _, z in span) > 2.1:
                    face(mesh, a, b, lambda f, l: upwall(f, low, top, WALL, [], lod, "clapboard"))

    mesh.f[:] = [face for face in mesh.f if face[1] != "roof_asphalt"]
    for body, (a, b, c), region in cells(bodies):
        for tri in constrained_delaunay_triangles(region.simplify(.002)).geoms:
            if tri.area >= .00002:
                corners = list(orient(tri).exterior.coords)[:-1]
                mesh.poly([(x, y, a*x+b*y+c) for x, y in corners], body.slot, body.color)


draw.angle = -43.5
build = turned(draw)
