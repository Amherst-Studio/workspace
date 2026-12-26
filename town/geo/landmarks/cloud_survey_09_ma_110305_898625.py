"""Late nineteenth-century Middle Street house and connected rear wing.

Measured: tall house ridge, short crossing gables, lower links and a
lower east roof with a small bright south projection. Found: the same
masses and service court in both recent MassGIS orthos.
Inferred: the opening pattern, siding and trim below the eaves.
"""
import os
import sys

from shapely.geometry import Polygon

sys.path.insert(0, os.path.dirname(__file__))
from cloud_common import square, tile
from cloud_downtown_2_common import Body, at, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_09_ma_110305_898625"
IDS = ["ma-110305_898625"]
ANGLE = -.22
TRIM = "#ddd2c0"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    house = Body((-22.32, -10.57, -1.57, 8.77),
                 [(-.08, .84, 8.51), (-.08, -.86, 13.92)],
                 color="#767b7c", trim=TRIM)
    south_cross = Body((-18.36, -12.28, -2.74, 3.16),
                       [(.95, 0, 24.04), (-.96, 0, -4.58)],
                       color="#767b7c", trim=TRIM)
    north_cross = Body((-17.6, -14.57, 5.14, 8.49),
                       [(.86, 0, 23.55), (-.91, 0, -4.37)],
                       color="#797d7e", trim=TRIM)
    link = Body((-12.89, -4.10, -1.24, 7.55),
                [(0, .67, 6.27), (0, -.63, 10.08)],
                color="#7e8582", trim=TRIM)
    north = Body((-9.26, -4.10, 5.30, 12.67),
                 [(.64, 0, 12.67), (-.64, 0, 3.14), (0, -.68, 12.56)],
                 color="#7e8582", trim=TRIM)
    corridor = Body((-4.72, 2.18, .08, 6.02),
                    [(0, .27, 4.36), (0, -.24, 6.03)],
                    color="#8b8b87", trim=TRIM)
    wing = Body((.60, 16.19, -12.25, .68),
                [(0, .72, 11.57), (0, -.66, 4.70)],
                color="#777a7b", trim="#b9b3a5")
    shallow = Body((.60, 16.19, -.36, 7.61),
                   [(0, -.277, 4.91), (-.009, 0, 5.02)],
                   color="#83837c", trim="#b9b3a5")
    porch = Body((.60, 7.51, -14.46, -8.56),
                 [(.59, 0, 3.52), (-.61, 0, 9.40)],
                 slot="roof_seam", color="#c5c2b6", trim=TRIM)
    outline = Polygon(ring).buffer(.33, join_style=2)
    for roof in (house, south_cross, north_cross, link, north, corridor, wing, shallow, porch):
        roof.poly = roof.poly.intersection(outline)
    zones = tile(ring, [
        ("home", (-22.4, -12.58, -2.6, 8.6), 0, dict(bodies=[house, south_cross, north_cross, link])),
        ("link", (-12.60, -4.46, -1.35, 12.5), 0, dict(bodies=[house, link, north, corridor])),
        ("passage", (-4.46, .94, 0, 6), 0, dict(bodies=[corridor, north, link, shallow, wing])),
    ], ("wing", 0, dict(bodies=[corridor, wing, shallow, porch])))

    def facade(zone, adjacent, length, side, start, end):
        name = zone["name"]
        front = side == "W" and name == "home"
        court = side == "S" and name in ("link", "passage")
        openings = []

        def sash(x, z, width=.96):
            openings.append(W(x, width, z, z + 1.30, depth=.14,
                              frame=TRIM, bars=(0, 1), head=None))

        def door(x):
            openings.append(W(x, 1.04, .17, 2.27, frame=TRIM,
                              leaf="#645549", door=True, depth=.16))

        if adjacent is None and front:
            for k in (.19, .50, .81):
                sash(length * k, 4.62)
            openings.append(W(length * .50, .69, 7.16, 8.05, depth=.13,
                              frame=TRIM, bars=(0, 1), head=None))
            sash(length * .19, 1.02)
            sash(length * .81, 1.02)
            door(length * .50)
        elif adjacent is None and length > 2.8:
            count = max(1, int(length / (3.04 if name == "home" else 3.65)))
            for k in range(count):
                x = length * (k + .5) / count
                if court and k == 0 and length > 3.4:
                    door(x)
                else:
                    sash(x, .98, .91 if name != "wing" else .81)
                if name in ("home", "link"):
                    sash(x, 4.18 if name == "home" else 3.43, .87)

        def details(frame, run, visible):
            if lod or adjacent:
                return
            for opening in visible:
                left, right = opening["x0"], opening["x1"]
                bottom, top = opening["z0"], opening["z1"]
                for x in (left - .08, right):
                    bx(frame, x, x + .08, 0, .035, bottom, top, TRIM, "wood")
                bx(frame, left - .08, right + .08, 0, .045,
                   top, top + .08, TRIM, "wood")
                if not opening.get("door"):
                    continue
                bx(frame, left - .22, right + .22, 0, .62,
                   -.21, bottom, "#a9a092", "stone")
                bx(frame, left - .27, right + .27, 0, .54,
                   top + .14, top + .26, "#a29783", "wood")
            if name == "wing" and side == "E" and run > 10:
                x = .36 * run
                bx(frame, x - 1.35, x + 1.35, .003, .07, -.42, 2.74,
                   "#8c7866", "board_batten")
                bx(frame, x - 1.47, x + 1.47, .06, .13, 2.71, 2.86,
                   "#665d52", "metal")
            if run > 2.1:
                x = run - .16
                bx(frame, x - .044, x + .044, .016, .079,
                   .16, at(frame.top, x), TRIM, "metal")

        color = {"home": "#d1bb9d", "link": "#c3ad92",
                 "passage": "#baa58e", "wing": "#a68571"}[name]
        return dict(color=color, slot="clapboard" if name != "wing" else "board_batten",
                    ops=openings, extra=details, base=(.34, "stone", "#8b8175"))

    stand(mesh, zones, lod, -1.3, facade)


draw.angle = ANGLE
build = turned(draw)
