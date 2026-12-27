"""Hampshire College Dining Commons.

MEASURED: survey outline and flat roof, with a lower southwest strip, north
sloping clerestory and middle roof housing. Ground heights from the batch profile.
FOUND: MassGIS 2025 aerial shows two roof housings and the west approach.
The college dining page shows tall, dark mullioned glazing from inside.
INFERRED: the dining glazing overlooks the trees to the east.
MADE UP: exterior wall finish, exact bays, door furniture and service openings.
See out/research/toa-420.md for evidence by side.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, wall

NAME = "cloud_survey_30_toa_420"
IDS = ["toa-420"]

BRICK = "#98665a"
TRIM = "#b5afa2"
FRAME = "#373c3b"
GLASS = "#435458"
ROOF = "#c8c7be"
METAL = "#827f73"
WEST_LOWER_EDGE = -3.15


def roof(m, polygon, height, colour=ROOF):
    m.poly([(x, y, height) for x, y in list(orient(polygon).exterior.coords)[:-1]],
           "roof_membrane", colour)


def build(b, lod, m, pieces):
    ring = b["ring"]
    footprint = Polygon(ring)
    lower_corner = box(-30, -25, WEST_LOWER_EDGE, 4.5)
    lower = footprint.intersection(lower_corner)
    upper = footprint.difference(lower_corner)
    roof(m, upper, 5.68)
    service_roof = box(-30, -25, WEST_LOWER_EDGE, -12.4)
    roof(m, lower.difference(service_roof), 4.98)
    roof(m, lower.intersection(service_roof), 4.98, "#55595a")
    # Interior elevation where the west roof steps up to the main membrane.
    for a, c in zip(list(orient(lower, -1).exterior.coords),
                    list(orient(lower, -1).exterior.coords)[1:]):
        if (abs(a[0] - WEST_LOWER_EDGE) < .001 and abs(c[0] - WEST_LOWER_EDGE) < .001
                or abs(a[1] - 4.5) < .001 and abs(c[1] - 4.5) < .001):
            middle = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
            if footprint.boundary.distance(Point(middle)) > .002:
                face(m, a, c, lambda f, length: wall(
                    f, length, 4.98, 5.68, METAL, lod=lod, slot="metal_panel"))

    def facade(index, a, c, high):
        def draw(f, length):
            openings = []
            if index == 1:
                openings = [W(length / 2, 2.85, 2.03, 4.13, door=True,
                              glass=GLASS, frame=FRAME, bars=(1, 0), depth=.27)]
            elif index in (13, 15) and length > 9:
                count = 8 if index == 15 else 4
                openings = [W(length * (i + .5) / count, 2.45, .37, 4.52,
                              glass=GLASS, frame=FRAME, bars=(1, 1), depth=.20)
                            for i in range(count)]
            elif index == 5:
                openings = [W(x, 2.1, 1.62, 3.58, glass=GLASS, frame=FRAME,
                              bars=(1, 0), depth=.18) for x in (3.4, 7, 10.6, 14.2)]
            elif index == 12 and length > 10:
                openings = [W(3.2, 1.02, .12, 2.22, door=True, frame=FRAME,
                              leaf="#686d63", depth=.17),
                            W(length - 3.6, 1.8, -.83, 1.27, door=True,
                              frame=FRAME, leaf="#686d63", depth=.17)]
            elif index in (10, 16, 18) and length > 5:
                openings = [W(length * t, 1.48, 2.68, 4.15, glass=GLASS,
                              frame=FRAME, bars=(1, 0), depth=.18)
                            for t in (.24, .50, .76)]
            colour = BRICK if index % 3 else "#916254"
            wall(f, length, -1.48, high, colour, openings, lod)
            bx(f, .021, length - .023, -.034, .063, high - .25, high + .035,
               TRIM, "concrete", "")
            if index == 1 and not lod:
                mid = length / 2
                bx(f, mid - 1.53, mid + 1.53, -.28, .44, 1.90, 2.015,
                   TRIM, "concrete", "")
                for x in (mid - 1.94, mid + 1.94):
                    bx(f, x - .11, x + .11, -.016, .16, 3.81, 4.08,
                       FRAME, "metal", "")
        face(m, a, c, draw)

    for index, (a, c) in enumerate(zip(ring, ring[1:] + ring[:1])):
        # Split only where a real change in roof level reaches the perimeter.
        t = [0., 1.]
        for axis, cut in ((0, WEST_LOWER_EDGE), (1, 4.5)):
            if (a[axis] - cut) * (c[axis] - cut) < 0:
                t.append((cut - a[axis]) / (c[axis] - a[axis]))
        point = lambda s: tuple(x + s * (y - x) for x, y in zip(a, c))
        intervals = []
        for start, stop in zip(sorted(t), sorted(t)[1:]):
            x, y = point((start + stop) / 2)
            height = 4.98 if x < WEST_LOWER_EDGE and y < 4.5 else 5.68
            if intervals and intervals[-1][2] == height:
                intervals[-1] = (intervals[-1][0], stop, height)
            else:
                intervals.append((start, stop, height))
        for start, stop, height in intervals:
            if math.dist(point(start), point(stop)) > .025:
                facade(index, point(start), point(stop), height)

    m.box(-11.55, -5.04, -1.85, 7.55, 4.92, 8.25, "metal_panel", METAL, "d")
    m.box(-11.63, -4.96, -1.93, 7.63, 8.25, 8.55, "roof_membrane", ROOF, "d")
    m.box(-10.1, -7.3, -6.6, -4.68, 4.95, 5.65, "metal_panel", METAL, "d")
    m.box(-8.43, -7.62, -10.91, -10.08, 4.95, 5.44, "metal", TRIM, "d")
    x0, x1, south, north = -11.46, -5.05, 13.17, 18.44
    base, eave, high = 5.62, 7.28, 10.04
    a, c, d, e = ((x0, south, eave), (x1, south, eave),
                  (x1, north, high), (x0, north, high))
    m.poly([a, c, d, e], "roof_seam", "#a9b9b2")
    for p, q in ((a, c), (c, d), (d, e), (e, a)):
        m.poly([(*p[:2], base), (*q[:2], base), q, p], "metal_panel", METAL)
