"""Pomeroy Village USDA Service Center.

MEASURED: footprint, end gables, crossing gables, west shed and ground profile.
FOUND: east parking walk and central approach, gray roof, west terrace and pale
       end trim in the 2025 MassGIS aerial (see the research note).
INFERRED: the east projection serves as the entrance.
MADE UP: wall openings and service furniture pending ground photography.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

from cloud_common import parts, runs, side
from old_campus_common import W, bays, bx, face, wall

NAME = "Pomeroy Village USDA Service Center"
IDS = ["toa-15322"]
EAVE = 6.60
ROOF = "#727777"
SIDING = "#b5b3a9"
TRIM = "#e0ded1"
GLASS = "#465557"
FOUNDATION = "#85817a"


def height(plane, x, y):
    a, b, c = plane
    return a*x + b*y + c


def higher(first, second):
    """The half plane where the first roof facet is above the second."""
    a, b, c = (x-y for x, y in zip(first, second))
    length = math.hypot(a, b)
    if length < 1e-9:
        return box(-70, -70, 70, 70) if c > 0 else Polygon()
    ux, uy = a/length, b/length
    origin = (-c/length*ux, -c/length*uy)
    return Polygon([
        (origin[0]+u*ux-v*uy, origin[1]+u*uy+v*ux)
        for u, v in ((0, -100), (100, -100), (100, 100), (0, 100))
    ])


def roof_facets(ring):
    footprint = Polygon(ring)
    planes = [(footprint, (0, 0, EAVE))]
    # Main ridge drifts west toward the north end by about two centimetres per metre.
    ridge, drift, rise = -.12, -.022, .63
    for sign in (-1, 1):
        bounds = Polygon([(ridge+drift*y+sign*x, y)
                          for x, y in ((0, -24), (18, -24), (18, 24), (0, 24))])
        planes.append((bounds, (-sign*rise, sign*drift*rise, 10.97+sign*rise*ridge)))
    # The pairs on each wing share ridges. The smaller gables stop at the dormer cheeks.
    cross_gables = [
        (-8.7, .2, -10.05, 10.80, .80), (0, 8.2, -10.75, 10.62, .87),
        (-8.0, .3, 10.35, 10.59, .87), (-.2, 8.5, 10.06, 10.46, .86),
        (-6.1, .2, -17.05, 10.28, .85), (1.2, 5.9, -17.63, 10.13, .72),
        (-6.3, .1, 17.75, 10.32, .86), (1.3, 6.8, 18.2, 9.91, .78),
        (1.25, 8.8, 4.11, 10.45, 1.08), (1, 8.8, -4.1, 10.36, .95),
        (4.8, 8.7, -.12, 7.86, .53),
    ]
    for x0, x1, y, z, slope in cross_gables:
        planes.append((box(x0, y-5.5, x1, y), (0, slope, z-slope*y)))
        planes.append((box(x0, y, x1, y+5.5), (0, -slope, z+slope*y)))
    planes.append((box(-6.80, -5.7, .3, 5.35), (.30, .007, 11.06)))
    zones = []
    for i, (area, plane) in enumerate(planes):
        visible = area.intersection(footprint)
        for j, (other_area, other_plane) in enumerate(planes):
            if i != j and visible.intersects(other_area):
                visible = visible.difference(other_area.intersection(higher(other_plane, plane)))
        zones.extend(dict(poly=orient(poly), plane=plane) for poly in parts(visible))
    return zones


def facade(f, length, compass, main, lod):
    ops = []
    count = max(1, round(length / (2.75 if compass in "EW" else 3.1)))
    if length > 3.1:
        for index, x in enumerate(bays(length, count, .24)):
            for z in (1.13, 3.88):
                if z < 2 and (main or (compass == "W" and length > 17 and abs(x-length*.62) < 1.15)):
                    continue
                width = 1.37 if compass in "EW" else 1.19
                ops.append(W(x, width, z, z+1.52, depth=.15, bars=(1, 1),
                             head=None, frame=TRIM, glass=GLASS))
    elif length > 2.1 and compass == "E":
        ops.append(W(length/2, .85, 3.91, 5.32, depth=.13, head=None, frame=TRIM))
    if main:
        ops.append(W(length/2, 2.25, .055, 2.16, door=True, depth=.26,
                     head=None, sill=False, leaf="#606a67", frame=TRIM, glass=GLASS))
    wall(f, length, -.33, EAVE, SIDING, ops, lod, "clapboard")
    if lod:
        return
    bx(f, .02, length-.02, 0, .05, 6.28, EAVE, TRIM, "wood")
    if length > 1 and not main:
        bx(f, .02, length-.02, 0, .065, -.31, .42, FOUNDATION, "concrete")
    if main:
        bx(f, .45, length-.45, 0, .46, -.13, .055, FOUNDATION, "concrete", "")
        for x in (.36, length-.36):
            bx(f, x-.09, x+.09, 0, .14, 1.93, 2.26, "#4e5350", "metal", "")
    if compass in "EW" and length > 8:
        x = length-.28
        bx(f, x-.038, x+.038, .028, .106, .48, 6.31, TRIM, "metal", "")
    if compass == "W" and length > 17:
        x = length*.62
        bx(f, x-.54, x+.54, .014, .067, .05, 2.15, "#6d6f67", "metal_panel", "")
        bx(f, x-.67, x+.67, 0, .28, -.08, .05, FOUNDATION, "concrete", "")
        bx(f, x+.22, x+.31, .068, .108, 1.04, 1.1, "#9a9991", "metal", "")
    if compass == "S" and length > 8:
        for x in (2.2, 4.75, 7.3, 10.0, 12.55):
            bx(f, x-.35, x+.35, .07, .57, .12, .74, "#9b9c96", "metal_panel", "")
            bx(f, x-.23, x+.23, .57, .586, .29, .64, "#525753", "metal", "")
            bx(f, x-.43, x+.43, 0, .64, -.08, .12, FOUNDATION, "concrete", "")


def build(b, lod, m, pieces):
    ring = list(orient(Polygon(b["ring"])).exterior.coords)[:-1]
    roof = roof_facets(ring)
    for a, c in zip(ring, ring[1:]+ring[:1]):
        compass = side(a, c)
        main = compass == "E" and min(a[1], c[1]) < 0 < max(a[1], c[1])
        face(m, a, c, lambda f, length: facade(f, length, compass, main, lod))
    for zone in roof:
        plane = zone["plane"]
        triangles = constrained_delaunay_triangles(zone["poly"].simplify(.006))
        for triangle in triangles.geoms:
            if triangle.area > 1e-5:
                points = list(orient(triangle).exterior.coords)[:-1]
                m.poly([(x, y, height(plane, x, y)) for x, y in points],
                       "roof_asphalt", ROOF)
    boundary = Polygon(ring).boundary
    edges = []
    for zone in roof:
        points = list(zone["poly"].exterior.coords)
        for a, c in zip(points, points[1:]):
            midpoint = Point((a[0]+c[0])/2, (a[1]+c[1])/2)
            if boundary.distance(midpoint) < .001 and math.dist(a, c) > .004:
                edges.append((zone, None, a, c))
    for zone, adjacent, a, c in runs(roof):
        if adjacent:
            edges.append((zone, adjacent, a, c))
    for zone, adjacent, a, c in edges:
        za, zc = (height(zone["plane"], *p) for p in (a, c))
        wa, wc = ((height(adjacent["plane"], *p) for p in (a, c))
                  if adjacent else (EAVE, EAVE))
        da, dc = za-wa, zc-wc
        if max(da, dc) < .045:
            continue
        if min(da, dc) < 0:
            fraction = da/(da-dc)
            meet = tuple(x+(y-x)*fraction for x, y in zip(a, c))
            z = wa+(wc-wa)*fraction
            if da < 0:
                a, wa, za = meet, z, z
            else:
                c, wc, zc = meet, z, z
        top = []
        if zc-wc > .003:
            top.append((*c, zc))
        if za-wa > .003:
            top.append((*a, za))
        m.poly([(*a, wa), (*c, wc), *top], "clapboard", SIDING)

    # Roof penetrations visible in the orthophoto. Start the collars on the
    # local plane, rather than spanning the air below the ridge.
    for x, y, size, color in (
        (-3.2, -3.9, .84, "#515454"), (-.9, 16.1, .32, TRIM),
        (-4.8, 16.8, .32, TRIM), (-1.4, -14.8, .28, TRIM),
    ):
        nearby = [height(zone["plane"], x, y) for zone in roof
                  if zone["poly"].covers(Point(x, y))]
        if nearby:
            z = max(nearby)
            half = size/2
            m.box(x-half, x+half, y-half, y+half, z-size*.73, z+.15, "metal", color)
