"""Main Street retail block.

MEASURED: shallow south, center and east roof planes from the survey.
FOUND: a near-black roof, street sidewalk and lower service lot in MassGIS.
INFERRED: storefront layout and rear service doors.
MADE UP: exact openings, hardware and wall finish.
"""
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import runs, side, tile
from cloud_downtown_route9_common import Body, cells, profile, upwall
from old_campus_common import W, bx, face

NAME = "cloud_survey_42_toa_9511"
IDS = ["toa-9511"]

WALL = "#ab9279"
FRAME = "#6b645b"
TRIM = "#d2c5ad"
GLASS = "#4d5a59"


def build(record, lod, mesh, pieces):
    zones = tile(record["ring"], [
        ("east", (3.38, 16, -16, 14), 0, dict(planes=[(.0053, .0409, 5.3366)])),
        ("west", (-16, -10.5, -16, 14), 0, dict(planes=[(0, .041, 4.45)])),
        ("rear bay", (-10.5, .95, -16, -7.2), 0, dict(planes=[(0, .05, 4.08)])),
    ], ("main", 0, dict(planes=[(.0058, .1655, 6.3405), (-.0136, -.3632, 9.198)])))
    for zone in zones:
        zone["o"] = dict(bodies=[Body(zone["poly"], zone["o"]["planes"],
                                    slot="roof_membrane", color="#515653", thick=0)])

    def facade(zone, neighbor, length, side, a, b):
        if neighbor:
            return dict(color=WALL, slot="brick")
        openings = []
        street = side == "N" and length > 3.5
        if street:
            count = max(1, round(length/3.30))
            for j in range(count):
                x = length*(j+.5)/count
                if j == count//2:
                    openings.append(W(x, 1.38, .18, 2.28, door=True,
                                      glass=GLASS, case=FRAME, frame=TRIM, depth=.24))
                else:
                    openings.append(W(x, min(2.70, length/count-.36), .65, 2.78,
                                      glass=GLASS, frame=FRAME, bars=(2, 1), depth=.20))
        elif length > 4.2:
            openings.append(W(length*.60, 1.10, .93, 2.39, glass=GLASS,
                              frame=TRIM, bars=(1, 1), depth=.22))
            if side == "S" and length > 6.2:
                openings.append(W(length*.25, .92, -1.38, .72, door=True,
                                  leaf="#77796f", solid=True, frame=FRAME, depth=.22))

        def detail(face, width, used):
            if street:
                bx(face, .06, width-.06, 0, .11, 2.98, 3.16, FRAME, "wood", "")
                bx(face, .06, width-.06, 0, .06, 3.35, 3.57, TRIM, "wood", "")
            if lod:
                return
            for opening in used:
                if opening.get("door"):
                    x, y, z = opening["x0"], opening["x1"], opening["z0"]
                    bx(face, x-.09, y+.09, 0, .32, z-.19, z, "#aaa099", "concrete", "")

        return dict(color=WALL, slot="brick", ops=openings,
                    base=(.41, "stone", "#a29b91"), extra=detail)

    bodies = [z["o"]["bodies"][0] for z in zones]
    for zone, neighbor, a, b in runs(zones):
        if neighbor is None:
            continue
        nx, ny = b[1]-a[1], a[0]-b[0]
        length = (nx*nx+ny*ny)**.5
        step = .038/length
        upper = profile(zone["o"]["bodies"], a, b, -.015)
        lower = profile(neighbor["o"]["bodies"],
                        (a[0]+nx*step,a[1]+ny*step), (b[0]+nx*step,b[1]+ny*step), -.025)
        if lower and min(z for span in lower for _, z in span) > 2:
            face(mesh, a, b, lambda f, l: upwall(f, lower, upper, WALL, [], lod, "brick"))
    ring = record["ring"]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        top = profile(bodies, a, b, -.02)
        def wall(f, length):
            opts = facade(None, None, length, side(a,b), a, b)
            openings = upwall(f, [[(0, -1.48), (length, -1.48)]], top, opts["color"],
                              opts["ops"], lod, opts["slot"], opts["base"])
            opts["extra"](f, length, openings)
        face(mesh, a, b, wall)

    for body, (a,b,c), region in cells(bodies):
        for tri in constrained_delaunay_triangles(region.simplify(.002)).geoms:
            if tri.area >= .00002:
                corners = list(orient(tri).exterior.coords)[:-1]
                mesh.poly([(x,y,a*x+b*y+c) for x,y in corners], body.slot, body.color)
