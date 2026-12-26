"""Hawthorn Road contemporary residence, survey 41.

MEASURED: west and central ridges, east hip, lower end roofs and south shed.
FOUND: the MassGIS 2025 aerial shows the same stepped roof plan, a west drive,
a north walk and a pale terrace on the south.
INFERRED: west garage and a north entry reached from the walk.
MADE UP: window openings, trim, wall finish, door hardware and landing details.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import Polygon, box

from cloud_common import parts, tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx, q, turned, uv

NAME = "Hawthorn Road contemporary residence"
IDS = ["toa-15232"]
ANGLE = 12.856
CLAP = "#a7aaa2"
TRIM = "#e4e1d4"
BASE = "#96948a"
ROOF = "#747875"


def draw(m, b, lod, pieces):
    outline = Polygon(uv(b["ring"], ANGLE))
    walls = outline.buffer(-.34, join_style=2)
    west = Body((-14.63, -6.12, -3.69, 8.19),
                [(.8364, 0, 16.1129), (-.5964, 0, 1.0037)],
                color="#757c78", trim=TRIM, thick=.18)
    spine = Body([(-8.73, -4.77), (2.36, -4.77), (2.36, 6.14),
                  (2.23, 7.02), (-4.06, 7.02), (-4.06, 6.48), (-8.73, 5.79)],
                 [(.8402, 0, 10.9035), (-.5502, 0, 8.4502)],
                 color=ROOF, trim=TRIM, thick=.18)
    connector = Body((-9.0, -4.12, -3.68, 6.56),
                     [(0, .395, 6.72), (0, -.38, 7.16)],
                     color="#7c817b", trim="#afb1a5", thick=.15)
    hip = Body((-1.58, 13.84, -5.06, 6.13),
               [(0, .377, 8.91), (0, -.755, 9.01), (-.8226, 0, 15.00)],
               color=ROOF, trim=TRIM, thick=.19)
    end = Body([(7.20, -6.94), (13.88, -6.94), (13.88, 3.14),
                (14.02, 3.14), (14.02, 7.03), (7.22, 7.03)],
               [(.6207, 0, -.6807), (-.78, 0, 14.90)],
               color="#7e8279", trim=TRIM, thick=.17)
    east_bay = Body((12.91, 16.49, -2.06, 3.23),
                    [(-.6747, 0, 14.81)], color="#777f79", trim=TRIM, thick=.16)
    south = Body([(-8.73, -10.20), (-1.20, -10.20), (-1.20, -7.91),
                  (1.70, -7.91), (1.70, -4.61), (-8.73, -4.61)],
                 [(0, .2335, 6.1841)], color="#858982", trim=TRIM, thick=.16)
    for roof in (west, spine, connector, hip, end, east_bay, south):
        roof.cheek = ("clapboard", CLAP)

    remaining = walls
    zones = []
    for name, cutter, roofs in (
        ("west gable", box(-30, -30, -9.14, 30), [west, connector]),
        ("southern return", box(-30, -30, 2.19, -4.81), [south, spine]),
        ("east bay", box(13.79, -2.05, 30, 3.21), [east_bay, end, hip]),
        ("east ends", box(7.23, -30, 30, 30), [end, east_bay, hip]),
        ("hip wing", box(1.72, -30, 30, 30), [hip, spine, end]),
        ("centre", box(-30, -30, 30, 30), [spine, connector, west, south, hip]),
    ):
        for part in parts(remaining.intersection(cutter)):
            if part.area > .05:
                zones.extend(tile(list(part.exterior.coords)[:-1], [],
                                  (name, 0, dict(bodies=roofs))))
        remaining = remaining.difference(cutter)

    def look(zone, adjacent, length, side, a, c):
        name = zone["name"]
        primary = name == "centre" and side == "N" and length > 4.8
        garage = name == "west gable" and side == "W" and length > 9
        openings = []
        if not adjacent and length > 2.3:
            if primary:
                openings.extend([W(length*.51, 1.10, .12, 2.22, door=True, head=None,
                                   frame=TRIM, case=TRIM, depth=.22, leaf="#46595a"),
                                 W(length*.77, .65, .92, 2.16, bars=(0, 1),
                                   frame=TRIM, case=TRIM, depth=.17)])
            elif garage:
                for at in (.28, .70):
                    openings.append(W(length*at, 2.68, -.20, 2.25, bars=(0, 0), head=None,
                                      frame=TRIM, case=TRIM, depth=.20, glass="#83877d"))
            else:
                fractions = (.19, .43, .67, .87) if length > 9 else (
                    (.24, .70) if length > 5.4 else (.50,))
                for at in fractions:
                    wide = name == "east bay" or (side == "S" and name != "west gable")
                    openings.append(W(length*at, 1.18 if wide else .88, .82, 2.12,
                                      bars=(0, 1), frame=TRIM, case=TRIM, depth=.17))
            if length > 5.3 and name in ("centre", "hip wing", "west gable") and not garage:
                for at in (.28, .70):
                    openings.append(W(length*at, .82, 3.42, 4.77, bars=(0, 1),
                                      frame=TRIM, case=TRIM, depth=.18))

        def detail(f, width, cuts):
            if lod:
                return
            for opening in cuts:
                if garage:
                    left, right = opening["x0"], opening["x1"]
                    q(f, left+.09, right-.09, opening["z0"]+.08, opening["z1"]-.08,
                      -.163, "#858b80", "wood")
                    for z in (.31, .79, 1.27, 1.75):
                        q(f, left+.09, right-.09, z, z+.022, -.156, "#71786f", "wood")
                    continue
                if not opening.get("door"):
                    continue
                left, right, z = opening["x0"], opening["x1"], opening["z0"]
                bx(f, left-.16, right+.16, 0, .50, z-.31, z, BASE, "concrete")
                if primary:
                    bx(f, left-.27, right+.27, .50, .77, z-.31, z-.09,
                       BASE, "concrete", "")
                    bx(f, left-.40, right+.40, 0, .74, 2.39, 2.52,
                       ROOF, "roof_asphalt", "")
                    for x in (left-.20, right+.20):
                        bx(f, x-.043, x+.043, 0, .19, 2.23, 2.40, TRIM, "wood")
            if width > 7.5:
                bx(f, .18, .245, .012, .083, .05, 2.85, "#8a9188", "metal")

        siding = CLAP if name in ("hip wing", "centre", "west gable") else "#a0a59a"
        return dict(color=siding, slot="clapboard", ops=openings, extra=detail,
                    base=(.20, "concrete", BASE))

    stand(m, zones, lod, -.78, look)


draw.angle = ANGLE
build = turned(draw)
