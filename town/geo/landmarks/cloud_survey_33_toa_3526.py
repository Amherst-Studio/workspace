"""Village Park's three-step apartment row facing the south court.

MEASURED: MassGIS 2025 shows the three continuous shingle runs and the three
south projections. The scan resolves the asymmetric gable and its two steps.
FOUND: the row is inside the mapped Village Park boundary.
INFERRED: the south court is the entrance side. Its pavement reaches the
three projections. The north face has a narrow continuous strip of pavement.
MADE UP: window and door arrangements, precise cladding and thresholds.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, turned, uv, wall

NAME = 'Village Park south court row'
IDS = ['toa-3526']
ANGLE = -9.0
RIDGE = -1.4
STEPS = (-5.2, 5.65)
HEIGHTS = (8.24, 8.86, 9.50)
SHINGLES = '#87817a'
CLADDING = '#c4beb1'
TRIM = '#e0dcd2'
GLASS = '#38464b'


def roof(v, height):
    slope = .349 if v >= RIDGE else .696
    return height - slope * abs(v - RIDGE)


def edge(m, start, end, height, lod):
    u0, v0 = start
    u1, v1 = end
    length = math.dist(start, end)
    h0, h1 = roof(v0, height), roof(v1, height)
    wall_top = min(h0, h1)
    entry = v0 < -8.5 and v1 < -8.5 and length > 2
    south_bay = abs(v1 - v0) < .2 and -6 < v0 < -5
    north_bay = abs(v1 - v0) < .2 and v0 > 6
    # The survey ground rises roughly 1.4 m eastward along the court.
    grade = -.4 + .045 * (u0 + u1) / 2

    def draw(f, width):
        openings = []
        if entry:
            openings += [W(width / 2, 1.04, grade + .10, grade + 2.20,
                           door=True, depth=.20, frame=TRIM, head=None)]
        if (south_bay or north_bay) and width > 2.2:
            centres = [width / 2] if width < 5 else [width * .24, width * .74]
            for x in centres:
                for z in (grade + .88, grade + 3.53):
                    if z + 1.43 < wall_top - .18:
                        openings += [W(x, 1.45, z, z + 1.34, bars=(1, 0),
                                       glass=GLASS, frame=TRIM, depth=.13)]
        foundation = min(-.39, grade + .11)
        wall(f, width, -1.23, foundation, '#aaa49a', (), lod, 'concrete')
        wall(f, width, foundation, wall_top, CLADDING, openings, lod, 'clapboard')
        band = [(0, 0, wall_top), (width, 0, wall_top)]
        if h1 > wall_top + .001:
            band.append((width, 0, h1))
        if h0 > wall_top + .001:
            band.append((0, 0, h0))
        if len(band) > 2:
            f.poly(band, 'wood', CLADDING)
        f.poly([(0, -.022, h0-.17), (width, -.022, h1-.17),
                (width, -.022, h1), (0, -.022, h0)], 'paint', TRIM)
        if entry and lod == 0:
            x = width / 2
            bx(f, x-.73, x+.73, .0, .39, grade-.08, grade+.10, '#a7a59c', 'concrete')
            lamp(f, x+.77, grade+1.97)
            bx(f, x+.31, x+.39, -.18, -.12, grade+1.07, grade+1.12,
               '#726f65', 'metal')
        if north_bay and width > 5 and lod == 0:
            bx(f, .22, .31, .025, .09, grade+.15, h0-.14, '#bbb8af', 'metal')
    face(m, start, end, draw)


def draw(m, b, lod, pieces):
    footprint = orient(Polygon(uv(b['ring'], ANGLE)), 1)
    for west, east, height in zip((-25, *STEPS), (*STEPS, 25), HEIGHTS):
        for south, north in [(-25, RIDGE), (RIDGE, 25)]:
            section = orient(footprint.intersection(box(west, south, east, north)), 1)
            points = list(section.exterior.coords)
            m.poly([(u, v, roof(v, height)) for u, v in points[:-1]],
                   'roof_asphalt', SHINGLES)
            for start, end in zip(points, points[1:]):
                u0, v0 = start
                u1, v1 = end
                if math.dist(start, end) < .005:
                    continue
                midpoint = Point((u0 + u1) / 2, (v0 + v1) / 2)
                if footprint.boundary.distance(midpoint) < .001:
                    edge(m, start, end, height, lod)
                elif abs(u0-u1) < .001 and abs(u0-west) < .001 and west in STEPS:
                    low = HEIGHTS[STEPS.index(west)]
                    m.poly([(u0, v0, roof(v0, low)), (u1, v1, roof(v1, low)),
                            (u1, v1, roof(v1, height)), (u0, v0, roof(v0, height))],
                           'wood', CLADDING)
    # Paired dark vent marks are visible on each north roof run.
    for u, height in zip((-12.0, -2.55, 8.55), HEIGHTS):
        for v in (2.0, 3.25):
            z = roof(v, height)
            m.tube((u, v, z - .08), (u, v, z + .22), .075, n=6,
                   slot='metal', color='#63615e')


draw.angle = ANGLE
build = turned(draw)
