"""Farmstead outbuilding, LOOKS UNPROVEN at ground level.

MEASURED: Survey footprint and grades, two main roof planes and a low west
extension. FOUND: MassGIS 2025 shows light metal roofing, two roof fixtures
and a south yard approach. INFERRED: Agricultural outbuilding from form and
farmyard context. MADE UP: Cladding below the eaves and opening details.
"""
from pathlib import Path
import sys

from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_04_ma_117809_904163"
IDS = ["ma-117809_904163"]
ROOF = "#c4c7c9"
WALL = "#aaa9a0"
TRIM = "#c7c8be"
BASE = "#8c8980"
DOOR = "#807f73"
BREAKS = (-5.15, 2.0)
GRADES = (-.10, -.08, -.05, .16, -.72, -.69)


def transverse(x, y):
    return x + .014 * y


def height(x, y):
    u = transverse(x, y)
    if u < BREAKS[0]:
        return 4.02 + .52 * (u - BREAKS[0])
    return min(6.34 + .325 * (u - 2), 6.34 - .336 * (u - 2))


def roof(mesh, ring):
    patches = [Polygon(ring)]
    for u in BREAKS:
        cut = LineString([(u + .42, -30), (u - .42, 30)])
        patches = [plane for p in patches for plane in split(p, cut).geoms]
    for p in patches:
        mesh.poly([(x, y, height(x, y)) for x, y in orient(p).exterior.coords[:-1]],
                  "roof_seam", ROOF)


def siding(mesh, a, b, edge, lod):
    u0, u1 = transverse(*a), transverse(*b)
    fractions = [0, 1]
    fractions += [(u - u0) / (u1 - u0) for u in BREAKS if min(u0, u1) < u < max(u0, u1)]
    points = [(t, height(*(v + t * (w - v) for v, w in zip(a, b)))) for t in sorted(fractions)]
    low = min(h for _, h in points)
    grade = min(GRADES[edge], GRADES[(edge + 1) % len(GRADES)])

    def draw(f, length):
        openings = []
        if edge == 3:
            openings = [
                W(length * .57, 3.5, -.12, 3.18, door=True, depth=.17, leaf=DOOR, frame=TRIM),
                W(length * .83, 1.0, -.44, 1.66, door=True, depth=.16, leaf=DOOR, frame=TRIM),
            ]
        if edge in (0, 4, 5):
            positions = (.30, .70) if edge == 0 else (.23, .50, .77) if edge == 4 else (.30, .73)
            openings = [W(length * t, .86, 1.75, 2.48, bars=(1, 0), frame=TRIM,
                          head=None, depth=.13) for t in positions]
        wall(f, length, -1.04, low, WALL, openings, lod, "metal_panel")
        for (t0, h0), (t1, h1) in zip(points, points[1:]):
            x0, x1 = t0 * length, t1 * length
            top = [(x0, 0, low), (x1, 0, low)]
            if h1 > low + 1e-5:
                top.append((x1, 0, h1))
            if h0 > low + 1e-5:
                top.append((x0, 0, h0))
            if len(top) > 2:
                f.poly(top, "metal_panel", WALL)
            f.poly([(x0, -.035, h0-.13), (x1, -.035, h1-.13),
                    (x1, -.035, h1), (x0, -.035, h0)], "metal_panel", TRIM)
        if lod:
            return
        if edge == 3:
            center = length * .57
            # Recess a solid equipment shutter behind the exterior guides.
            q(f, center-1.75, center+1.75, -.12, 3.18, -.072, DOOR, "metal_panel")
            for offset in (-1.79, 1.68):
                bx(f, center+offset, center+offset+.10, .03, .10, -.13, 3.22, TRIM, "metal")
            bx(f, center-1.82, center+1.82, .02, .13, 3.16, 3.24, TRIM, "metal")
            for z in (.68, 1.47, 2.25):
                q(f, center-1.66, center+1.66, z, z+.034, -.076, "#919083", "metal")
            handle = length * .83 + .24
            bx(f, handle, handle+.055, -.07, .03, .53, .58, "#454744", "metal")
            bx(f, center-1.84, center+1.84, 0, .44, -.23, -.125, BASE, "concrete")
        if edge in (0, 4):
            for x in (.38, length-.38):
                f.tube((x, -.067, grade+.15), (x, -.067, low-.13), .038,
                       n=6, slot="metal_panel", color=TRIM)
        for op in openings:
            if not op.get("door"):
                bx(f, op["x0"]-.04, op["x1"]+.04, 0, .065, 1.69, 1.76, TRIM, "metal")

    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    ring = record["ring"]
    roof(mesh, ring)
    for edge, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        siding(mesh, a, b, edge, lod)
    for y in (-7.8, 5.1):
        x = 1.66 - .014 * y
        z = height(x, y)
        mesh.tube((x, y, z-.07), (x, y, z+.29), .16, n=8,
                  slot="metal_panel", color="#929795")
