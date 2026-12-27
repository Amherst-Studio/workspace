"""Echo Hill Road residence, survey 41.

MEASURED: two offset ridges, three end and return gables, and a low shed return.
FOUND: 2025 MassGIS confirms the footprint and two solar groups.
INFERRED: entry on the south, where the route meets the long cross-gable.
MADE UP: siding, windows, door, landing and service fittings.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import Polygon, box

from cloud_common import flat, parts, tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx, q, turned, uv

NAME = "Echo Hill Road residence"
IDS = ["toa-9193"]
ANGLE = 8.0
CLAP = "#6388a1"
TRIM = "#f2ede0"
BASE = "#9b9389"
ROOF = "#6a6863"


def draw(m, b, lod, pieces):
    outline = Polygon(uv(b["ring"], ANGLE)).simplify(.045, preserve_topology=True)
    walls = outline.buffer(-.34, join_style=2)
    main = Body((-10.90, .20, -5.86, 4.84),
                [(0, .4494, 7.99), (0, -.8632, 7.14)],
                color=ROOF, trim=TRIM, thick=.18)
    middle = Body([(-.22, -4.44), (7.74, -4.44), (7.74, 6.99),
                   (3.65, 6.99), (3.65, 4.76), (-.22, 4.76)],
                  [(0, .4437, 5.01), (0, -.3886, 5.95)],
                  color="#686866", trim=TRIM, thick=.18)
    east = Body((7.36, 14.46, -1.18, 7.48),
                [(0, .4022, 3.84), (0, -.4088, 6.08)],
                color=ROOF, trim=TRIM, thick=.17)
    south = Body((-10.93, -3.44, -11.00, -4.52),
                 [(.669, 0, 10.57), (-.6279, 0, 1.10)],
                 color=ROOF, trim=TRIM, thick=.18)
    north = Body((-4.62, 4.03, 4.15, 9.48),
                 [(.3249, 0, 4.85), (-.3252, 0, 4.65)],
                 color="#77756d", trim=TRIM, thick=.17)
    return_roof = Body((-3.61, .12, -10.25, -4.34),
                       [(-.2228, 0, 3.36)], color="#77746e", trim=TRIM, thick=.15)
    for roof in (main, middle, east, south, north, return_roof):
        roof.cheek = ("clapboard", CLAP)
    # Ordered wall partitions prevent the tall and short masses sharing a facade.
    # Cut directly with planar shapes to avoid slivers along the outside wall.
    parts_by_roof = [
        ("south cross gable", box(-30, -30, -3.49, -5.30), [south, main]),
        ("shed return", box(-3.49, -30, .05, -4.39), [return_roof, main]),
        ("north gable", box(-30, 4.51, 7.48, 30), [north, main, middle]),
        ("east wing", box(7.48, -30, 30, 30), [east, middle]),
        ("middle wing", box(.06, -30, 30, 30), [middle, east, north]),
    ]
    zones = []
    remaining = walls
    for name, cutter, roofs in parts_by_roof:
        for part in parts(remaining.intersection(cutter)):
            if part.area > .10:
                zones.extend(tile(list(part.exterior.coords)[:-1], [],
                                  (name, 0, dict(bodies=roofs))))
        remaining = remaining.difference(cutter)
    for part in parts(remaining):
        if part.area > .10:
            zones.extend(tile(list(part.exterior.coords)[:-1], [],
                              ("main house", 0, dict(bodies=[main, south, north]))))

    def look(zone, adjacent, length, side, a, c):
        front = zone["name"] == "south cross gable" and side == "S" and length > 6
        windows = []
        if not adjacent and length > 2.4:
            centres = (.22, .55, .81) if length > 9 else ((.26, .73) if length > 5 else (.50,))
            if front:
                windows.append(W(length*.56, 1.02, .22, 2.32, door=True, head=None,
                                 leaf="#ac784b", frame=TRIM, case=TRIM, depth=.19))
                centres = (.23, .83)
            for at in centres:
                windows.append(W(length*at, 1.22 if front else .99, .68, 2.14,
                                 frame=TRIM, case=TRIM, depth=.17, bars=(0, 1), sill=False))
            if side in "EW" and length > 6:
                windows.append(W(length*.55, .90, 2.95, 4.16,
                                 frame=TRIM, case=TRIM, depth=.16, bars=(0, 1), sill=False))

        def detail(f, width, openings):
            if lod:
                return
            for opening in openings:
                if opening.get("door"):
                    a, c = opening["x0"], opening["x1"]
                    # Brick stoop, shallow hood and a vertical lite in the stained door.
                    bx(f, a-.28, c+.28, 0, .70, -.37, .19, "#936552", "brick")
                    bx(f, a-.32, c+.32, .70, 1.02, -.37, .035, "#936552", "brick", "")
                    bx(f, a-.28, c+.28, -.012, .71, .19, .22, BASE, "stone", "")
                    f.extrude([(-.76, 2.43), (.015, 2.56), (.015, 2.68), (-.76, 2.53)],
                              a-.36, c+.36, "roof_asphalt", "#68675f")
                    for x in (a-.18, c+.18):
                        f.extrude([(-.54, 2.47), (.008, 2.31), (.008, 2.45), (-.32, 2.51)],
                                  x-.045, x+.045, "wood", TRIM)
                    q(f, a+.15, c-.15, .58, 2.20, -.147, "#ac784b", "wood")
                    q(f, a+.35, a+.63, 1.29, 2.06, -.134, "#506570", "glass")
                    bx(f, c+.25, c+.39, .02, .16, 1.68, 1.91, "#7d694e", "metal", "")
            if width > 8:
                bx(f, .14, .20, .015, .10, -.19, 2.7, "#858478", "metal")

        return dict(color=CLAP, slot="clapboard", ops=windows, extra=detail,
                    base=(.14, "stone", BASE))

    stand(m, zones, lod, -.76, look)
    for roof, start, stop, v0, v1 in (
        (main, -10.18, -.42, -3.95, -1.28),
        (middle, .54, 7.24, -2.31, .68),
    ):
        if lod:
            flat(m, box(start, v0, stop, v1), lambda u, v: roof.z(u, v)+.067,
                 "metal_panel", "#394c5a")
            continue
        for row in range(2):
            for col in range(6):
                x0 = start+(stop-start)*col/6
                y0 = v0+(v1-v0)*row/2
                panel = box(x0+.029, y0+.027, x0+(stop-start)/6-.029, y0+(v1-v0)/2-.027)
                flat(m, panel, lambda u, v: roof.z(u, v)+.067, "metal_panel",
                     ("#334656", "#384c61", "#405568")[(col+row)%3])


draw.angle = ANGLE
build = turned(draw)
