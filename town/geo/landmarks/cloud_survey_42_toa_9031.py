"""Auto Express on the South East Street commercial lot.

MEASURED: long asphalt gable, projecting north cross-gable and south
dormers from the scan and 2025 orthophoto.
FOUND: business and pavement coverage on the public map and aerial.
INFERRED: the south paved work yard serves the vehicle openings.
MADE UP: wall shade, the count of service bays and entrance hardware.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely import constrained_delaunay_triangles
from shapely.geometry import box
from shapely.geometry.polygon import orient
from cloud_common import tile
from cloud_downtown_route9_common import Body, cells, gable, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_42_toa_9031"
IDS = ["toa-9031"]

ROOF = "#646461"
TRIM = "#d5d1c5"
CLADDING = "#b5b0a0"
GLASS = "#4c5c5d"


def draw(mesh, record, lod, pieces):
    ring = uv(record["ring"], draw.angle)
    zone = tile(ring, [], ("shop", 0, {}))[0]
    footprint = zone["poly"]
    bodies = [Body(footprint, [(0, .765, 9.39), (0, -.805, 9.09)],
                   color=ROOF, trim=TRIM, thick=0)]
    for start, end, south, north, eave, ridge in (
        (3.18, 12.10, -.10, 9.15, 4.83, 8.12),
        (3.63, 11.50, -6.05, -.10, 4.78, 7.61),
    ):
        body = gable(start, end, south, north, eave, ridge, axis="v",
                     over=0, end=0, color=ROOF, trim=TRIM, thick=0)
        body.poly = footprint.intersection(box(start-.65, south, end+.65, north))
        if not body.poly.is_empty:
            bodies.append(body)
    zone["o"] = dict(bodies=bodies)

    def facade(_, neighbor, length, side, a, b):
        openings = []
        if side == "S" and length > 28:
            for center in (4.8, 10.0, 15.4, 20.7, 26.0, 31.3):
                openings.append(W(center, 3.46, .02, 3.64, door=True, solid=True,
                                  leaf="#747871", frame=TRIM, depth=.23))
            openings.append(W(length-3, 1.03, .10, 2.20, door=True,
                              frame=TRIM, glass=GLASS, depth=.19))
        elif side == "N" and length > 7.5:
            openings.append(W(length*.26, 1.16, .10, 2.20, door=True,
                              frame=TRIM, glass=GLASS, depth=.17))
            for t in (.53, .80):
                openings.append(W(length*t, 1.45, 1.00, 2.52, bars=(1, 1),
                                  frame=TRIM, glass=GLASS, depth=.17))
        elif length > 4:
            openings.append(W(length*.54, 1.32, 1.28, 2.60, bars=(1, 0),
                              frame=TRIM, glass=GLASS, depth=.17))

        def details(face, width, used):
            if lod:
                return
            for opening in used:
                if not opening.get("door"):
                    continue
                start, end = opening["x0"], opening["x1"]
                bx(face, start-.10, end+.10, 0, .25, -.12, .04,
                   "#aaa59a", "concrete", "")
                if end-start > 2:
                    for z in (1.03, 1.47, 1.91, 2.35):
                        bx(face, start+.11, end-.11, -.16, -.146, z, z+.020,
                           "#636862", "metal", "")
                    for x in (start-.20, end+.20):
                        bx(face, x-.05, x+.05, .19, .29, -.05, .79,
                           "#a79258", "metal", "")

        return dict(color=CLADDING, slot="clapboard", ops=openings,
                    base=(.42, "concrete", "#9a968b"), extra=details)

    stand(mesh, [zone], lod, -.16, facade)
    # Triangulate the clipped valleys without a fan across a concave corner.
    mesh.f[:] = [face for face in mesh.f if face[1] != "roof_asphalt"]
    for body, (a, b, c), region in cells(bodies):
        for tri in constrained_delaunay_triangles(region.simplify(.002)).geoms:
            if tri.area < .00002:
                continue
            corners = list(orient(tri).exterior.coords)[:-1]
            mesh.poly([(x, y, a*x+b*y+c) for x, y in corners], body.slot, body.color)


draw.angle = -14.9
build = turned(draw)
