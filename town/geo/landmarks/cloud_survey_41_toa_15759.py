"""Pelham Auto Service's timber shop, behind the blue parts building.

MEASURED: scan ridge and roof falls, with the jogs of the recorded perimeter.
FOUND: the shop's website shows the east gable and north wall, vertical weathered
boards, the high round sign and the small gable windows. MassGIS 2025 shows the
standing envelope and the lighter, gridded covering on the south roof.
INFERRED: the exact joints in the south roof covering and lower door divisions.
MADE UP: the portions of the west and south elevations hidden in the photos.
"""
from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import Polygon, box

import letters
from cloud_common import tile
from cloud_downtown_route9_common import Body, flat, stand
from old_campus_common import W, bx

NAME = "Pelham Auto Service"
IDS = ["toa-15759"]
BOARD = "#403b3a"
TRIM = "#8c8174"
ROOF = "#526568"
BASE = "#86817a"
SOUTH = (-.14845, .42708, 9.43565)
NORTH = (.13405, -.39292, 9.07969)


def build(b, lod, m, pieces):
    outline = Polygon(b["ring"])
    walls = list(outline.buffer(-.16, join_style=2).exterior.coords)[:-1]
    roof = Body(outline, [SOUTH, NORTH], slot="roof_seam", color=ROOF,
                trim="#8d8f82", thick=.18)
    zones = tile(walls, [], ("shop", 0, dict(bodies=[roof])))

    def look(zone, adjacent, length, side, a, c):
        east = side == "E" and min(a[0], c[0]) > 7
        sign_wall = east and a[1]+c[1] > 8
        north = side == "N" and length > 20
        openings = []
        if sign_wall:
            x = length*.20
            openings.extend([W(x, 1.55, 3.74, 4.63, bars=(2, 0), frame=TRIM),
                             W(length*.73, 1.55, 3.60, 4.62, frame="#5f584d"),
                             W(length*.44, 1.01, .06, 2.16, door=True, frame=TRIM,
                               depth=.18, leaf="#67665d", head=None)])
        elif east and length > 7:
            openings.extend([W(length*.41, 2.72, .05, 3.05, door=True, depth=.23,
                               frame="#686356", leaf="#60564b", head=None),
                             W(length*.77, .95, 3.55, 4.38, frame=TRIM)])
        elif north:
            for at in (.11, .25, .40, .63, .78, .90):
                openings.append(W(length*at, .67, 1.42, 2.39, frame="#666457",
                                  depth=.20, sill=False))
        elif length > 10:
            openings.extend([W(length*.31, 2.72, .03, 2.90, door=True,
                               frame="#817e72", leaf="#676c63", head=None),
                             W(length*.71, .88, 1.51, 2.40, frame=TRIM)])
        elif length > 5:
            openings.append(W(length*.50, .86, 1.35, 2.27, frame=TRIM))

        def detail(f, width, cuts):
            if sign_wall:
                x, z = width*.20, 6.34
                f.poly([(x+1.36*cos(t*pi/12), -.08, z+1.36*sin(t*pi/12))
                        for t in range(24)], "paint", "#e9ddc0")
                for line, height in (("PELHAM", 6.80), ("AUTO", 6.19), ("SERVICE", 5.63)):
                    letters.sign(f, line, x, -.08, height, .32, depth=.024,
                                 color="#694330", lod=lod)
            if lod:
                return
            for opening in cuts:
                left, right = opening["x0"], opening["x1"]
                if opening.get("door"):
                    bx(f, left-.10, right+.10, 0, .47, -.10, .05, BASE, "concrete")
                    if right-left > 2:
                        for z in (.51, .96, 1.41, 1.86, 2.31, 2.76):
                            bx(f, left+.07, right-.07, -.17, -.145, z, z+.022,
                               "#514b43", "metal")
            if north:
                for x in (.24, width-.25):
                    bx(f, x-.037, x+.037, 0, .10, .10, 4.54, "#737a74", "metal")

        wall = BOARD if east or north else "#655447"
        return dict(color=wall, slot="board_batten", ops=openings, extra=detail,
                    base=(.15, "concrete", BASE))

    stand(m, zones, lod, -.62, look)

    # The shallow gray covering on the south slope follows the measured plane.
    a, d, h = SOUTH
    light_roof = outline.buffer(-.10, join_style=2).intersection(
        Polygon([(-25, -22), (26, -22), (26, 6.28), (-25, -9.42)]))
    flat(m, light_roof, lambda x, y: a*x+d*y+h+.029, "roof_seam", "#abaea6")
