"""Amherst Welding workshop.

MEASURED: low gable and the raised southeast roof from the scan. High points
along the west edge coincide with tree cover in the current aerial.
FOUND: the public map and company site identify the business. MassGIS 2025
shows the pale raised roof, darker original roof, and south work yard.
INFERRED: service entrance orientation from that yard.
MADE UP: facade finish, window and door pattern, trim and service hardware.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import Polygon, box

from cloud_common import tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx, turned, uv, q

NAME = "Amherst Welding"
IDS = ["toa-16501"]
ANGLE = 4.68
STEEL = "#8e9187"
OFF_WHITE = "#cecdc4"
BASE = "#837e73"


def draw(m, b, lod, pieces):
    outline = Polygon(uv(b["ring"], ANGLE))
    walls = list(outline.buffer(-.18, join_style=2).exterior.coords)[:-1]
    original = Body(outline, [(-.0054, .2678, 4.095), (-.004, -.14975, 3.3813)],
                    slot="roof_seam", color="#4c5657", trim="#888b82", thick=.17)
    wing = Body((1.72, 14.57, -6.43, 1.38), [(.003, .045, 5.553)],
                slot="roof_seam", color="#d8d6cd", trim=OFF_WHITE, thick=.18)
    wall_outline = Polygon(walls)
    bay_cut = box(1.89, -8.0, 15.0, 1.21)
    bay_wall = wall_outline.intersection(bay_cut)
    low_wall = wall_outline.difference(bay_cut)
    zones = tile(list(bay_wall.exterior.coords)[:-1], [],
                 ("shop bay", 0, dict(bodies=[wing, original])))
    zones += tile(list(low_wall.exterior.coords)[:-1], [],
                  ("low wing", 0, dict(bodies=[original])))

    def look(zone, adjacent, length, side, a, c):
        bay = zone["name"] == "shop bay"
        openings = []
        if not adjacent:
            if bay and side == "S" and length > 9:
                for at in (.29, .73):
                    openings.append(W(length*at, 3.10, -.25, 3.65, bars=(0, 0), head=None,
                                      depth=.22, frame="#77786f", glass="#62665e"))
            elif bay and side == "E" and length > 5:
                openings.append(W(length*.37, 1.02, -.26, 1.84, door=True,
                                  head=None, depth=.18, frame=OFF_WHITE, leaf="#646b60"))
                openings.append(W(length*.72, 1.05, .92, 2.24, frame=OFF_WHITE))
            elif not bay and side == "S" and length > 9:
                for at in (.21, .47, .83):
                    openings.append(W(length*at, 1.00, .54, 1.70, bars=(1, 0),
                                      frame=OFF_WHITE, depth=.17))
            elif length > 15:
                for at in (.13, .35, .66, .87):
                    openings.append(W(length*at, .80, .69, 1.67,
                                      bars=(1, 0), frame=OFF_WHITE, depth=.17))
            elif length > 4:
                openings.append(W(length*.48, .85, .68, 1.65, frame=OFF_WHITE))

        def detail(f, width, cuts):
            if lod:
                return
            for cut in cuts:
                left, right = cut["x0"], cut["x1"]
                if right-left > 2.8:
                    q(f, left+.08, right-.08, cut["z0"], cut["z1"], -.18, "#62665e", "metal_panel")
                    for z in (.25, .76, 1.27, 1.78, 2.29, 2.80, 3.31):
                        bx(f, left+.09, right-.09, -.17, -.14, z, z+.021,
                           "#535850", "metal")
                    for x in (left-.15, right+.15):
                        bx(f, x-.06, x+.06, .04, .16, -.34, .54, "#9c8050", "metal", "")
                elif cut.get("door"):
                    bx(f, left-.16, right+.16, 0, .44, -.54, -.26, BASE, "concrete")

        return dict(color=OFF_WHITE if bay else STEEL, slot="metal_panel",
                    ops=openings, extra=detail, base=(.19, "concrete", BASE))

    stand(m, zones, lod, -.72, look)


draw.angle = ANGLE
build = turned(draw)
