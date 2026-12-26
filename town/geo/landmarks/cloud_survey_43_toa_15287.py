"""Linked office pavilions northwest of the Pomeroy Village shops.

MEASURED: offset north gables, south cross gable, diagonal entrance and link.
FOUND: 2025 MassGIS shows large solar arrays on the south slope of the north
       pavilion, the north parking walk and the diagonal southeast approach.
INFERRED: the southeast approach is the main door of the south pavilion.
MADE UP: glazing, secondary doors, siding and other facade details.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cloud_common import side
from cloud_downtown_route9_common import Body, profile, roof, upwall
from old_campus_common import W, bays, bx, face, turned, uv
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

NAME = "Pomeroy Village linked office pavilions"
IDS = ["toa-15287"]
ROOF = "#767777"
WALL = "#c2beb0"
TRIM = "#e4dfd3"
BASE = "#a29f95"
GLASS = "#47545a"
ANGLE = -2.32


def draw(m, b, lod, pieces):
    outline = list(orient(Polygon(uv(b["ring"], ANGLE))).exterior.coords)[:-1]
    spec = dict(color=ROOF, trim=TRIM, thick=.12)
    north = Body((-4.90, 13.01, 3.10, 19.15),
                 [(0, .493, 6.89-.493*11.39), (0, -.493, 6.89+.493*11.39)],
                 **spec)
    north_west = Body((-11.13, -4.90, 3.89, 19.18),
                      [(0, .50, 6.68-.50*11.54), (0, -.50, 6.68+.50*11.54)],
                      **spec)
    south = Body((-12.15, 11.34, -14.80, -2.36),
                 [(0, .658, 7.37+.658*8.59), (0, -.658, 7.37-.658*8.59)],
                 **spec)
    gable = Body((-11.31, .91, -22.44, -8.70),
                 [(.65, 0, 7.35+.65*5.12), (-.65, 0, 7.35-.65*5.12)],
                 **spec)
    connector = Body((3.26, 6.02, -2.89, 3.87),
                     [(.35, 0, 3.25-.35*4.72), (-.35, 0, 3.25+.35*4.72)],
                     color="#69766e", trim=TRIM, thick=.12)
    entrance = Body([(0.49,-19.58), (3.23,-18.48), (4.76,-17.04), (5.39,-14.16),
                     (1.35,-10.37), (-2.25,-14.65)],
                    [(.36, .33, 9.03), (-.36, -.33, 2.83), (.34, -.36, 1.13)],
                    **spec)
    def look(length, compass, a, c):
        ops = []
        diagonal = (length > 2.0 and abs(a[0]-c[0]) > .65 and abs(a[1]-c[1]) > .65
                    and min(a[1], c[1]) < -15 and 2.8 < a[0]+c[0] < 4.1)
        north_door = min(a[1], c[1]) > 17 and compass == "N" and length > 5
        if diagonal or north_door:
            x = length*(.50 if diagonal else .23)
            ops.append(W(x, min(1.85, length-.50), .15, 2.25, door=True, depth=.19,
                         case=TRIM, frame=TRIM, glass=GLASS, leaf="#5d665e"))
        if length > 3.6 and not diagonal:
            for x in bays(length, max(1, round(length/3.15)), .25):
                if north_door and abs(x-length*.23) < 1.75:
                    continue
                w = 1.45 if length > 6.0 else 1.03
                ops.append(W(x, w, .96, 2.31, bars=(1, 1), head=None, depth=.14,
                             case=TRIM, frame=TRIM, glass=GLASS))

        def detail(f, length, openings):
            if lod:
                return
            for op in openings:
                if op.get("door"):
                    x0, x1 = op["x0"], op["x1"]
                    bx(f, x0-.14, x1+.14, 0, .55, -.06, .15, BASE, "concrete", "")
                    bx(f, x1+.10, x1+.25, 0, .13, 1.86, 2.14, "#64665d", "metal", "")
            if length > 6:
                bx(f, length-.27, length-.19, .02, .10, .28, 2.83, TRIM, "metal", "")

        return dict(color=WALL, slot="clapboard", ops=ops, extra=detail,
                    base=(.34, "concrete", BASE))

    buildings = [north, north_west, south, gable, connector, entrance]
    footprint = Polygon(outline)
    edges = footprint.buffer(.22, join_style=2)
    for body in buildings:
        body.poly = body.poly.intersection(edges)
        body.own = footprint
    roof(m, buildings, lod)
    for a, c in zip(outline, outline[1:]+outline[:1]):
        cap = profile(buildings, a, c)
        if not cap:
            continue
        # The lower link has its roof at about three metres. A few short
        # footprint returns extend to the edge of its fascia.
        cap = [[(x, z if z > 1.5 else 2.80) for x, z in seg] for seg in cap]

        def exterior(f, length):
            opts = look(length, side(a, c), a, c)
            opened = upwall(f, [[(0, -.67), (length, -.67)]], cap, WALL,
                            opts["ops"], lod, "clapboard", opts["base"])
            opts["extra"](f, length, opened)

        face(m, a, c, exterior)
    for body, lo, hi, columns in [
        (north_west, -10.13, -5.02, 5), (north, -4.56, 5.52, 10), (north, 5.74, 12.14, 6)
    ]:
        y0, y1 = 4.75, 10.92
        xstep, ystep = (hi-lo)/columns, (y1-y0)/5

        def panel(a, b, c, d, lift, color):
            m.poly([(x, y, body.z(x, y)+lift) for x, y in ((a,c),(b,c),(b,d),(a,d))],
                   "metal_panel", color)

        panel(lo, hi, y0, y1, .06, "#8e9292")
        if lod:
            panel(lo+.025, hi-.025, y0+.025, y1-.025, .09, "#505d62")
            continue
        for u in range(columns):
            for v in range(5):
                a, c = lo+u*xstep, y0+v*ystep
                panel(a+.031, a+xstep-.031, c+.031, c+ystep-.031, .09, "#434e53")


draw.angle = ANGLE
build = turned(draw)
