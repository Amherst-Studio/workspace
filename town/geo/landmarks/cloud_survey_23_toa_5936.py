"""Market Hill Road accessory building.

MEASURED: Survey ring and stair trace, four gambrel planes and two low gable
planes fitted to the laser scan. FOUND: MassGIS 2025 aerial confirms both
wings and their muted gray roofing.
INFERRED: South entrance from the stair trace. MADE UP: Siding and trim
colors, window and door layouts, hardware and rainwater goods.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, wall

NAME = "cloud_survey_23_toa_5936"
IDS = ["toa-5936"]
GAMBREL = [(1.7005, .1885, 19.162), (.5672, .0635, 11.8669),
           (-.583, -.0665, 8.0802), (-1.6687, -.1907, 7.9026)]
GABLE = [(.0675, -.1935, 4.8461), (-.171, .4462, 2.9286)]
JOINT = (-.117, 1., -3.55)
ROOF = "#535957"
SIDING = "#837e72"
TRIM = "#a9a598"
BASE = "#77756c"


def height(plane, point):
    a, b, c = plane
    return a * point[0] + b * point[1] + c


def cut(poly, plane):
    """Keep the part of a ring below the plane's zero contour."""
    result = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        h, k = height(plane, p), height(plane, q)
        if h <= 0:
            result.append(p)
        if (h < 0 < k) or (k < 0 < h):
            t = h / (h - k)
            result.append(tuple(a + t * (b - a) for a, b in zip(p, q)))
    return result


def pitched_roof(mesh, ring, planes):
    """Roof facets are the lower envelope of the measured slopes."""
    for plane in planes:
        patch = ring
        for other in planes:
            if plane != other:
                patch = cut(patch, tuple(a - b for a, b in zip(plane, other)))
        if len(patch) >= 3:
            mesh.poly([(*p, height(plane, p)) for p in patch], "roof_asphalt", ROOF)


def window(x, width=1.1, sill=1.22):
    return W(x, width, sill, sill + 1.08, bars=(0, 1), depth=.16,
             frame=TRIM, glass="#393f3c", head=None)


def door(x, width):
    return W(x, width, .15, 2.25, door=True, depth=.2, frame=TRIM, leaf="#55544b")


def facade(mesh, p, q, top, lod, edge, above=None):
    def draw(f, length):
        z1, z2 = top(p), top(q)
        if above:
            bottom1, bottom2 = above(p), above(q)
            gap1, gap2 = z1 - bottom1, z2 - bottom2
            if max(gap1, gap2) < .005:
                return
            if gap1 < .005:
                t = gap1 / (gap1 - gap2) if gap1 < 0 else 0
                f.poly([(length * t, 0, bottom1 + t * (bottom2 - bottom1)),
                        (length, 0, bottom2), (length, 0, z2)], "wood", SIDING)
            elif gap2 < .005:
                t = gap1 / (gap1 - gap2) if gap2 < 0 else 1
                f.poly([(0, 0, bottom1),
                        (length * t, 0, bottom1 + t * (bottom2 - bottom1)),
                        (0, 0, z1)], "wood", SIDING)
            else:
                f.poly([(0, 0, bottom1), (length, 0, bottom2),
                        (length, 0, z2), (0, 0, z1)], "wood", SIDING)
            return
        base = min(z1, z2)
        openings = []
        if edge == 5:
            openings = [window(2.05), door(length * .51, 1.9), window(length - 1.85)]
        elif edge == 2:
            openings = [door(length * .57, 1.04)]
        elif edge in (0, 1, 3, 4) and length > 4:
            openings = [window(length * t, .95) for t in (.27, .72)]
        if base < 2.5:
            openings = []
        wall(f, length, -.65, base, SIDING, openings, lod, "wood")
        if abs(z1 - z2) > .005:
            f.poly([(0, 0, base), (length, 0, base),
                    (length, 0, z2), (0, 0, z1)], "wood", SIDING)
        if not lod:
            for x in (.06, length - .11):
                if length > .35:
                    bx(f, x, x + .055, 0, .045, -.12, base - .10, TRIM, "wood")
            if edge == 5:
                cx = length * .51
                bx(f, cx - 1.15, cx + 1.15, 0, .61, -.20, .148, BASE, "concrete")
                bx(f, cx - 1.15, cx + 1.15, .61, .92, -.20, .035, BASE, "concrete")
                for side in (-1, 1):
                    x = cx + side * 1.22
                    bx(f, x - .07, x + .07, 0, .12, 1.92, 2.15, "#484942", "metal")
    face(mesh, p, q, draw)


def build(b, lod, m, pieces):
    ring = [tuple(p) for p in b["ring"]]
    def junction(p, q):
        h, k = height(JOINT, p), height(JOINT, q)
        t = h / (h - k)
        return tuple(x + t * (y - x) for x, y in zip(p, q))

    east = junction(ring[0], ring[1])
    west = junction(ring[4], ring[5])
    wings = [[ring[0], east, west, ring[5]],
             [ring[1], ring[2], ring[3], ring[4], west, east]]
    for wing, planes in zip(wings, (GAMBREL, GABLE)):
        pitched_roof(m, wing, planes)

    def tall(p):
        return min(height(plane, p) for plane in GAMBREL)

    def low(p):
        return min(height(plane, p) for plane in GABLE)

    def segments(p, q, planes):
        cuts = {0., 1.}
        for i, a in enumerate(planes):
            for b in planes[:i]:
                hp = height(a, p) - height(b, p)
                hq = height(a, q) - height(b, q)
                if hp * hq < 0:
                    t = hp / (hp - hq)
                    point = tuple(x + t * (y - x) for x, y in zip(p, q))
                    h = height(a, point)
                    if all(h < height(plane, point) + .001 for plane in planes):
                        cuts.add(t)
        points = [tuple(x + t * (y - x) for x, y in zip(p, q)) for t in sorted(cuts)]
        return zip(points, points[1:])

    for wing, planes, top in zip(wings, (GAMBREL, GABLE), (tall, low)):
        for p, q in zip(wing, wing[1:] + wing[:1]):
            if math.dist(p, q) < .005:
                continue
            edge = None
            for i, (u, v) in enumerate(zip(ring, ring[1:] + ring[:1])):
                dx, dy = v[0] - u[0], v[1] - u[1]
                if all(abs(dx * (z[1] - u[1]) - dy * (z[0] - u[0])) < .001 for z in (p, q)):
                    edge = i
                    break
            if edge == 0 and top == low:
                continue
            if edge == 0 and top == tall and q == east:
                for a, c in segments(p, ring[1], planes):
                    minimum = min(top(a), top(c))
                    facade(m, a, c, lambda _: minimum, lod, edge)
                    if max(top(a), top(c)) > minimum + .005:
                        facade(m, a, c, top, lod, None, above=lambda _: minimum)
                for a, c in segments(ring[1], east, planes):
                    facade(m, a, c, top, lod, None, above=low)
                continue
            if edge is None:
                if top == tall:
                    for a, c in segments(p, q, planes):
                        facade(m, a, c, tall, lod, None, above=low)
                continue
            spans = list(segments(p, q, planes))
            eave = min(top(p), top(q))
            facade(m, p, q, lambda _: eave, lod, edge)
            for a, c in spans:
                if max(top(a), top(c)) > eave + .005:
                    facade(m, a, c, top, lod, None, above=lambda _: eave)
