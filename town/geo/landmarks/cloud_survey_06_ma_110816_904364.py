"""Low gabled building at the River Drive and Ferry Road approach, North Hadley.

MEASURED: coupled lateral gables and four projecting roofs, fitted from
the footprint and scan. The assessor record dates this building to 1992.
FOUND: MassGIS's 2025 orthophoto shows pale roof planes, a looping walk
and an entrance spur off the paved east court.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: approach is from the east court; the record gives charitable use
without a verified institution name.
MADE UP: siding, windows, entrance assembly and fixtures. LOOKS UNPROVEN.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_north_amherst_homes_common import O, local, roof, wall
from mesh import Mesh

NAME = "cloud_survey_06_ma_110816_904364"
IDS = ["ma-110816_904364"]
ANGLE = math.degrees(math.atan2(-6.66, -6.37))
ROOF = "#a9aaa4"
TRIM = "#e5dfd1"
WALL = "#dfd2ae"


def above(a, b, c):
    length = math.hypot(a, b)
    nx, ny = a/length, b/length
    x, y = -nx*c/length, -ny*c/length
    return Polygon([(x-ny*s+nx*t, y+nx*s+ny*t)
                    for s, t in ((-80, 0), (80, 0), (80, 160), (-80, 160))])


def build(record, lod, m, pieces):
    east = (-17.4, -12.72, -12.20, -10.27, -2.99, -1.73, .67,
            1.39, 1.61, 8.25, 10.34, 12.04, 15.77)
    north = (-16.58, -11.98, -7.36, -2.89, -.84, 1.07, 4.61, 10.63,
             12.33, 13.61, 18.215)
    boundary = [(min(east, key=lambda q: abs(x-q)), min(north, key=lambda q: abs(y-q)))
                for x, y in local(record["ring"], ANGLE)]
    plan = Polygon(boundary)
    building = Mesh()
    planes = []

    def gable(xmin, xmax, ymin, ymax, axis, ridge, top, lo, hi):
        """Place two meeting roof planes. Axis is the cross-ridge coordinate."""
        if axis == 0:
            planes.extend(((box(xmin, ymin, ridge, ymax), lo, 0, top-lo*ridge),
                           (box(ridge, ymin, xmax, ymax), -hi, 0, top+hi*ridge)))
        else:
            planes.extend(((box(xmin, ymin, xmax, ridge), 0, lo, top-lo*ridge),
                           (box(xmin, ridge, xmax, ymax), 0, -hi, top+hi*ridge)))

    gable(-18, 1.41, -12.0, .8, 1, -6.139, 6.334, .669, .551)
    gable(-12.23, -2.97, -16.6, -7.2, 0, -6.949, 5.675, .668, .641)
    gable(-18, -9.2, -7.0, 1.08, 0, -13.509, 5.124, .782, .455)
    gable(-10.3, 8.25, -5.0, 1.07, 0, -7.209, 4.501, .535, .465)
    gable(-1.75, 15.8, -.86, 13.63, 0, 8.92, 6.009, .282, 1.13)
    gable(1.59, 10.36, 9.8, 18.23, 0, 6.481, 5.913, .819, .673)
    gable(7.0, 15.8, 4.60, 13.63, 1, 9.313, 5.7, .688, .643)
    gable(-1.75, 5.4, -7.37, 10.64, 1, 2.5, 3.985, .09, .562)
    planes.append((box(-19, -18, 17, 20), 0, 0, 2.85))
    surfaces = []
    for region, a, b, c in planes:
        cut = plan.intersection(region)
        for other, aa, bb, cc in planes:
            if (a, b, c) == (aa, bb, cc):
                continue
            if (a, b) == (aa, bb):
                if cc > c:
                    cut = cut.difference(other)
            else:
                cut = cut.difference(other.intersection(above(aa-a, bb-b, cc-c)))
        for p in getattr(cut, "geoms", [cut]):
            if p.geom_type == "Polygon" and p.area > .002:
                surfaces.append((orient(p), a, b, c))

    def height(x, y):
        point = Point(x, y)
        return max((a*x+b*y+c for p, a, b, c in surfaces if p.distance(point)<.012),
                   default=2.85)

    eaves = plan.buffer(.34, join_style="mitre").difference(plan)
    for p, a, b, c in surfaces:
        pts = [(x, y, a*x+b*y+c) for x, y in list(p.exterior.coords)[:-1]]
        for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]+pts[:1]):
            length = math.dist((x0, y0), (x1, y1))
            if length < .015:
                continue
            nx, ny = (y1-y0)/length, -(x1-x0)/length
            center = Point((x0+x1)/2, (y0+y1)/2)
            if plan.exterior.distance(center) < .008:
                dx, dy = .34*nx, .34*ny
                lip = eaves.intersection(Polygon([(x0, y0), (x0+dx, y0+dy),
                                                  (x1+dx, y1+dy), (x1, y1)]))
                eaves = eaves.difference(lip)
                for edge in getattr(lip, "geoms", [lip]):
                    if edge.geom_type != "Polygon" or edge.area < .002:
                        continue
                    xy = list(edge.exterior.coords)[:-1]
                    fascia = [k for k, (x, y) in enumerate(xy) if plan.exterior.distance(
                        Point((x+xy[(k+1)%len(xy)][0])/2, (y+xy[(k+1)%len(xy)][1])/2))>.24]
                    roof(building, [(x, y, a*x+b*y+c) for x, y in xy],
                         ROOF, fascia, lod, t=.13, trim=TRIM, slot="roof_asphalt")
                continue
            # Close height changes between adjacent roof volumes. Sample the
            # lower plane away from the dividing line, with the face just
            # inside this volume so it cannot duplicate an exterior wall.
            n = math.ceil(length/.39)
            for j in range(n):
                section = []
                for f in (j/n, (j+1)/n):
                    x, y, z = x0+(x1-x0)*f, y0+(y1-y0)*f, z0+(z1-z0)*f
                    lower = height(x+.047*nx, y+.047*ny)-.15
                    xf, yf = x-.011*nx, y-.011*ny
                    section.append(((xf, yf, min(z-.13, lower)), (xf, yf, z-.13)))
                (low0, high0), (low1, high1) = section
                if max(high0[2]-low0[2], high1[2]-low1[2]) > .14:
                    band = [low0, low1, high1, high0]
                    band = [p for j,p in enumerate(band) if math.dist(p,band[j-1])>.001]
                    if len(band) >= 3:
                        building.poly(band, "clapboard", WALL)
        roof(building, pts, ROOF, (), lod, t=.13, trim=TRIM, slot="roof_asphalt")

    def win(x, width=1.12):
        return O(x, width, 1.04, 2.36, cols=2, rows=1, trim=TRIM)

    def door(x, width=.94):
        return O(x, width, .14, 2.24, "door", trim=TRIM, leaf="#686963",
                 side=.25 if width>1.4 else 0)

    openings = {
        1: [win(2.6), win(6.6)], 3: [win(2.3)], 4: [door(2.3)],
        5: [win(1.8), win(5.0)], 6: [win(2.4), win(4.7)],
        8: [win(3.4)], 9: [win(1.8)], 10: [win(2.5), win(6.0)],
        11: [win(2.5)], 12: [win(2.3)], 13: [win(2.5), win(6.1)],
        14: [win(1.8)], 17: [win(1.2)], 18: [win(2.3), door(6.2)],
        19: [win(2.0), door(5.25, 1.56), win(7.2)],
        21: [win(1.2)], 23: [win(2.1)], 24: [win(2.4), win(6.3)], 25: [win(2.2)],
    }
    for i, start in enumerate(boundary):
        end = boundary[(i+1) % len(boundary)]
        length = math.dist(start, end)
        n = math.ceil(length/.34)
        tops = [(length*t, height(start[0]+(end[0]-start[0])*t,
                                  start[1]+(end[1]-start[1])*t)-.13)
                for t in (j/n for j in range(n+1))]
        wall(building, start, end, -.46, tops, WALL, openings.get(i, ()), lod,
             "clapboard", corners=(True, True), trim=TRIM)
    if not lod:
        building.box(-7.98, -6.04, 1.07, 1.78, -.16, .125, "concrete", "#9e9d94")
        building.box(-7.98, -6.04, 1.78, 2.12, -.16, .052, "concrete", "#9e9d94")
    m.add(building, yaw=math.radians(ANGLE))
