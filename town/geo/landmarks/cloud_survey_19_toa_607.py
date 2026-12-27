"""Hampshire College Farm Main Animal Barn.

MEASURED: Survey ring and ground profiles. The scan shows an asymmetric main
gable and a much lower east wing. Roof slopes and ridge positions are in metres.
FOUND: The 2025 MassGIS aerial shows charcoal roofing and the farmyard approach.
The college farm tour depicts red agricultural siding and pale door trim.
INFERRED: The barn is approached from the east farmyard, off West Street.
MADE UP: Exact door positions, hardware, and vent positions on unproven sides.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Polygon
from shapely.ops import split
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import bx, face, q, wall, W

NAME = "cloud_survey_19_toa_607"
IDS = ["toa-607"]
RED = "#7b4036"
TRIM = "#bfb7a4"
ROOF = "#707570"
WING_ROOF = "#828e8a"
BASE = "#969183"


def roof_height(x, y, wing=False):
    section = y + .04 * x
    if wing:
        return min(3.51 + .40 * (section + 6.75), 3.51 - .39 * (section + 6.75))
    return min(8.60 + .545 * (section - 3.06), 8.60 - .56 * (section - 3.06))


def roof(mesh, shape, ridge, wing=False):
    line = LineString([(-40, ridge + 1.6), (40, ridge - 1.6)])
    for plane in split(shape, line).geoms:
        loop = orient(plane).exterior.coords[:-1]
        mesh.poly([(x, y, roof_height(x, y, wing)) for x, y in loop],
                  "roof_seam" if wing else "roof_asphalt", WING_ROOF if wing else ROOF)
    return list(orient(shape).exterior.coords[:-1])


def panel(f, x, width, bottom, height, colour, lod):
    if lod:
        q(f, x-width/2, x+width/2, bottom, bottom+height, .018, colour, "wood")
        return
    left, right = x-width/2, x+width/2
    q(f, left, right, bottom, bottom+height, .065, colour, "board_batten")
    for post in (left, right-.11):
        bx(f, post, post+.11, .095, .14, bottom, bottom+height-.12, TRIM, "wood")
    bx(f, left, right, .095, .14, bottom+height-.12, bottom+height, TRIM, "wood")
    for post in (x-.16, x+.11):
        bx(f, post, post+.045, .13, .205, bottom+1.02, bottom+1.19,
           "#2c2925", "metal")
    if width > 3:
        # The farm tour depicts pale rails over the two barn door leaves.
        for level in (.39, .96, 1.52, 2.07):
            q(f, left+.13, right-.13, bottom+level, bottom+level+.075, .102,
              TRIM, "wood")
        q(f, x-.05, x+.05, bottom+.06, bottom+height-.14, .116, TRIM, "wood")
    bx(f, left-.04, right+.04, .015, .17, bottom-.10, bottom-.015,
       BASE, "concrete")


def siding(mesh, a, b, eave_a, eave_b, ridge, lod, kind, ground):
    length = math.dist(a, b)
    top = min(eave_a, eave_b)
    if top < .9:
        return

    def draw(f, span):
        q(f, 0, span, ground-.45, ground+.19, 0, BASE, "concrete")
        ops = []
        if kind == "yard":
            ops = [W(span*.72, .82, 1.49, 2.38, bars=(0, 1), frame=TRIM, head=None)]
        if kind == "north":
            ops = [W(span*t, .74, 1.68, 2.45, bars=(0, 1), frame=TRIM, head=None)
                   for t in (.26, .7)]
        wall(f, span, ground+.19, top, RED, ops, lod, slot="board_batten")
        if kind == "yard":
            panel(f, span*.39, min(3.35, span*.48), ground+.06, 2.85, "#68392f", lod)
        elif kind == "south":
            panel(f, span*.72, 1.04, ground+.10, 2.12, "#6b392e", lod)
        elif kind == "west":
            panel(f, span*.59, 2.8, ground+.06, 2.36, "#67392f", lod)
        elif kind == "wing" and 3.1 < span < 4:
            panel(f, span*.5, min(1.12, span*.52), ground+.10, 2.1, "#704235", lod)
        profile = [(0, eave_a), (span, eave_b)]
        va, vb = a[1]+.04*a[0], b[1]+.04*b[0]
        if min(va, vb)<ridge<max(va, vb):
            t=(ridge-va)/(vb-va)
            profile.insert(1, (t*span, 3.51 if kind == "wing" else 8.60))
        for (x0,z0),(x1,z1) in zip(profile,profile[1:]):
            if max(z0,z1)>top+.003:
                f.poly([(x0,0,top),(x1,0,top)]
                       + ([(x1,0,z1)] if z1 > top+.002 else [])
                       + ([(x0,0,z0)] if z0 > top+.002 else []),
                       "board_batten", RED)
            f.poly([(x0,-.035,z0-.18),(x1,-.035,z1-.18),
                    (x1,-.035,z1),(x0,-.035,z0)], "wood", "#5b3c33")
        if not lod and kind == "yard":
            bx(f, span*.39-.19, span*.39+.19, 0, .22, 3.05, 3.19, "#514a3f", "metal")

    face(mesh, a, b, draw)


def wing_end(mesh, north, south):
    # The wing rises above the main roof near the south eave. Follow both
    # slopes up to the wing ridge, then taper to their intersection.
    def along(a, b, t):
        return tuple(x + t * (y - x) for x, y in zip(a, b))

    def gap(p):
        return roof_height(*p, True) - roof_height(*p)

    start, end = (y + .04 * x for x, y in (north, south))
    peak = along(north, south, (-6.75 - start) / (end - start))
    crossing = along(north, peak, -gap(north) / (gap(peak) - gap(north)))
    lower = (*peak, roof_height(*peak))
    upper = (*peak, roof_height(*peak, True))
    mesh.poly([(*crossing, roof_height(*crossing)), lower, upper], "board_batten", RED)
    mesh.poly([lower, (*south, roof_height(*south)),
               (*south, roof_height(*south, True)), upper], "board_batten", RED)


def build(b, lod, mesh, pieces):
    r = [tuple(p) for p in b["ring"]]
    join = (7.22, -9.37)
    main = Polygon([join, *r[3:7]])
    lean_to = Polygon([join, r[7], *r[:4]])
    for wing, section, ridge in [(False, main, 3.06), (True, lean_to, -6.75)]:
        rim = roof(mesh, section, ridge, wing)
        for a, c in zip(rim, rim[1:]+rim[:1]):
            if wing and {a, c} == {join, r[3]}:
                wing_end(mesh, r[3], join)
                continue
            if wing:
                kind, ground = "wing", -.23
            else:
                kind = {frozenset((r[3],r[4])): "yard",
                        frozenset((r[4],r[5])): "north",
                        frozenset((r[5],r[6])): "west",
                        frozenset((r[6],join)): "south"}.get(frozenset((a,c)), "join")
                ground = -.09 if kind == "north" else -.06
            siding(mesh, a, c, roof_height(*a, wing), roof_height(*c, wing),
                   ridge, lod, kind, ground)
