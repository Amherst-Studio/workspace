"""Plum Brook Pond headquarters, Kestrel Land Trust (toa-264).

MEASURED: Town outline, timber deck outline and five roof planes from the
lidar. Returns above the roof belong to the canopy seen in the aerial.
FOUND: The Trust identifies the former house as its headquarters. The
MassGIS aerial shows the two angled wings and a path on the northeast.
INFERRED: The path serves the east wing. MADE UP: wall cladding, openings
and deck furniture. See the research note for sources and confidence.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, wall

NAME = "cloud_survey_30_toa_264"
IDS = ["toa-264"]

ROOF = "#655f56"
SIDING = "#a89f8d"
TRIM = "#c7c0ae"
GLASS = "#465456"
PLANES = (
    ((.249, .204, 6.255), (-.266, -.207, 3.336)),
    ((-.106, -.314, 3.490),),
    ((-.105, -.312, 4.643), (.105, .314, 4.321)),
)
JOINS = (
    ((-3.444, -10.2), (2.268, 3.4)),
    ((8.81, -9.5), (9.31, 3.0)),
)


def height(plane, point):
    a, b, c = plane
    return a * point[0] + b * point[1] + c


def ridge(first, second):
    a, b, c = (x - y for x, y in zip(first, second))
    x, y = -a * c / (a*a + b*b), -b * c / (a*a + b*b)
    return LineString([(x - 100*b, y + 100*a), (x + 100*b, y - 100*a)])


def build(b, lod, m, pieces):
    ring = b["ring"]
    footprint = Polygon(ring)
    wings = [footprint]
    for a, c in JOINS:
        dx, dy = c[0] - a[0], c[1] - a[1]
        cutter = LineString([(a[0] - 10*dx, a[1] - 10*dy),
                             (a[0] + 10*dx, a[1] + 10*dy)])
        wings = [p for w in wings for p in split(w, cutter).geoms]
    wings.sort(key=lambda p: p.centroid.x)
    panels = []
    for wing, planes in zip(wings, PLANES):
        shapes = split(wing, ridge(*planes)).geoms if len(planes) == 2 else [wing]
        for poly in shapes:
            marker = poly.representative_point().coords[0]
            plane = min(planes, key=lambda p: height(p, marker))
            points = list(orient(poly).exterior.coords)
            m.poly([(x, y, height(plane, (x, y))) for x, y in points[:-1]], "roof_asphalt", ROOF)
            panels.append((points, plane))

    for pts, plane in panels:
        for a, c in zip(pts, pts[1:]):
            mid = ((a[0]+c[0])/2, (a[1]+c[1])/2)
            edge = Point(mid)
            length = math.dist(a, c)
            if length < .025:
                continue
            za, zc = height(plane, a), height(plane, c)
            if footprint.boundary.distance(edge) < .003:
                index = min(range(len(ring)), key=lambda i: LineString(
                    [ring[i],ring[(i+1) % len(ring)]]).distance(edge))
                def draw(f, span):
                    ceiling = min(za, zc) - .11
                    openings = []
                    if index in (1, 6, 7, 8, 10) and span > 2.6 and ceiling > 3.08:
                        openings = [W(span / 2, 1.05, .90, 3.00, door=True,
                                      glass=GLASS, frame=TRIM, depth=.15)]
                    elif span > 2.55 and ceiling > 2.62:
                        count = max(1, round(span / 3.8))
                        openings = [W(span * (i + .5) / count, min(1.48, span / count - .6),
                                      1.58, 2.57, frame=TRIM, glass=GLASS,
                                      bars=(1, 0), depth=.14) for i in range(count)]
                    wall(f, span, -1.48, ceiling, SIDING, openings, lod, "clapboard")
                    f.poly([(0, 0, ceiling), (span, 0, ceiling),
                            (span, 0, zc), (0, 0, za)], "clapboard", SIDING)
                    if not lod and openings:
                        bx(f, .04, .14, .01, .11, ceiling - 1.05, ceiling - .02,
                           TRIM, "metal", "")
                face(m, a, c, draw)
            else:
                # A ridge needs no vertical face. A genuine change of roof
                # height at a wing joint exposes the higher plane's return.
                segment = LineString([a, c])
                breaks = {0.0, segment.length}
                for border, _ in panels:
                    breaks.update(segment.project(Point(p)) for p in border
                                  if segment.distance(Point(p)) < .001)
                cuts = sorted(breaks)
                for start, stop in zip(cuts, cuts[1:]):
                    if stop - start < .004:
                        continue
                    marker = segment.interpolate((start + stop) / 2)
                    other = next((p for border, p in panels if p != plane
                                  and LineString(border).distance(marker) < .003), None)
                    if other is None or height(plane, marker.coords[0]) <= height(other, marker.coords[0]):
                        continue
                    points = [segment.interpolate(t).coords[0] for t in (start, stop)]
                    low = [height(other, p) for p in points]
                    high = [height(plane, p) for p in points]
                    if max(x-y for x, y in zip(high, low)) > .015:
                        m.poly([(*points[0], min(low[0], high[0])),
                                (*points[1], min(low[1], high[1])),
                                (*points[1], high[1]), (*points[0], high[0])],
                               "clapboard", SIDING)

    deck = b["decks"][0]
    m.poly([(*p, .91) for p in list(orient(Polygon(deck)).exterior.coords)[:-1]],
           "wood", "#928278")
