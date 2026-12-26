"""Village Park row at the north court, with a staggered west section.

MEASURED: two ridge alignments, three roof heights and three court projections
from the record, scan and MassGIS 2025 aerial.
FOUND: Village Park mapped boundary, gray roof and pale edge trim in the aerial.
INFERRED: projection entrances face the paved court.
MADE UP: exact cladding, openings and fixtures.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, turned, uv, wall

NAME = 'Village Park north court row'
IDS = ['toa-3520']
ANGLE = -9.0
STEPS = (-5.31, 5.45)
PROFILES = ((4.52, 8.30), (-.25, 8.29), (-.25, 8.93))
SHINGLES = '#87817a'
CLADDING = '#c4beb1'
TRIM = '#e0dcd2'
GLASS = '#38464b'


def roof(v, profile):
    ridge, height = profile
    slope = .655 if v >= ridge else .322
    return height - slope * abs(v - ridge)


def edge(m, start, end, profile, lod):
    u0, v0 = start
    u1, v1 = end
    length = math.dist(start, end)
    h0, h1 = roof(v0, profile), roof(v1, profile)
    wall_top = min(h0, h1)
    entry = v0 > 7.35 and v1 > 7.35 and length > 2 and length < 2.95
    court_bay = abs(v1 - v0) < .2 and v0 > 3.8 and not entry
    rear_bay = abs(v1 - v0) < .25 and v0 < -3.3
    # The survey ground rises roughly 1.4 m eastward along the court.
    grade = -.46 + .030 * (u0 + u1) / 2

    def draw(f, width):
        openings = []
        if entry:
            openings += [W(width / 2, 1.04, grade + .10, grade + 2.20,
                           door=True, depth=.20, frame=TRIM, head=None)]
        if (court_bay or rear_bay) and width > 2.2:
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
        if rear_bay and width > 5 and lod == 0:
            bx(f, .22, .31, .025, .09, grade+.15, h0-.14, '#bbb8af', 'metal')
    face(m, start, end, draw)



def step_cap(m, start, end, left, right):
    """Connect neighboring roof courses with the cap facing the lower course."""
    u, v0 = start
    _, v1 = end
    dl = roof(v0, right) - roof(v0, left)
    dr = roof(v1, right) - roof(v1, left)
    if dl * dr < -1e-7:
        mid = (u, v0 + (v1 - v0) * dl / (dl - dr))
        step_cap(m, start, mid, left, right)
        step_cap(m, mid, end, left, right)
        return
    if abs(dl) + abs(dr) < .005:
        return
    ring = [(u, v0, roof(v0, left)), (u, v1, roof(v1, left)),
            (u, v1, roof(v1, right)), (u, v0, roof(v0, right))]
    if dl + dr < 0:
        ring.reverse()
    points = [a for a, b in zip(ring, ring[1:] + ring[:1]) if math.dist(a, b) > .003]
    if len(points) >= 3:
        m.poly(points, 'clapboard', CLADDING)


def draw(m, b, lod, pieces):
    footprint = orient(Polygon(uv(b['ring'], ANGLE)), 1)
    bands = (-25, -.25, 4.52, 25)
    for index, (west, east, profile) in enumerate(
            zip((-25, *STEPS), (*STEPS, 25), PROFILES)):
        for south, north in zip(bands, bands[1:]):
            part = footprint.intersection(box(west, south, east, north))
            if part.is_empty or part.area < .001:
                continue
            for section in getattr(part, 'geoms', (part,)):
                if section.area < .001:
                    continue
                points = list(orient(section, 1).exterior.coords)
                m.poly([(u, v, roof(v, profile)) for u, v in points[:-1]],
                       'roof_asphalt', SHINGLES)
                for start, end in zip(points, points[1:]):
                    u0, v0 = start
                    u1, v1 = end
                    if math.dist(start, end) < .005:
                        continue
                    midpoint = Point((u0 + u1) / 2, (v0 + v1) / 2)
                    if footprint.boundary.distance(midpoint) < .001:
                        edge(m, start, end, profile, lod)
                    elif index and abs(u0-west) < .001 and abs(u1-west) < .001:
                        step_cap(m, start, end, PROFILES[index - 1], profile)

    for u, v in ((-12, 3.5), (-12, 4.8), (-2.05, -1.0), (-2.05, .3)):
        profile = PROFILES[0 if u < STEPS[0] else 1]
        z = roof(v, profile)
        m.tube((u, v, z - .08), (u, v, z + .20), .075, n=6,
               slot='metal', color='#63615e')


draw.angle = ANGLE
build = turned(draw)
