"""Survey 07 Indian Pipe Drive Colonial. Aerial and lidar establish gables and the rear deck."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_2_common import Body, E_, N_, S_, W_, W, bx, slope, square, stand, tile, turned, uv
from cloud_route9_2_common import awning, cased
from shapely.geometry import box

NAME = "cloud_survey_07_ma_113272_908731"
IDS = ["ma-113272_908731"]
ANGLE = 39.8
TRIM = "#ddd9ce"
ROOF = "#626562"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    main = [S_(-1.28, 9.82, .94), N_(-1.28, 9.82, .467)]
    zones = tile(ring, [
        ("rear deck", (-15, 2.38, 6.16, 12), 0, {"void": True}),
        ("rear bay", (2.38, 12, 5.75, 12), 0, {"planes": [W_(5.08, 5.72, .60), E_(5.08, 5.72, .69)]}),
        ("east wing", (4.64, 14, -12, 6), 0, {"planes": [W_(4.8, 8.57, .70), E_(4.8, 8.57, 1.02), S_(-4.4, 7.22, 1.02), N_(.17, 8.12, .70)]}),
    ], ("main house", 0, {"planes": main}))
    front_gables = [(-5.55, 7.03, .86, -9, -2.8), (-.47, 7.86, .87, -8, -3.4),
                    (5.48, 7.55, .81, -10, -3.05)]
    for zone in zones:
        poly = zone["poly"]
        options = zone["o"]
        if options.get("void"):
            mesh.box(-8.22, 2.36, 6.18, 8.12, .59, .77, "wood", "#969084", "d")
            for u in (-8.15, -5.54, -2.91, -.28, 2.29):
                mesh.box(u-.045, u+.045, 8.01, 8.10, .77, 1.51, "wood", TRIM, "du")
            mesh.box(-8.24, 2.37, 8.005, 8.12, 1.51, 1.61, "wood", TRIM, "d")
            continue
        bodies = [Body(poly, options["planes"], color=ROOF, trim=TRIM, thick=0)]
        for ridge, height, pitch, south, north in front_gables:
            spread = (height-3.2)/pitch
            patch = poly.intersection(box(ridge-spread, south, ridge+spread, north))
            if patch.area > .05:
                bodies.append(Body(patch, [W_(ridge, height, pitch), E_(ridge, height, pitch),
                                          N_(north, height-0.58, .93)], color=ROOF, trim=TRIM, thick=.001 if ridge > -5 else 0))
        options["bodies"] = bodies

    def facade(zone, neighbour, length, side, start, end):
        name = zone["name"]
        openings = []
        def sash(x, z, width=.91, height=1.26):
            return W(x, width, z, z+height, bars=(0, 1), depth=.16, frame=TRIM)
        def door(x, width=1.02, solid=False):
            return W(x, width, .20, 2.30 if width<1.8 else 2.56, door=True, solid=solid,
                     frame=TRIM, depth=.17, leaf="#777970", sill=False, head=None)
        if neighbour is None and length > 2.7:
            if name == "east wing" and side == "E" and length > 9:
                openings.extend(door(length*f, 2.72, True) for f in (.27,.68))
            elif name == "main house" and side == "S" and min(start[0],end[0]) > -1.6 and length > 3.1:
                openings.extend((door(length*.51), sash(length*.51, 3.6)))
            elif name == "main house" and side == "N" and length > 6:
                openings.extend((door(length*.62, 1.5), sash(length*.28, 1.04)))
            elif name != "rear bay":
                openings.append(sash(length*.47, .98))
                if length > 5:
                    openings.append(sash(length*.47, 3.57, .82, 1.11))

        def detail(face, width, ops):
            if neighbour is None and width > 1.0:
                heights = [z for path in face.top for _, z in path]
                if heights and max(heights)-min(heights) < .055:
                    z = min(heights)
                    bx(face,.024,width-.024,.002,.34,z-.15,z+.02,TRIM,"wood","b")
            if lod:
                return
            cased(face, ops, TRIM, w=.092, d=.041, slot="wood")
            for op in ops:
                if op.get("door") and op["x1"]-op["x0"] < 1.6:
                    if side == "S":
                        awning(face, op["x0"]-.22, op["x1"]+.22, op["z1"]+.48,
                               out=.52, drop=.22, color="#635e53")
                    x, z = op["x1"]+.17, op["z1"]-.1
                    bx(face, x-.042, x+.042, 0, .12, z-.16, z+.05, "#4b4d44", "metal", "b")
        return dict(color="#aeb8af", slot="clapboard", ops=openings,
                    base=(.43, "concrete", "#969289"), extra=detail)

    ground = {0:[.04,.07], 1:[.07,.02], 2:[.02,-.05], 3:[-.05,-.18],
              4:[-.18,-.09], 5:[-.09,-.23], 6:[-.23,-.04,-.15], 7:[-.15,-.09],
              8:[-.09,-.24], 9:[-.24,-.17], 10:[-.17,-.14], 11:[-.14,-.12,-.24],
              12:[-.24,-.10], 13:[-.10,-.21], 14:[-.21,-.08,-.12], 15:[-.12,.05,.04]}
    stand(mesh, zones, lod, -.76, facade, cope=TRIM, g=slope(ring, ground))


draw.angle = ANGLE
build = turned(draw)
