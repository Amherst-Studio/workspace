"""Frost Lane area raised ranch, 1975. LOOKS UNPROVEN.

MEASURED: Offset gable ridge at x - .08*y = -7.60 m, low east plane
at 2.89 m, and sloping northwest projection. Ground follows the survey.
FOUND: MassGIS 2025 shows the same roof junctions and a southeast drive.
INFERRED: Entry and service access from the south and east.
MADE UP: Siding, glazing rhythm, frames, thresholds and entry hardware.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_12_ma_112658_907239"
IDS = ["ma-112658_907239"]
SIDING = "#a69e8a"
TRIM = "#b5ad98"
BASE = "#858078"
ROOFS = {
    "main": ("roof_asphalt", "#a4a196"),
    "east": ("roof_membrane", "#988777"),
    "north": ("roof_asphalt", "#98978a"),
}


def u(x, y):
    return x - .08 * y


def v(x, y):
    return y + .08 * x


def height(kind, x, y):
    if kind == "east":
        return 2.89
    if kind == "north":
        return 5.18 - .157 * v(x, y)
    return 7.67 - max(.172 * (-7.60 - u(x, y)), .164 * (u(x, y) + 7.60))


def section_at(x, y):
    if u(x, y) > 5.52:
        return "east"
    if v(x, y) > 3.22:
        return "north" if u(x, y) < -2 else "east"
    return "main"


def line_u(value):
    return LineString([(value - 3.2, -40), (value + 3.2, 40)])


def panels(ring):
    parts = [ring]
    for line in (line_u(5.52), LineString([(-40, 6.42), (40, .02)])):
        parts = [child for part in parts for child in split(part, line).geoms]
    for part in parts:
        mid = part.representative_point()
        kind = section_at(mid.x, mid.y)
        for plane in split(part, line_u(-7.60)).geoms:
            yield kind, list(orient(plane).exterior.coords[:-1])


def foundation(x, y):
    # Match the higher bank at the southwest and the lower drive on the east.
    if y < -4 and -11 < x < 3:
        return -.05
    return -1.41 if x > -1 else -1.15


def facade(mesh, a, b, kind, lod, exterior, inner):
    za, zb = (height(kind, *p) for p in (a, b))
    low_a, low_b = ((foundation(*p) for p in (a, b)) if exterior else
                    (height(inner, *p) for p in (a, b)))
    if max(za - low_a, zb - low_b) < .003:
        return

    def draw(f, length):
        if not exterior:
            f.poly([(0, 0, low_a), (length, 0, low_b),
                    (length, 0, zb), (0, 0, za)], "clapboard", SIDING)
            return
        top = min(za, zb)
        lower = min(low_a, low_b)
        front = b[0] - a[0] > .65 * length and max(a[1], b[1]) < -4
        openings = []
        if length > 2.1:
            count = max(1, round(length / (3.2 if front else 4.2)))
            for j in range(count):
                center = length * (j + .5) / count
                if front and kind == "east" and j == 0 and length > 3.1:
                    openings.append(W(center, .99, -.82, 1.28, door=True,
                                      head=None, depth=.14, frame=TRIM))
                else:
                    openings.append(W(center, min(1.42, length / count * .66),
                                      .94, 1.97, bars=(1, 0), head=None,
                                      depth=.13, frame=TRIM))
                if kind == "main" and length > 3.4:
                    openings.append(W(center, 1.15, 3.42, 4.55, bars=(1, 0),
                                      head=None, depth=.12, frame=TRIM))
        plinth = -.88
        q(f, 0, length, lower, plinth, 0, BASE, "concrete")
        wall(f, length, plinth, top, SIDING, openings, lod, slot="clapboard")
        if za > top + .003:
            f.poly([(0, 0, top), (length, 0, top), (0, 0, za)], "clapboard", SIDING)
        elif zb > top + .003:
            f.poly([(0, 0, top), (length, 0, top), (length, 0, zb)], "clapboard", SIDING)
        f.poly([(0, -.035, za-.17), (length, -.035, zb-.17),
                (length, -.035, zb), (0, -.035, za)], "wood", TRIM)
        if not lod:
            for opening in openings:
                if opening.get("door"):
                    x0, x1 = opening["x0"], opening["x1"]
                    bx(f, x0-.14, x1+.14, .01, .38, -.98, -.83, BASE, "concrete")
                    bx(f, x1+.21, x1+.32, .012, .13, 1.02, 1.25,
                       "#514c3f", "metal")

    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    ring = Polygon(record["ring"])
    for kind, rim in panels(ring):
        slot, colour = ROOFS[kind]
        mesh.poly([(x, y, height(kind, x, y)) for x, y in rim], slot, colour)
        for a, b in zip(rim, rim[1:] + rim[:1]):
            if math.dist(a, b) < .01:
                continue
            dx, dy = b[0]-a[0], b[1]-a[1]
            x, y = (a[0]+b[0])/2, (a[1]+b[1])/2
            exterior = ring.boundary.distance(Point(x, y)) < .005
            step = .04 / math.hypot(dx, dy)
            inner = section_at(x + dy*step, y - dx*step)
            if exterior or inner != kind:
                facade(mesh, a, b, kind, lod, exterior, inner)
