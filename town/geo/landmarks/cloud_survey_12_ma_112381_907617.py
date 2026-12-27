"""Bent contemporary house near Lady Slipper Lane. LOOKS UNPROVEN.

MEASURED: Six roof planes from the assigned lidar, and the survey footprint.
FOUND: MassGIS 2025 shows the bent roof, wooded approach and solar array.
INFERRED: The driveway approaches the inside elbow from the east.
MADE UP: Wall finish, openings, door hardware and the array's frame.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_12_ma_112381_907617"
IDS = ["ma-112381_907617"]
PLANES = (
    ((-.604, -.444, 5.500), (.577, .423, 12.487)),
    ((-.291, -.674, 3.587), (.296, .680, 9.174)),
    ((.687, -.082, 11.323), (-.728, .103, -.136)),
)
ROOF = ("#666b65", "#72766f", "#83877e")
WALL = "#80745e"
TRIM = "#d6cbb4"


def height(plane, point):
    x, y = point
    a, b, c = plane
    return a*x + b*y + c


def roof_planes(shape, pair):
    a, b = pair
    dx, dy, c = (p-q for p, q in zip(a, b))
    if abs(dx) > abs(dy):
        ridge = LineString([(-(dy*y+c)/dx, y) for y in (-50, 50)])
    else:
        ridge = LineString([(x, -(dx*x+c)/dy) for x in (-50, 50)])
    for section in split(shape, ridge).geoms:
        mid = tuple(section.representative_point().coords[0])
        yield orient(section), min(pair, key=lambda plane: height(plane, mid))


def side(mesh, a, b, za, zb, bottom, lod, entry):
    def draw(f, span):
        top = min(za, zb)
        ops = []
        if span > 2.2 and top > 2.0:
            for j in range(max(1, round(span / 3.8))):
                n = max(1, round(span / 3.8))
                center = span*(j+.5)/n
                if entry and j == 0:
                    ops.append(W(center, 1.02, -.02, 2.08, door=True,
                                 depth=.2, frame=TRIM, head=None))
                    if not lod:
                        bx(f, center-.67, center+.67, .01, .52, -.30, -.06,
                           "#85817a", "concrete")
                        bx(f, center-.74, center+.74, .39, .69, -.48, -.28,
                           "#85817a", "concrete")
                        bx(f, center-.72, center+.72, 0, .58, 2.19, 2.32,
                           TRIM, "wood")
                elif top > 2.18:
                    ops.append(W(center, min(1.58, span/n*.67), .96, 2.06,
                                 bars=(0, 1), depth=.15, frame=TRIM, head=None))
        if bottom < -.22:
            q(f, 0, span, bottom, -.22, 0, "#827d73", "concrete")
        wall(f, span, max(bottom, -.22), top, WALL, ops, lod, slot="clapboard")
        triangle = [(0, 0, top), (span, 0, top)]
        if zb > top + .003:
            triangle.append((span, 0, zb))
        elif za > top + .003:
            triangle.append((0, 0, za))
        if len(triangle) == 3:
            f.poly(triangle, "clapboard", WALL)

        f.poly([(0,-.04,za-.17),(span,-.04,zb-.17),
                (span,-.04,zb),(0,-.04,za)], "wood", TRIM)

    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    r = record["ring"]
    outline = Polygon(r)
    elbow = (2.28, -5.22)
    main = Polygon([r[0], r[3], *r[4:8], elbow, *r[11:]])
    east = Polygon([r[7], *r[8:12], elbow])
    north = Polygon(r[:4])
    regions = [main, east, north]
    for i, (shape, pair) in enumerate(zip(regions, PLANES)):
        for part, plane in roof_planes(shape, pair):
            rim = list(part.exterior.coords[:-1])
            mesh.poly([(*p, height(plane, p)) for p in rim], "roof_asphalt", ROOF[i])
            for a, b in zip(rim, rim[1:] + rim[:1]):
                dx, dy = b[0]-a[0], b[1]-a[1]
                length = math.hypot(dx, dy)
                if length < .02:
                    continue
                x, y = (a[0]+b[0])/2, (a[1]+b[1])/2
                za, zb = height(plane, a), height(plane, b)
                if outline.boundary.distance(Point(x, y)) < .005:
                    entry = i == 0 and -1 < x < 4 and y > 0 and dy > 2.2
                    side(mesh, a, b, za, zb, -.50, lod, entry)
                    continue
                outside = Point(x + .025*dy/length, y - .025*dx/length)
                for j, other in enumerate(regions):
                    if i == j or not other.covers(outside):
                        continue
                    # Close the step where a tall roof meets a lower wing.
                    la, lb = (min(height(p, point) for p in PLANES[j]) for point in (a, b))
                    da, db = za-la, zb-lb
                    if max(da, db) < .004:
                        continue
                    if min(da, db) < 0:
                        t = da/(da-db)
                        cross = (a[0]+t*dx, a[1]+t*dy, za+t*(zb-za))
                        vertices = [cross, (*b, lb), (*b, zb)] if db > 0 else [
                            (*a, la), cross, (*a, za)]
                    else:
                        vertices = [(*a, la), (*b, lb), (*b, zb), (*a, za)]
                    mesh.poly(vertices, "clapboard", WALL)

    # The aerial shows an array on the southwest pitch of the southeast wing.
    panel = PLANES[1][1]
    start = (4.35, -8.52)
    across = (.858, -.514)
    down = (-.514, -.858)
    for row in range(2):
        for column in range(7):
            def corner(s, t):
                x = start[0] + across[0]*s + down[0]*t
                y = start[1] + across[1]*s + down[1]*t
                return x, y, height(panel, (x, y)) + .065

            s, t = column*.97, row*.94
            tiles = [corner(s,t), corner(s,t+.89), corner(s+.92,t+.89), corner(s+.92,t)]
            if all(east.covers(Point(p[:2])) for p in tiles):
                mesh.poly(tiles, "metal_panel", "#353e45")
