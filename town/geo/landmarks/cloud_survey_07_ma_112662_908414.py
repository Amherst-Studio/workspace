"""Survey 07 Bayberry Lane Colonial. MassGIS 2025 and lidar verify roofs and approach."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_2_common import Body, N_, S_, E_, W_, W, bx, slope, square, stand, tile, turned, uv
from cloud_route9_2_common import awning, cased
from shapely.geometry import box

NAME = "cloud_survey_07_ma_112662_908414"
IDS = ["ma-112662_908414"]
ANGLE = 5.62
TRIM = "#d6d3ca"
ROOF = "#585c5e"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    ranges = [
        ("rear porch", (-15, 6, 6.55, 12), [(0, -.30, 6.81)]),
        ("garage wing", (-15, -6.15, -12, 6.55), [S_(-.55, 8.94, .68), N_(-.55, 8.94, .56)]),
        ("main house", (-6.15, 6.35, -12, 12), [S_(-.46, 10.10, .67), N_(-.46, 10.10, .43)]),
        ("east wing", (6.35, 14, -12, 12), [S_(.72, 8.60, .74), N_(.72, 8.60, .61)]),
    ]
    zones = tile(ring, [(name, area, 0, {"planes": planes}) for name, area, planes in ranges],
                 ("unused", 0, {}))
    gables = [
        ("garage wing", (-10, -6.15, -11, -2.6), -4.72, 7.83, .92),
        ("main house", (-6.15, -.43, -11, -2.6), -4.72, 7.83, .92),
        ("main house", (-1.3, 6.35, -8, -.5), 2.84, 9.58, .84),
        ("east wing", (6.35, 11.5, -6, -.35), 8.63, 7.83, .76),
    ]
    for zone in zones:
        poly = zone["poly"]
        bodies = [Body(poly, zone["o"]["planes"], color=ROOF, trim=TRIM, thick=0)]
        for name, area, ridge, height, pitch in gables:
            if zone["name"] != name:
                continue
            shape = poly.intersection(box(area[0], area[2], area[1], area[3]))
            if shape.area > .02:
                bodies.append(Body(shape, [W_(ridge, height, pitch), E_(ridge, height, pitch),
                                           N_(area[3], height-.48, .95)],
                                   color=ROOF, trim=TRIM, thick=.001))
        zone["o"]["bodies"] = bodies

    def facade(zone, neighbour, length, side, start, end):
        openings = []
        name = zone["name"]
        def window(center, sill, width=.94, height=1.3):
            return W(center, width, sill, sill+height, frame=TRIM, bars=(0, 1), depth=.16)
        def entry(center, width=1.02):
            return W(center, width, .22, 2.32, door=True, frame=TRIM, leaf="#555a55",
                     depth=.17, head=None, sill=False)
        if neighbour is None and length > 2.6:
            if side == "S" and name == "main house" and length > 4.8 and min(start[0],end[0]) > -.55:
                openings.extend((entry(length*.49), window(length*.19, .94),
                                 window(length*.79, .94), window(length*.49, 3.45, .86, 1.20)))
            elif side == "W" and name == "garage wing" and length > 8:
                openings.extend(W(length*f, 2.58, .07, 2.27, door=True, solid=True,
                                  frame=TRIM, leaf="#b8b5aa", depth=.13, sill=False, head=None)
                                for f in (.24, .65))
            elif name == "rear porch" and side == "N" and length > 4:
                openings.extend((entry(length*.67, 1.45), window(length*.25, 1.05, 1.55)))
            elif name != "rear porch":
                openings.append(window(length*.52, 1.04))
                if length > 6:
                    openings.append(window(length*.52, 3.57, .85, 1.18))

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
                if op.get("door") and op["x1"]-op["x0"] < 1.7:
                    if side == "S":
                        awning(face, op["x0"]-.22, op["x1"]+.22, op["z1"]+.48,
                               out=.52, drop=.22, color="#635e53")
                    x, z = op["x1"]+.20, op["z1"]-.10
                    bx(face, x-.055, x+.055, 0, .14, z-.16, z+.06, "#494a43", "metal", "b")
        return dict(color="#b8b0a0", slot="clapboard", ops=openings,
                    base=(.39, "concrete", "#8d8b84"), extra=detail)

    ground = {
        0: [.03,-.31,-.62,-.77], 1: [-.77,-.66], 2: [-.66,-.53],
        3: [-.53,-.49], 4: [-.49,-.38], 5: [-.38,-.31],
        6: [-.31,-.19,-.20], 7: [-.20,.03], 8: [.03,.09], 9: [.09,.24,.11,.03],
    }
    stand(mesh, zones, lod, -.95, facade, cope=TRIM, g=slope(ring, ground))


draw.angle = ANGLE
build = turned(draw)
