"""Stockbridge Street house and connected service wings. Exterior only.

MEASURED: survey footprint, four gable ridges, stepped roof ties and grade.
FOUND: MassGIS 2025 aerial shows the north shingled house, weathered roof
on the narrow link, light ribbed south roofs, and the drive to the east.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: the car court serves the house and the lower wings.
MADE UP: wall finishes, openings, service fixtures and colors not visible
in the aerial. LOOKS UNPROVEN.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_north_amherst_homes_common import O, local, roof, wall
from mesh import Mesh

NAME = "cloud_survey_06_ma_112254_905658"
IDS = ["ma-112254_905658"]
ANGLE = math.degrees(math.atan2(-4.02, -9.06))
PANEL = "#acacaa"
SHINGLE = "#777773"
WEATHERED = "#8b8175"
TRIM = "#ddd6c6"
HOUSE = "#a5ac92"
SHED = "#928a70"


def build(record, lod, m, pieces):
    outline = local(record["ring"], ANGLE)
    # Treat centimetre-scale drift along surveyed straight runs as one edge.
    def align(value, marks):
        return next((mark for mark in marks if abs(value-mark) < .025), value)

    outline = [(align(x, (-12.53, -6.48, -4.46, -2.64, -1.25, 2.446,
                          2.65, 3.43, 4.49, 5.8, 15.91)),
                align(y, (-19.38, -11.94, -11.58, -10.28, -3.04, .49,
                          1.03, 2.77, 8.01, 10.62, 12.0))) for x, y in outline]
    shape = Polygon(outline)
    building = Mesh()
    # Planes over the northern house, joining range, two southern wings,
    # and the narrow low link at the middle of the yard.
    panels = (
        (box(-13, -20, -.329, -11.58), .84, 0, 7.928, SHINGLE, "roof_asphalt"),
        (box(-.329, -20, 4.5, -11.58), -.789, 0, 7.392, SHINGLE, "roof_asphalt"),
        (box(-13, -11.58, .603, .49), .844, 0, 4.986, WEATHERED, "roof_asphalt"),
        (box(.603, -11.58, 4.5, 1.05), -.556, 0, 5.830, WEATHERED, "roof_asphalt"),
        (box(-13, .49, -9.1, 13), .51, 0, 8.5, PANEL, "roof_seam"),
        (box(-9.1, .49, -3.19, 13), .670, 0, 10.423, PANEL, "roof_seam"),
        (box(-3.19, .49, 2.446, 13), -.615, 0, 6.324, PANEL, "roof_seam"),
        (box(5.8, 2.76, 16, 7.53), 0, .623, 1.651, "#b7b8b5", "roof_seam"),
        (box(5.8, 7.53, 16, 11), 0, -.555, 10.521, "#a6a8a5", "roof_seam"),
        (box(-16, -21, 17, 14), 0, .021, 2.63, WEATHERED, "roof_seam"),
    )
    remaining = shape
    surfaces = []
    for region, a, b, c, color, slot in panels:
        cut = remaining.intersection(region)
        remaining = remaining.difference(region)
        for poly in getattr(cut, "geoms", [cut]):
            if poly.geom_type != "Polygon" or poly.area < .002:
                continue
            poly = orient(poly)
            surfaces.append((poly, a, b, c, color, slot))

    def height(x, y):
        p = Point(x, y)
        return max((a*x + b*y + c for poly, a, b, c, _, _ in surfaces
                    if poly.distance(p) < .015), default=2.62)

    eaves = shape.buffer(.34, join_style="mitre").difference(shape)
    for poly, a, b, c, color, slot in surfaces:
        plan = list(poly.exterior.coords)[:-1]
        pts = [(x, y, a*x+b*y+c) for x, y in plan]
        for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]+pts[:1]):
            length = math.dist((x0, y0), (x1, y1))
            if length < .015:
                continue
            nx, ny = (y1-y0)/length, -(x1-x0)/length
            center = Point((x0+x1)/2, (y0+y1)/2)
            if shape.exterior.distance(center) < .008:
                dx, dy = .34*nx, .34*ny
                lip = eaves.intersection(Polygon([(x0, y0), (x0+dx, y0+dy),
                                                  (x1+dx, y1+dy), (x1, y1)]))
                eaves = eaves.difference(lip)
                for edge in getattr(lip, "geoms", [lip]):
                    if edge.geom_type != "Polygon" or edge.area < .002:
                        continue
                    xy = list(edge.exterior.coords)[:-1]
                    fascia = [k for k, (x, y) in enumerate(xy) if shape.exterior.distance(
                        Point((x+xy[(k+1)%len(xy)][0])/2, (y+xy[(k+1)%len(xy)][1])/2))>.24]
                    roof(building, [(x, y, a*x+b*y+c) for x, y in xy],
                         color, fascia, lod, t=.13, trim=TRIM, slot=slot)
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
                        building.poly(band, "clapboard", HOUSE)
        roof(building, pts, color, (), lod, t=.13, trim=TRIM, slot=slot)

    def window(x, z=1.11, width=.9):
        return O(x, width, z, z+1.17, cols=2, rows=1, trim=TRIM)

    def door(x):
        return O(x, .93, .04, 2.14, "door", trim=TRIM, leaf="#666050")

    openings = {
        0: [window(3.1)], 4: [door(3.7), window(6.0)],
        5: [window(2.9), window(7.0), window(5.1, 3.8, .8)],
        6: [window(2.0), door(5.1)], 8: [window(2.6), window(9.4)],
        11: [door(3.4)], 13: [window(2.2), door(6.2)],
        14: [O(4.0, 3.2, -.04, 2.72, "garage", trim=TRIM, leaf="#878779")],
        15: [window(4.1), window(7.1)], 17: [door(4.1), window(10.2)],
        18: [O(5.6, 3.4, -.53, 2.62, "garage", trim=TRIM, leaf="#838377")],
        19: [window(3.0), window(6.4)],
    }
    for i, start in enumerate(outline):
        end = outline[(i+1) % len(outline)]
        length = math.dist(start, end)
        n = math.ceil(length/.30)
        profile = [(length*t, height(start[0]+(end[0]-start[0])*t,
                                     start[1]+(end[1]-start[1])*t)-.125)
                   for t in (j/n for j in range(n+1))]
        house = i in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 20, 21)
        wall(building, start, end, -1.06 if i in (17, 18) else -.46, profile,
             HOUSE if house else SHED, openings.get(i, []), lod,
             "clapboard" if house else "metal_panel", corners=(True, True), trim=TRIM)
    if not lod:
        # Two steps sit under the projecting eave on the drive side.
        building.box(-7.48, -6.48, -16.05, -14.56, -.46, .035,
                     "concrete", "#a8a092")
        building.box(-7.80, -7.48, -16.05, -14.56, -.46, -.115,
                     "concrete", "#a8a092")
        for x, y, z in ((-1.1, -14.8, 5.85), (.5, -5.1, 5.15)):
            building.box(x-.19, x+.19, y-.23, y+.23, z-.21, z+.54,
                         "brick", "#836f63")
            building.box(x-.23, x+.23, y-.27, y+.27, z+.53, z+.61,
                         "concrete", "#888479")
    m.add(building, yaw=math.radians(ANGLE))
