"""Amherst Kingdom Hall, south of Pomeroy Village.

Measured main and west cross gables from the scan. The current orthophoto
shows the same envelope, the south parking walk and rounded north paving.
The ArcGIS place marker identifies the religious building at this position.
Wall finish, exact openings and lighting are inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cloud_common import tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx

NAME = "Amherst Kingdom Hall"
IDS = ["toa-15165"]
ROOF = "#77746e"
TRIM = "#d2cbb9"
BRICK = "#9b7e6d"
BASE = "#a7a093"


def build(b, lod, m, pieces):
    main = Body([(-5.32, -17.67), (8.64, -17.39), (8.40, -6.36),
                 (11.96, -6.28), (11.55, 12.85), (-9.56, 12.62),
                 (-9.38, -4.89), (-5.66, -4.85)],
                [(.335, .007, 5.59), (-.34, -.007, 6.60)],
                color=ROOF, trim=TRIM, thick=.17)
    west = Body((-16.20, -5.62, 3.45, 12.58),
                [(0, .32, 1.31), (0, -.32, 6.70)],
                color=ROOF, trim=TRIM, thick=.17)
    north_entry = Body((-2.36, 4.30, 11.38, 13.43),
                       [(0, -.21, 6.55)], color=ROOF, trim=TRIM, thick=.17)
    zones = tile(b["ring"], [
        ("north vestibule", (-2.23, 4.11, 12.40, 13.45), 0,
         dict(bodies=[north_entry, main])),
        ("west wing", (-16.22, -5.71, 3.50, 12.60), 0, dict(bodies=[west, main])),
    ], ("hall", 0, dict(bodies=[main])))

    def look(zone, adjacent, length, compass, a, c):
        if adjacent:
            return dict(color=BRICK, slot="brick")
        o = []
        south = compass == "S" and a[1] < -15 and length > 9
        east = compass == "E" and length > 14
        north = zone["name"] == "north vestibule" and compass == "N" and length > 4
        if south or east or north:
            x = length*(.51 if not east else .44)
            o.append(W(x, 1.95 if south or north else 1.05, .13, 2.23,
                       door=True, depth=.20, head=None, frame=TRIM, case=TRIM,
                       glass="#515e59", leaf="#676b5e"))
        if south:
            for x in (length*.18, length*.82):
                o.append(W(x, 1.72, 1.09, 2.86, bars=(1, 1), case=TRIM, sill=False,
                           frame=TRIM, depth=.18))
        elif compass in "EW" and length > 5.1:
            for x in (length*.21, length*.73):
                o.append(W(x, 1.14, 1.27, 2.26, bars=(1, 0), case=TRIM, sill=False,
                           frame=TRIM, depth=.18))
        elif length > 4.5 and not north:
            o.append(W(length*.52, 1.26, 1.09, 2.37, bars=(1, 1),
                       frame=TRIM, case=TRIM, sill=False, depth=.18))

        def detail(f, length, openings):
            if lod:
                return
            for w in openings:
                if w.get("door"):
                    a, b = w["x0"], w["x1"]
                    bx(f, a-.38, b+.38, 0, .58, -.06, .13, BASE, "concrete", "")
                    for x in (a-.23, b+.23):
                        bx(f, x-.06, x+.06, 0, .13, 1.87, 2.15, "#555951", "metal", "")
            if length > 6:
                bx(f, length-.30, length-.21, .015, .1, .35,
                   min(z for segment in f.top for _, z in segment)-.10,
                   TRIM, "metal", "")

        return dict(color=BRICK, slot="brick", ops=o, extra=detail,
                    base=(.28, "concrete", BASE))

    stand(m, zones, lod, -.62, look)
    for x, y in ((1.48, -12.2), (1.60, -6.2), (1.57, 4.1)):
        z = main.z(x, y)
        m.tube((x, y, z-.09), (x, y, z+.16), .09, n=7, slot="metal", color="#9b9d95")
