"""Comins Road yard building, Hadley.

MEASURED: ring and terrain from the survey; five roof planes from lidar.
FOUND: MassGIS orthos2023 shows a blue-gray main roof, light lower roofing,
and a paved yard on the east. The building use and operator are unconfirmed.
INFERRED: sheet-metal cladding and a service entrance from the yard layout.
MADE UP: openings, wall and trim colors, hardware and utility details.
"""
import math
import os
import sys

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_22_ma_113736_907220'
IDS = ['ma-113736_907220']
ANGLE = 3.32
BLUE = '#647b91'
LOW = '#a8b1b5'
DARK = '#4f5863'
WALL = '#93999a'
TRIM = '#656f74'
CONCRETE = '#97928a'

# Each entry is a clip rectangle, fitted height plane, and aerial roof color.
PANELS = [
    ((-25, -25, -.85, -6.23), (-.007, .662, 11.164), BLUE),
    ((-25, -6.23, -.85, 6.58), (.005, -.241, 5.539), BLUE),
    ((-25, 6.58, -.85, 25), (.005, -.241, 5.539), '#a0a6a2'),
    ((-.85, -25, 25, -5.24), (-.009, .184, 5.778), LOW),
    ((-.85, 4.35, 25, 25), (.005, -.241, 5.539), LOW),
    ((-.85, -5.24, 1.42, 4.35), (.005, -.241, 5.539), LOW),
    ((1.42, -5.24, 6.18, 4.35), (.672, .020, 4.108), DARK),
    ((6.18, -5.24, 25, 4.35), (-.616, .020, 12.068), DARK),
]


def height(plane, point):
    a, b, c = plane
    u, v = point
    return a * u + b * v + c


def exterior(mesh, start, end, z_start, z_end, lod, entrance):
    def facade(frame, length):
        knee = min(z_start, z_end) - .04
        color = WALL if start[0] < 0 else '#a3a5a0'
        openings = []
        if entrance == 'service':
            openings.append(W(length * .53, 1.06, -.16, 1.94,
                              door=True, frame=TRIM, leaf='#828b8d',
                              sill=False, head=None, depth=.14))
        if entrance == 'yard':
            openings.append(W(length * .57, 1.05, -.36, 1.74,
                              door=True, frame=TRIM, leaf='#828b8d',
                              sill=False, head=None, depth=.14))
        if entrance == 'loading':
            openings.append(W(length * .52, 3.3, .05, 3.12,
                              frame=TRIM, glass='#727c80',
                              sill=False, head=None, depth=.16))
        wall(frame, length, -.52, knee, color, openings, lod, 'metal_panel')
        frame.poly([(0, 0, knee), (length, 0, knee),
                    (length, 0, z_end), (0, 0, z_start)], 'metal_panel', color)
        frame.poly([(0, -.026, z_start - .14), (length, -.026, z_end - .14),
                    (length, -.026, z_end), (0, -.026, z_start)], 'metal', TRIM)
        if lod:
            return
        cuts = [(o['x0'], o['x1']) for o in openings]
        for i in range(1, math.ceil(length / .6)):
            x = .6 * i
            if x > length - .1 or any(a - .05 < x < b + .05 for a, b in cuts):
                continue
            z = z_start + (z_end - z_start) * x / length
            bx(frame, x - .014, x + .014, 0, .018, .36, z - .18,
               '#848e92', 'metal_panel', 'b')
        cursor = 0
        for a, b in cuts + [(length, length)]:
            if a - cursor > .05:
                bx(frame, cursor, a, 0, .035, -.50, .34, CONCRETE, 'concrete', 'b')
            cursor = b
        if entrance == 'loading':
            center = length * .52
            for i in range(1, 12):
                z = .1 + i * .24
                q(frame, center - 1.59, center + 1.59, z, z + .025,
                  -.11, '#566166', 'metal_panel')
            for x in (center - 1.93, center + 1.93):
                bx(frame, x - .075, x + .075, .12, .26, .02, .98,
                   '#9b853a', 'metal', 'b')
        elif entrance:
            center = length * (.57 if entrance == 'yard' else .53)
            bx(frame, center - .20, center + .20, 0, .14, 2.16, 2.32,
               '#5a5f5d', 'metal', 'b')

    face(mesh, start, end, facade)


def draw(mesh, record, lod, pieces):
    footprint = Polygon(uv(record['ring'], ANGLE))
    patches = []
    for bounds, plane, color in PANELS:
        section = footprint.intersection(box(*bounds))
        if section.area < .01:
            continue
        ring = list(orient(section, sign=1).exterior.coords)[:-1]
        mesh.poly([(*p, height(plane, p)) for p in ring], 'roof_seam', color)
        patches.append((section, ring, plane))

    for section, ring, plane in patches:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            midpoint = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            z_a, z_b = height(plane, a), height(plane, b)
            if footprint.boundary.distance(Point(midpoint)) < .005:
                entry = None
                if midpoint[1] < -10 and math.dist(a, b) > 10:
                    entry = 'loading' if midpoint[0] < 0 else 'service'
                if midpoint[1] > 10 and midpoint[0] > 0 and math.dist(a, b) > 8:
                    entry = 'service'
                if midpoint[0] > 16 and math.dist(a, b) > 6:
                    entry = 'yard'
                exterior(mesh, a, b, z_a, z_b, lod, entry)
                continue
            # Intersect each edge with its actual neighbour. Long roof edges
            # can border multiple planes, and a step can reverse at a valley.
            edge = LineString([a, b])
            for other, _, lower in patches:
                if other is section:
                    continue
                shared = edge.intersection(other.boundary)
                if shared.geom_type != 'LineString' or shared.length < .005:
                    continue
                ends = sorted((shared.coords[0], shared.coords[-1]), key=lambda p: math.dist(a, p))
                start, end = ends
                d_start = height(plane, start) - height(lower, start)
                d_end = height(plane, end) - height(lower, end)
                if max(d_start, d_end) < .004:
                    continue
                if min(d_start, d_end) < 0:
                    ratio = d_start / (d_start - d_end)
                    crossing = tuple(x + ratio * (y - x) for x, y in zip(start, end))
                    if d_start < 0:
                        start = crossing
                    else:
                        end = crossing
                polygon = [(*start, height(lower, start)), (*end, height(lower, end))]
                if height(plane, end) - height(lower, end) > .002:
                    polygon.append((*end, height(plane, end)))
                if height(plane, start) - height(lower, start) > .002:
                    polygon.append((*start, height(plane, start)))
                if len(polygon) > 2:
                    mesh.poly(polygon, 'metal_panel', WALL)



draw.angle = ANGLE
build = turned(draw)
