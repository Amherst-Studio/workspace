"""Amherst Chinese Christian Church, survey 41.

MEASURED: footprint and two unequal roof slopes from the local survey scan.
FOUND: church identification in OpenStreetMap and extant roof and east
approach in the 2025 MassGIS orthophoto. See the research note.
INFERRED: primary access at the northeast projection, from its path and landings.
MADE UP: wall materials, window and door layout, frames and service fittings.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import Polygon
from cloud_common import tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx

NAME = "Amherst Chinese Christian Church"
IDS = ["toa-16208"]
WALL = "#c5bba9"
TRIM = "#d1cfc3"
BASE = "#969287"
ROOF = "#54585b"


def build(b, lod, m, pieces):
    roof = Body(b["ring"], [(-.1982, .4281, 8.0963), (.1986, -.4269, 6.0666)],
                color=ROOF, trim=TRIM, thick=.18)
    walls = list(Polygon(b["ring"]).buffer(-.16, join_style=2).exterior.coords)[:-1]
    zones = tile(walls, [], ("hall", 0, dict(bodies=[roof])))

    def look(zone, adjacent, length, side, a, c):
        openings = []
        entry = side == "E" and 3.9 < length < 5.3 and max(a[0], c[0]) > 18.8
        frontage = length > 30 and side == "S"
        if entry:
            openings.append(W(length*.49, 1.74, -.23, 1.87, door=True, depth=.20,
                              head=None, case=TRIM, frame="#5b5e59", leaf="#535950"))
        elif frontage:
            for at in (.12, .24, .38, .54, .65, .76, .89):
                openings.append(W(length*at, 1.32, 1.08, 2.82, depth=.20,
                                  bars=(0, 1), frame=TRIM, sill=False))
        elif length > 30:
            for at in (.13, .24, .34, .46, .58, .72, .84, .93):
                openings.append(W(length*at, 1.13, .30, 1.72, depth=.19,
                                  bars=(1, 0), frame=TRIM, sill=False))
        elif length > 12:
            for at in (.25, .49, .72):
                openings.append(W(length*at, .96, 1.05, 2.53, depth=.19,
                                  bars=(0, 1), frame=TRIM, sill=False))

        def detail(f, width, cuts):
            if lod:
                return
            for opening in cuts:
                left, right = opening["x0"], opening["x1"]
                sill = opening["z0"]
                if opening.get("door"):
                    bx(f, left-.32, right+.32, 0, .61, sill-.35, sill, BASE, "concrete")
                    bx(f, right-.28, right-.21, -.12, -.026, .66, .88, TRIM, "metal", "")
                    for x in (left-.23, right+.23):
                        bx(f, x-.05, x+.05, 0, .12, 1.78, 2.01, "#5b5b50", "metal", "")
                else:
                    bx(f, left-.05, right+.05, 0, .07, sill-.055, sill, TRIM, "concrete")
            if width > 10:
                for x in (.28, width-.28):
                    h = roof.z(a[0]+(c[0]-a[0])*x/width, a[1]+(c[1]-a[1])*x/width)
                    bx(f, x-.035, x+.035, 0, .09, -.21, h-.19, "#a5a29a", "metal")

        return dict(color=WALL, slot="brick", ops=openings, extra=detail,
                    base=(.10, "concrete", BASE))

    stand(m, zones, lod, -1.48, look)
