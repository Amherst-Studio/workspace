"""West Pomeroy Lane residence.

Measured: recorded perimeter, asymmetric three-plane roof and rear wing from
the survey scan. Found: MassGIS 2025 shows a green-grey roof with a long dark
strip, the rear wing, and the approach from the north. Inferred: siding,
fenestration, entries and the exact construction of the roof strip.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_19_toa_15197"
IDS = ["toa-15197"]
ROOF = "#747e71"
SIDING = "#a9a596"
TRIM = "#d1cabc"
GROUND = [-.52, -.35, -.36, -.20, -.09, .01, .10, .10, .04, -.18, -.40]


def cross_section(x, y):
    return y + .049 * x


def height(x, y):
    v = cross_section(x, y)
    if v < 0:
        return 7.37 + .286 * v
    if v < 2.76:
        return 7.37 + .595 * v
    return 9.012 - .615 * (v - 2.76)


def wing_height(x, y):
    return 4.69 + .024 * (y+7) - .055 * (x-9.7)


def skin(mesh, section, top, seams, slot, colour):
    surfaces = [section]
    for cut in seams:
        line = LineString([(-40, cut+1.96), (40, cut-1.96)])
        surfaces = [part for surface in surfaces for part in split(surface, line).geoms]
    for surface in surfaces:
        loop = list(orient(surface).exterior.coords)[:-1]
        mesh.poly([(x, y, top(x, y)) for x, y in loop], slot, colour)


def side(mesh, a, b, profile, grade, edge, lod):
    length = math.dist(a, b)
    eave = min(z for _, z in profile)
    if length < .05:
        return

    def draw(f, span):
        ops = []
        if edge == 9:
            ops = [W(span*.52, 1.02, .05, 2.17, door=True, leaf="#55594c", frame=TRIM)]
            for t in (.17, .32, .72, .86):
                ops.append(W(span*t, 1.25, 1.01, 2.28, frame=TRIM, bars=(1, 1), head=None))
        elif edge in (0, 10):
            for t in ((.24, .54, .79) if edge == 0 else (.27, .66)):
                ops.append(W(span*t, 1.13, .94, 2.19, frame=TRIM, bars=(1, 1), head=None))
        elif edge == 3:
            ops = [W(span*.48, 1.0, .04, 2.16, door=True, frame=TRIM)]
        q(f, 0, span, grade-.29, grade+.23, 0, "#8e8a7b", "concrete")
        wall(f, span, grade+.23, eave, SIDING, ops, lod, slot="clapboard")
        for (x0, z0), (x1, z1) in zip(profile, profile[1:]):
            parts = [(x0, 0, eave), (x1, 0, eave)]
            if z1-eave > .003:
                parts.append((x1, 0, z1))
            if z0-eave > .003:
                parts.append((x0, 0, z0))
            if len(parts) > 2:
                f.poly(parts, "clapboard", SIDING)
            f.poly([(x0,-.04,z0-.16),(x1,-.04,z1-.16),(x1,-.04,z1),(x0,-.04,z0)],
                   "wood", TRIM)
        if not lod and edge == 9:
            d = span*.52
            bx(f, d-.70, d+.70, .015, .63, grade-.19, .03, "#979386", "concrete")
            bx(f, d+.68, d+.84, .018, .15, 1.94, 2.28, "#32352d", "metal")
            f.extrude([(-.64,2.39),(0,2.68),(0,2.81),(-.64,2.52)],
                      d-.83,d+.83,"roof_asphalt","#606b5e")

    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    r = [tuple(p) for p in record["ring"]]
    # The low wing meets the main building between the two re-entrant corners.
    body = Polygon([r[0], r[1], *r[5:]])
    wing = Polygon(r[1:6])
    skin(mesh, body, height, (0, 2.76), "roof_asphalt", ROOF)
    skin(mesh, wing, wing_height, (), "roof_seam", "#83877c")

    for edge, (a, b) in enumerate(zip(r, r[1:] + r[:1])):
        is_wing = 1 <= edge <= 4
        top = wing_height if is_wing else height
        length = math.dist(a, b)
        profile = [(0, top(*a)), (length, top(*b))]
        va, vb = cross_section(*a), cross_section(*b)
        if not is_wing:
            for cut in (0, 2.76):
                if min(va, vb) < cut < max(va, vb):
                    t = (cut-va)/(vb-va)
                    x, y = (p+t*(q-p) for p, q in zip(a, b))
                    profile.append((length*t, top(x,y)))
        side(mesh, a, b, sorted(profile), GROUND[edge], edge, lod)

    # Extend the long north eave off the wall and finish its exposed edge.
    a,b=r[9],r[10]
    span=math.dist(a,b)
    ox,oy=.34*(b[1]-a[1])/span, -.34*(b[0]-a[0])/span
    outer=[(x+ox,y+oy) for x,y in (a,b)]
    roof_edge=[(*p,height(*p)) for p in (b,a,*outer)]
    mesh.poly(roof_edge,"roof_asphalt",ROOF)
    c,d=outer
    mesh.poly([(*c,height(*c)-.15),(*d,height(*d)-.15),(*d,height(*d)),(*c,height(*c))],
              "wood",TRIM)
    # The main wall is visible above the lower roof at the junction.
    a, b = r[1], r[5]
    mesh.poly([(*a, wing_height(*a)), (*b, wing_height(*b)),
               (*b, height(*b)), (*a, height(*a))], "clapboard", SIDING)
    # Visible dark strip just below the ridge, on the south-facing roof.
    count = 11 if not lod else 1
    for index in range(count):
        left = -8.7 + index*14.4/count
        right = left + 14.4/count - .045
        patch = [(x, v-.049*x) for x, v in
                 [(left,.54),(right,.54),(right,1.68),(left,1.68)]]
        mesh.poly([(x, y, height(x,y)+.055) for x,y in patch], "metal", "#35413f")
