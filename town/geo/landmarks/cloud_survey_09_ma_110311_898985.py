"""Connected Middle Street apartments.

Measured: tall north-south ridge at the street block, quieter gables on
the north and east extensions, and low porch roofs. Found: the orthos
show the projecting west entrance, north path and paved south service side.
Inferred: entry details, ground-level glazing and wall colors.
"""
import os
import sys

from shapely.geometry import Polygon

sys.path.insert(0, os.path.dirname(__file__))
from cloud_common import square, tile
from cloud_downtown_2_common import Body, at, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_09_ma_110311_898985"
IDS = ["ma-110311_898985"]
ANGLE = .8
TRIM = "#ded8c8"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    main = Body([(-11.5, 4.46), (-11.5, -4.6), (-9.6, -6.1),
                 (-9.6, -10.71), (-.68, -10.71), (-.68, 4.46)],
                [(.65, 0, 13.23), (-.66, 0, 5.93)],
                color="#888d87", trim="#aebbbd")
    north = Body((-8.08, 3.2, 4.13, 15.53),
                 [(.65, 0, 8.86), (-.66, 0, 5.82)],
                 color="#929692", trim=TRIM)
    east = Body((-.97, 16.60, -10.47, .35),
                [(0, .81, 11.48), (0, -.65, 5.18), (-.13, 0, 9.35)],
                color="#838981", trim=TRIM)
    north_shed = Body((-.93, 12.72, -.50, 4.79),
                      [(0, -.36, 5.23)], color="#93938c", trim=TRIM)
    front = Body((-14.34, -10.95, -4.77, .26),
                 [(0, 1.20, 12.43), (0, -.25, 6.49)],
                 color="#939691", trim=TRIM)
    south = Body((-11.46, -4.12, -11.67, -4.15),
                 [(.22, 0, 6.48)], color="#92938a", trim=TRIM)
    bays = Body((2.12, 14.31, -11.99, -5.60),
                [(0, .20, 6.04)], color="#8d8e85", trim=TRIM)
    outline = Polygon(ring).buffer(.34, join_style=2)
    for roof in (main, north, east, north_shed, front, south, bays):
        roof.poly = roof.poly.intersection(outline)

    zones = tile(ring, [
        ("entry", (-14.4, -11.16, -4.46, -.06), 0, dict(bodies=[front, main])),
        ("north", (-8.1, 3.20, 4.44, 15.55), 0, dict(bodies=[north, main])),
        ("main", (-11.55, -.69, -11.7, 4.44), 0, dict(bodies=[main, front, south, north, east])),
    ], ("east", 0, dict(bodies=[east, north_shed, north, main, bays])))

    def elevation(zone, adjacent, length, side, start, end):
        name = zone["name"]
        door_edge = name == "entry" and side == "W"
        openings = []

        def door(x):
            openings.append(W(x, 1.04, .25, 2.35, door=True,
                              frame=TRIM, leaf="#526363", depth=.16))

        if adjacent is None and door_edge:
            door(length * .5)
        elif adjacent is None and length > 2.7:
            count = max(1, int(length / (2.95 if name == "main" else 3.4)))
            for k in range(count):
                x = length * (k + .5) / count
                has_door = (name == "east" and side == "S" and k == 0
                            or name == "north" and side == "E" and k == count - 1)
                sill = 1.04 if name == "main" else .96
                if has_door and length > 3.3:
                    door(x)
                else:
                    openings.append(W(x, .9, sill, sill + 1.25,
                                      frame=TRIM, bars=(0, 1), head=None, depth=.14))
                if name in ("main", "north", "east"):
                    openings.append(W(x, .88, 3.47, 4.62, frame=TRIM,
                                      bars=(0, 1), head=None, depth=.13))

        def fixtures(frame, run, shown):
            if lod or adjacent:
                return
            for opening in shown:
                left, right = opening["x0"], opening["x1"]
                low, high = opening["z0"], opening["z1"]
                for x in (left - .075, right):
                    bx(frame, x, x + .075, 0, .035, low, high, TRIM, "wood")
                bx(frame, left - .075, right + .075, 0, .04, high, high + .074,
                   TRIM, "wood")
                if not opening.get("door"):
                    continue
                bx(frame, left - .26, right + .26, 0, .70,
                   -.19, low, "#a6a094", "stone")
                bx(frame, left - .30, right + .30, .70, .96,
                   -.16, .10, "#a6a094", "stone", "b")
                bx(frame, left - .29, right + .29, 0, .62,
                   high + .13, high + .26, "#888b80", "wood")
            if run > 2.2:
                x = .15
                bx(frame, x - .048, x + .048, .016, .079,
                   .32, at(frame.top, x), TRIM, "metal")

        color = {"entry": "#b4c3c3", "main": "#aebbbd",
                 "north": "#bbc3bd", "east": "#b2b8ae"}[name]
        return dict(color=color, slot="clapboard", ops=openings, extra=fixtures,
                    base=(.34, "stone", "#948d7f"))

    stand(mesh, zones, lod, -.56, elevation)


draw.angle = ANGLE
build = turned(draw)
