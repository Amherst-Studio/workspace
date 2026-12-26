"""Bay Road duplex, survey 41.

MEASURED: the high southwest hip, long rear gable wings and lower annexes.
FOUND: the 2025 MassGIS aerial shows the same joined roofs and solar strips.
INFERRED: the south hip is the street front, with additional access from the drive.
MADE UP: window spacing, siding, recessed doors, steps and drainage.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import Polygon, box

from cloud_common import flat, parts, tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx, q, turned, uv

NAME = "Bay Road duplex"
IDS = ["toa-28"]
SEAT = {"toa-28": .49}
ANGLE = 4.39
SIDING = "#e6dac6"
TRIM = "#f6efe1"
STONE = "#928b7e"
ROOF = "#666765"


def draw(m, b, lod, pieces):
    outline = Polygon(uv(b["ring"], ANGLE))
    walls = outline.buffer(-.33, join_style=2)
    hip = Body((-14.24, -1.25, -11.63, -4.86),
               [(.422, 0, 12.03), (-.425, 0, 5.43),
                (0, .425, 10.91), (0, -.421, 3.94)],
               color=ROOF, trim=TRIM, thick=.18)
    main = Body((-12.34, -1.60, -5.96, 2.65),
                [(.364, 0, 9.71), (-.24, 0, 4.90)],
                color=ROOF, trim=TRIM, thick=.18)
    back = Body((-12.06, -6.87, 2.13, 7.21),
                [(.48, 0, 8.91), (-.48, 0, -.20)],
                color="#74746c", trim=TRIM, thick=.16)
    link = Body((-2.08, 6.22, -.02, 7.96),
                [(0, .24, 4.67), (0, -.62, 8.98)],
                color="#747773", trim=TRIM, thick=.17)
    east = Body((5.74, 17.46, -.02, 7.99),
                [(0, .56, 3.24), (0, -.667, 9.21)],
                color="#777974", trim=TRIM, thick=.16)
    end = Body((17.20, 20.90, 3.92, 7.98),
               [(0, -.17, 4.23)], color="#777973", trim=TRIM, thick=.15)
    for roof in (hip, main, back, link, east, end):
        roof.cheek = ("clapboard", SIDING)

    remaining = walls
    zones = []
    for name, cutter, roofs in (
        ("front house", box(-30, -30, 0, -4.90), [hip, main]),
        ("north return", box(-30, 2.57, -6.92, 30), [back, main]),
        ("east end", box(17.39, -30, 30, 30), [end, east]),
        ("east wing", box(5.96, -30, 30, 30), [east, link, end]),
        ("connecting wing", box(-2.03, -.04, 30, 30), [link, main, east]),
        ("west house", box(-30, -30, 30, 30), [main, hip, back]),
    ):
        for part in parts(remaining.intersection(cutter)):
            if part.area > .06:
                zones.extend(tile(list(part.exterior.coords)[:-1], [],
                                  (name, 0, dict(bodies=roofs))))
        remaining = remaining.difference(cutter)

    def look(zone, adjacent, length, side, a, c):
        n = zone["name"]
        front = n == "front house" and side == "S" and length > 10
        wing_entry = n == "east wing" and side == "S" and length > 9
        openings = []
        if not adjacent and length > 2.3:
            xs = (.16, .33, .50, .67, .84) if front else (
                (.18, .40, .62, .84) if length > 9 else
                ((.30, .72) if length > 4.5 else (.52,)))
            for at in xs:
                if (front and at == .50) or (wing_entry and at == .40):
                    z = .24 if front else .35
                    openings.append(W(length*at, 1.03, z, z+2.10, door=True,
                                      head=None, case=TRIM, frame=TRIM, depth=.19,
                                      leaf="#8d433b" if front else "#4e6156"))
                else:
                    openings.append(W(length*at, 1.00 if front else .91, .83, 2.25, bars=(2, 1),
                                      frame=TRIM, case=TRIM, depth=.19, sill=False))
                if n in ("front house", "west house") and length > 5.5:
                    openings.append(W(length*at, .92, 3.66, 5.00, bars=(2, 1),
                                      frame=TRIM, case=TRIM, depth=.18, sill=False))

        def detail(f, width, cuts):
            if lod:
                return
            for cut in cuts:
                if not cut.get("door"):
                    if front:
                        for x0, x1 in ((cut["x0"]-.42, cut["x0"]-.13),
                                       (cut["x1"]+.13, cut["x1"]+.42)):
                            bx(f, x0, x1, .012, .062, cut["z0"], cut["z1"],
                               "#4e6659", "wood")
                    continue
                left, right, z = cut["x0"], cut["x1"], cut["z0"]
                bx(f, left-.22, right+.22, 0, .57, z-.52, z, STONE, "stone")
                bx(f, left-.27, right+.27, .57, .84, z-.52, z-.17, STONE, "stone", "")
                bx(f, left-.31, right+.31, .84, 1.09, z-.52, z-.34, STONE, "stone", "")
                if front:
                    bx(f, left-.26, right+.26, .01, .34, 2.53, 2.66, TRIM, "wood", "")
                    for x in (left-.095, right+.095):
                        bx(f, x-.083, x+.083, .012, .099, z, 2.53, TRIM, "wood")
                    q(f, left+.15, right-.15, z+.18, z+2.02, -.147, "#8d433b", "wood")
                    for row in (.35, .99, 1.63):
                        for x in (left+.30, right-.30):
                            q(f, x-.11, x+.11, z+row, z+row+.23,
                              -.136, "#a45a4d", "wood")
                else:
                    bx(f, left-.30, right+.30, .01, .51, 2.58, 2.70, ROOF, "wood", "")

        shade = SIDING if n.endswith("house") else "#bbc2b1"
        return dict(color=shade, slot="clapboard", ops=openings, extra=detail,
                    base=(.25, "stone", STONE))

    stand(m, zones, lod, -1.45, look)
    for roof, u0, u1, v0, v1, cols in (
        (link, .15, 4.73, 1.36, 4.34, 4),
        (east, 6.45, 8.88, 1.25, 4.35, 2),
        (east, 11.17, 13.59, 1.25, 4.35, 2),
        (east, 15.05, 17.13, 1.31, 4.34, 2),
    ):
        for col in range(1 if lod else cols):
            count = 1 if lod else cols
            x0, x1 = (u0+(u1-u0)*t/count for t in (col, col+1))
            panel = box(x0+.023, v0, x1-.023, v1)
            flat(m, panel, lambda u, v: roof.z(u, v)+.055, "metal_panel",
                 "#384957" if col%2 == 0 else "#435764")


draw.angle = ANGLE
build = turned(draw)
