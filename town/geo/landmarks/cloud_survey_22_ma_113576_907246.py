"""Comins Road residence. LOOKS UNPROVEN.

MEASURED: elongated paired ridges, shallow west shed, and cross-gable.
FOUND: gray roof and southwest drive in the MassGIS orthophoto.
INFERRED: horizontal siding, service bay and the door and window layout.
"""
import math
import os
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_22_ma_113576_907246'
IDS = ['ma-113576_907246']
ANGLE = 16.51
SIDING = '#b9b4a7'
TRIM = '#dedbd0'
ROOF = '#626469'

# Clipped measured planes in the frame of the long ridge.
PLANES = [
    ((-4.33, -20, .81, -8.05), (.558, 0, 6.07)),
    ((.81, -20, 20, -8.05), (-.552, 0, 6.97)),
    ((-4.33, -8.05, .40, 20), (.525, .008, 6.56)),
    ((.40, -8.05, 20, 20), (-.552, -.008, 6.99)),
    ((-20, -20, -4.33, 1.92), (.35, 0, 6.10)),
    ((-20, 1.92, -4.33, 2.85), (0, .60, 4.03)),
    ((-20, 2.85, -4.33, 20), (0, -.36, 6.81)),
]


def height(plane, p):
    a, b, c = plane
    return a * p[0] + b * p[1] + c


def finish(mesh, a, b, za, zb, lod):
    def facade(frame, length):
        h = min(za, zb) - .04
        entry = a[1] > 10 and b[1] > 10 and length > 3.5
        garage = entry and min(a[0], b[0]) < -5
        cuts = []
        if garage:
            cuts.append(W(length * .53, min(3.0, length - .55), -.01, 2.22,
                          depth=.16, frame=TRIM, glass='#a7a398', head=None, sill=False))
        elif entry and a[0] > 2:
            cuts.append(W(length * .55, .98, .05, 2.15, door=True,
                          depth=.2, leaf='#747b78', frame=TRIM, head=None, sill=False))
        elif length > 3.3:
            for x in ([length * .5] if length < 7 else [length * .25, length * .73]):
                cuts.append(W(x, 1.22, .99, 2.36, bars=(0, 1), depth=.13,
                              frame=TRIM, head=None))
        wall(frame, length, -.56, h, SIDING, cuts, lod, 'clapboard')
        frame.poly([(0, 0, h), (length, 0, h),
                    (length, 0, zb), (0, 0, za)], 'clapboard', SIDING)
        if lod:
            return
        frame.poly([(0, -.044, za - .16), (length, -.044, zb - .16),
                    (length, -.044, zb), (0, -.044, za)], 'paint', TRIM)
        if garage and cuts:
            opening = cuts[0]
            for z in (.35, .74, 1.13, 1.52, 1.91):
                q(frame, opening['x0'] + .06, opening['x1'] - .06,
                  z, z + .028, -.10, '#8b8a83', 'metal_panel')
        elif entry and a[0] > 2:
            x = length * .55
            bx(frame, x - .67, x + .67, 0, .38, -.22, .055,
               '#a4a198', 'concrete', 'b')
            bx(frame, x + .61, x + .77, 0, .16, 1.77, 2.02,
               '#6c6960', 'metal', 'b')
    face(mesh, a, b, facade)


def draw(mesh, record, lod, pieces):
    footprint = Polygon(uv(record['ring'], ANGLE))
    parts = []
    for bounds, plane in PLANES:
        region = footprint.intersection(box(*bounds))
        if region.area < .02:
            continue
        ring = list(orient(region, sign=1).exterior.coords)[:-1]
        mesh.poly([(*p, height(plane, p)) for p in ring], 'roof_asphalt', ROOF)
        parts.append((region, ring, plane))
    for region, ring, plane in parts:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            center = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if footprint.boundary.distance(center) < .004:
                finish(mesh, a, b, height(plane, a), height(plane, b), lod)
                continue
            for other, _, low in parts:
                if other is region:
                    continue
                joint = other.boundary.intersection(region.boundary)
                if joint.geom_type != 'LineString' or joint.length < .01:
                    continue
                c, d = sorted((joint.coords[0], joint.coords[-1]), key=lambda p: math.dist(a, p))
                if any(abs(math.dist(a, p) + math.dist(p, b) - math.dist(a, b)) > .005
                       for p in (c, d)):
                    continue
                dc, dd = height(plane, c) - height(low, c), height(plane, d) - height(low, d)
                if max(dc, dd) < .003:
                    continue
                if min(dc, dd) < 0:
                    t = dc / (dc - dd)
                    p = tuple(x + (y - x) * t for x, y in zip(c, d))
                    c, d = (p, d) if dc < 0 else (c, p)
                wall_points = [(*c, height(low, c)), (*d, height(low, d))]
                for p in (d, c):
                    if height(plane, p) - height(low, p) > .003:
                        wall_points.append((*p, height(plane, p)))
                if len(wall_points) > 2:
                    mesh.poly(wall_points, 'clapboard', SIDING)


draw.angle = ANGLE
build = turned(draw)
