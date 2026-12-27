"""Watson Farm Road apartment block.

MEASURED: central longitudinal roof, transverse north gables and low east
end from the survey.
FOUND: 2025 MassGIS shows the intact roof outline, north parking and paths.
INFERRED: entrances along the north walk and exterior details below eaves.
MADE UP: sage siding, wood trim and the exact opening and stair arrangement.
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

NAME = "cloud_survey_42_toa_9355"
IDS = ["toa-9355"]

WALL = "#a6aa93"
ANNEX = "#b0b09a"
TRIM = "#e0dbc7"
GLASS = "#51615c"
ROOF = "#696c65"


def draw(mesh, record, lod, pieces):
    ring = [(round(x/.05)*.05, round(y/.05)*.05)
            for x, y in uv(record["ring"], draw.angle)]
    zones = tile(ring, [
        ("east wing", (6.02, 16, -12, 13), 0, {}),
        ("rear porch", (-16, 6.02, -11, -5.13), 0, {}),
        ("west porch", (-16, -8.2, 5.73, 12), 0, {}),
        ("north porch", (-8.2, 6.02, 5.72, 12), 0, {}),
        ("west wing", (-18, -8.24, -5.13, 5.73), 0, {}),
    ], ("center", 0, {}))
    planes = {
        "east wing": [(0, .52, 6.14), (0, -.60, 6.18)],
        "west wing": [(0, .77, 8.79), (0, -.67, 8.79)],
        "center": [(0, .68, 9.52), (0, -.74, 8.91)],
        "west porch": [(0, -.40, 6.26)],
        "north porch": [(0, -.37, 5.62)],
        "rear porch": [(0, .27, 5.08)],
    }
    cross_roofs = {
        "east wing": [(7.1, 12.2, -.3, 7.7, 2.75, 5.13),
                      (6.0, 12.2, -8.2, -1.8, 2.81, 5.24)],
        "west wing": [(-14.1, -7.4, .1, 5.75, 5.27, 8.65)],
        "center": [(-5.40, 2.30, -.4, 5.72, 5.55, 9.25)],
    }
    for zone in zones:
        label = zone["name"]
        region = zone["poly"]
        bodies = [Body(region, planes[label], color=ROOF, trim=TRIM, thick=0)]
        for left, right, south, north, eave, ridge in cross_roofs.get(label, ()):
            g = gable(left, right, south, north, eave, ridge, axis="v",
                      over=0, end=0, color=ROOF, trim=TRIM, thick=0)
            g.poly = region.intersection(box(left-.90, south, right+.90, north))
            if not g.poly.is_empty:
                bodies.append(g)
        zone["o"] = dict(bodies=bodies)

    def facade(zone, neighbor, length, side, a, b):
        if neighbor:
            return dict(color=WALL, slot="clapboard")
        ops = []
        north = side == "N" and length > 2.65
        ground = -.25
        if north:
            ops.append(W(length*.48, .96, ground+.23, ground+2.33, door=True,
                         glass=GLASS, case=TRIM, frame=TRIM, depth=.17))
        if length > 2.18 and not north:
            for t in ((.29, .70) if length > 5 else (.51,)):
                ops.append(W(length*t, 1.02, .90, 2.24, frame=TRIM,
                             case=TRIM, glass=GLASS, bars=(0, 1), depth=.17))
        if length > 2.23:
            for t in ((.31, .69) if length > 4.3 else (.51,)):
                ops.append(W(length*t, 1.04, 3.37, 4.72, frame=TRIM,
                             case=TRIM, glass=GLASS, bars=(0, 1), depth=.17))

        def extra(face, width, used):
            for (a, z0), (b, z1) in face.top:
                if b-a < .14:
                    continue
                z0, z1 = z0+.019, z1+.019
                d = -.30
                face.poly([(a,d,z0), (b,d,z1), (b,0,z1), (a,0,z0)],
                          "roof_membrane" if "porch" in zone["name"] else "roof_slate", ROOF)
                face.poly([(a,d,z0-.12), (b,d,z1-.12), (b,d,z1), (a,d,z0)],
                          "wood", TRIM)
                face.poly([(a,0,z0-.12), (b,0,z1-.12), (b,d,z1-.12), (a,d,z0-.12)],
                          "wood", TRIM)
            if lod:
                return
            for opening in used:
                if opening.get("door"):
                    x0, x1 = opening["x0"]-.12, opening["x1"]+.12
                    for n in range(3):
                        bx(face, x0, x1, .22*n, .22*(n+1), -.28,
                           opening["z0"]-.075*n, "#a5a294", "concrete", "")
                    bx(face, x0-.08, x1+.08, 0, .56, 2.41, 2.54, TRIM, "wood", "")
                    bx(face, x1+.12, x1+.21, 0, .10, 1.72, 1.89,
                       "#62665a", "metal", "")

        return dict(slot="clapboard", color=ANNEX if zone["name"] == "east wing" else WALL,
                    ops=ops, base=(.29, "concrete", "#a4a294"), extra=extra)

    stand(mesh, zones, lod, -.70, facade)
    mesh.f[:] = [face for face in mesh.f if face[1] != "roof_asphalt"]
    for body, (a, b, c), region in cells([body for z in zones for body in z["o"]["bodies"]]):
        for tri in constrained_delaunay_triangles(region.simplify(.002)).geoms:
            if tri.area >= .00002:
                corners = list(orient(tri).exterior.coords)[:-1]
                mesh.poly([(x, y, a*x+b*y+c) for x, y in corners], body.slot, body.color)


draw.angle = 10.6
build = turned(draw)
