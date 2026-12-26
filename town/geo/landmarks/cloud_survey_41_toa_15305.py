"""Hawthorn Road colonial residence, survey 41.

MEASURED: the steep central gable, low east roof and lower south return.
FOUND: the 2025 MassGIS aerial shows the central and north gables, the east
walk and the rear terrace at the survey footprint.
INFERRED: the main entrance on the east side where the street walk arrives.
MADE UP: exterior siding, doors, window rhythm, trim and standing hardware.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import Polygon, box

from cloud_common import parts, tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx, q, turned, uv

NAME = "Hawthorn Road colonial residence"
IDS = ["toa-15305"]
ANGLE = -5.75
SIDING = "#d7b671"
TRIM = "#f5eee1"
BASE = "#98908a"
ROOF = "#686762"


def draw(m, b, lod, pieces):
    outline = Polygon(uv(b["ring"], ANGLE))
    walls = outline.buffer(-.35, join_style=2)
    central = Body([(-5.80, -.07), (-4.71, -.07), (-4.71, -9.33),
                    (6.93, -9.33), (6.93, 3.58), (-5.80, 3.58)],
                   [(.7443, 0, 9.77), (-.73, 0, 11.17)],
                   color=ROOF, trim=TRIM, thick=.18)
    entrance = Body((6.07, 8.94, -9.25, 3.32),
                    [(-.37, 0, 6.98)], color="#75746e", trim=TRIM, thick=.17)
    south = Body((-4.73, 4.28, -14.76, -9.00),
                 [(.59, 0, 5.47), (-.60, 0, 6.44), (0, .50, 11.53)],
                 color="#77756d", trim=TRIM, thick=.17)
    north = Body([(-9.38, 5.76), (-6.67, 5.76), (-6.67, 4.28),
                  (-1.45, 4.28), (-1.45, 14.01), (-9.38, 14.01)],
                 [(.8432, 0, 12.45), (-.81, 0, 3.10)],
                 color="#6b6a64", trim=TRIM, thick=.18)
    link = Body((-5.8, 2.21, 3.16, 7.28),
                [(.71, 0, 10.05), (-.76, 0, 7.20), (0, .55, 5.34), (0, -.78, 12.79)],
                color=ROOF, trim="#ada89b", thick=.13)
    rear = Body((-3.42, 3.83, 3.17, 11.78),
                [(-.26, 0, 4.82)], color="#74736b", trim=TRIM, thick=.16)
    dormer = Body((-6.85, -3.88, 8.30, 11.68),
                  [(0, 1.32, -3.52), (0, -1.32, 23.02)],
                  color=ROOF, trim=TRIM, thick=.13)
    east_dormers = [Body((4.06, 6.74, v-.78, v+.78), [(-.27, 0, 9.30)],
                         color="#716e65", trim=TRIM, thick=.11)
                    for v in (.72, -6.59)]
    for roof in (central, entrance, south, north, link, rear, dormer, *east_dormers):
        roof.cheek = ("clapboard", SIDING)

    remaining = walls
    zones = []
    for name, cutter, roofs in (
        ("east entry", box(6.06, -30, 30, 30), [entrance, central, *east_dormers]),
        ("south return", box(-30, -30, 30, -9.27), [south, central]),
        ("north gable", box(-30, 5.66, -2.50, 30), [north, link, rear, dormer]),
        ("north shed", box(-2.50, 6.72, 30, 30), [rear, north, link, dormer]),
        ("ridge link", box(-30, 3.34, 30, 30), [link, central, north, rear]),
        ("main house", box(-30, -30, 30, 30), [central, north, entrance, south, *east_dormers]),
    ):
        for part in parts(remaining.intersection(cutter)):
            if part.area > .05:
                zones.extend(tile(list(part.exterior.coords)[:-1], [],
                                  (name, 0, dict(bodies=roofs))))
        remaining = remaining.difference(cutter)

    def look(zone, adjacent, length, side, a, c):
        name = zone["name"]
        street = name == "east entry" and side == "E" and length > 8
        openings = []
        if not adjacent and length > 2.3:
            xs = (.17, .37, .62, .84) if length > 9 else (
                 (.26, .73) if length > 5.2 else (.52,))
            for at in xs:
                if street and at == .62:
                    openings.append(W(length*at, 1.09, .25, 2.35, door=True,
                                      head=None, frame=TRIM, case=TRIM, depth=.19,
                                      leaf="#3f5463"))
                else:
                    openings.append(W(length*at, .99, .80, 2.29, bars=(1, 1),
                                      frame=TRIM, case=TRIM, depth=.17, sill=False))
                if name in ("main house", "north gable", "ridge link") and length > 5.6:
                    openings.append(W(length*at, .96, 3.81, 5.13, bars=(1, 1),
                                      frame=TRIM, case=TRIM, depth=.16, sill=False))
            if name == "south return" and side == "S" and length > 5:
                openings = [W(length*.49, 2.62, .03, 2.29, door=True, head=None,
                              frame=TRIM, case=TRIM, depth=.16, leaf="#776d5e")]

        def detail(f, width, cuts):
            if lod:
                return
            for opening in cuts:
                if not opening.get("door"):
                    continue
                x0, x1, z = opening["x0"], opening["x1"], opening["z0"]
                bx(f, x0-.21, x1+.21, 0, .55, z-.39, z, BASE, "stone")
                if street:
                    # Low posted portico with a closed gable and a slate stoop.
                    bx(f, x0-.40, x1+.40, .55, 1.06, z-.39, z-.012, BASE, "stone", "")
                    bx(f, x0-.45, x1+.45, 1.06, 1.34, z-.39, z-.16, BASE, "stone", "")
                    l, r, ridge = x0-.46, x1+.46, (x0+x1)/2
                    d, eave, top = 1.11, 2.53, 2.94
                    f.poly([(l,-d,eave), (r,-d,eave), (ridge,-d,top)], "wood", TRIM)
                    f.poly([(l,.02,eave), (l,-d,eave), (ridge,-d,top),
                            (ridge,.02,top)], "roof_asphalt", ROOF)
                    f.poly([(ridge,.02,top), (ridge,-d,top), (r,-d,eave),
                            (r,.02,eave)], "roof_asphalt", ROOF)
                    bx(f, l, r, .005, d, eave-.10, eave, TRIM, "wood", "")
                    for x in (x0-.25, x1+.25):
                        bx(f, x-.065, x+.065, .86, .99, z, eave-.1, TRIM, "wood", "")
                    q(f, x0+.16, x1-.16, z+.20, z+1.45, -.146, "#3f5463", "wood")
                    for x in (x0+.32, x1-.32):
                        q(f, x-.095, x+.095, z+.35, z+1.31, -.135, "#526c7a", "wood")
            if width > 7.0:
                bx(f, .20, .27, .012, .086, .18, 2.75, "#8e887d", "metal")

        return dict(color=SIDING, slot="clapboard", ops=openings, extra=detail,
                    base=(.21, "stone", BASE))

    stand(m, zones, lod, -.98, look)
    for v in (.72, -6.59):
        m.poly([(6.753, v-.49, 6.49), (6.753, v+.49, 6.49),
                (6.753, v+.49, 7.17), (6.753, v-.49, 7.17)], "wood", TRIM)
        m.poly([(6.765, v-.39, 6.58), (6.765, v+.39, 6.58),
                (6.765, v+.39, 7.08), (6.765, v-.39, 7.08)], "glass", "#505a59")


draw.angle = ANGLE
build = turned(draw)
