"""Long, joined ranges west of River Road in Deerfield.

Measured: record outline, roof breaks and slopes from the lidar, approach and
roof tone from MassGIS 2025. Inferred: wall finishes and openings under the
eaves, which the overhead imagery cannot resolve.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_2_common import Body, N_, S_, W, bx, slope, square, stand, tile, turned, uv

NAME = "cloud_survey_07_toa_21571"
IDS = ["toa-21571"]
ANGLE = -2.93
TRIM = "#aeaca4"
FOUNDATION = "#858178"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    west = [S_(-3.4, 8.26, .61), N_(-3.4, 8.26, .50)]
    west_inner = [S_(-.25, 6.42, .63), N_(-.25, 6.42, .452)]
    center = [S_(3.0, 7.21, .553), N_(3.0, 7.21, .632)]
    link = [S_(2.5, 5.36, .565), N_(2.5, 5.36, .47)]
    east = [S_(.48, 8.88, .647), N_(.48, 8.88, .583)]
    zones = []
    for label, u0, u1, planes, color in [
        ("west wing", -28, -10.0, west, "#555455"),
        ("west range", -10.0, -.35, west_inner, "#525153"),
        ("middle range", -.35, 12.38, center, "#565658"),
        ("low range", 12.38, 19.02, link, "#5c5c5e"),
        ("road end", 19.02, 35, east, "#676161"),
    ]:
        region = (u0, u1, -18, 14)
        zones.append((label, region, 0, dict(planes=planes, color=color)))
    zones = tile(ring, zones, ("unused", 0, {}))
    for zone in zones:
        options = zone["o"]
        options["bodies"] = [Body(zone["poly"], options["planes"],
                                  color=options["color"], trim=TRIM, thick=0)]

    def facade(zone, neighbour, length, side, start, end):
        ops = []
        name = zone["name"]
        if neighbour is None:
            if name == "road end" and side == "S" and length > 6:
                ops = [
                    W(length*.32, 1.0, .18, 2.28, door=True, solid=True,
                      frame=TRIM, leaf="#77746b", depth=.14, head=None, sill=False),
                    W(length*.68, 1.15, 1.15, 2.13, frame=TRIM, depth=.12, bars=(0, 1)),
                ]
            elif name == "west wing" and side == "S" and length > 8:
                ops = [W(length*.51, 3.0, .04, 2.14, door=True, solid=True,
                         frame=TRIM, leaf="#746e65", depth=.13, head=None, sill=False)]
            elif side in ("N", "S") and length > 6 and name != "low range":
                ops = [W(length*.48, 1.1, 1.05, 2.0, frame=TRIM, depth=.13,
                         bars=(0, 1))]

        def detail(face, _, openings):
            if lod or neighbour is not None:
                return
            for opening in openings:
                if not opening.get("door"):
                    continue
                a, b = opening["x0"], opening["x1"]
                floor = opening["z0"]
                ground = face.g((a + b)/2)
                bx(face, a-.14, b+.14, 0, .48, ground-.16, floor-.01,
                   FOUNDATION, "concrete", "d")
                if b-a < 1.3:
                    bx(face, a-.12, b+.12, 0, .09, opening["z1"]+.02,
                       opening["z1"]+.13, TRIM, "wood", "b")
                    bx(face, b+.28, b+.47, 0, .11, floor+1.89, floor+2.15,
                       "#54534d", "metal", "b")
                    bx(face, b-.17, b-.08, -.12, -.065, floor+.94, floor+.99,
                       "#4c4c47", "metal", "")

        return dict(color="#a7a49a" if name == "road end" else "#8c887d",
                    slot="clapboard" if name == "road end" else "board_batten",
                    ops=ops, base=(.24, "concrete", FOUNDATION), extra=detail)

    elevations = {
        0: [-.14, -.20, -.20], 1: [-.20, -.20, -.20],
        2: [-.20, .07], 3: [.07, .07], 4: [.07, -.04, -.10, -.10],
        5: [-.10, -.10], 6: [-.10, -.13], 7: [-.13, -.13],
        8: [-.13, -.13], 9: [-.13, -.13], 10: [-.13, -.10],
        11: [-.10, -.10], 12: [-.10, -.10, -.07, .05, -.08, -.20, -.20, -.16],
        13: [-.16, -.15, -.15, -.14, -.14],
    }
    stand(mesh, zones, lod, -.88, facade,
          cope=TRIM, g=slope(ring, elevations))


draw.angle = ANGLE
build = turned(draw)
