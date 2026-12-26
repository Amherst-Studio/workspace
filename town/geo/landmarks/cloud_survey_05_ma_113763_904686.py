"""Three connected agricultural ranges off Roosevelt Street, Hadley.

MEASURED: roof sections and unequal eaves fitted to the supplied laser cut.
FOUND: MassGIS spring 2025 aerial, https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
shows the same three adjoining ranges, bright roof sheets, and a southern
work court with concrete access pads. Roosevelt Street lies to the west.
INFERRED: service frontage faces the court, with access from the east drive.
MADE UP: concealed elevations, sheet cladding and door construction.
"""
import math
import os
import sys
from dataclasses import dataclass

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, q as panel, turned, uv, wall

NAME = 'cloud_survey_05_ma_113763_904686'
IDS = ['ma-113763_904686']
ANGLE = math.degrees(-math.atan(.015))
SHEET = '#c9cbc6'
TRIM = '#dedfd7'
WALL = '#aaa99b'
BASE = '#99988c'
DOOR = '#777b72'


@dataclass(frozen=True)
class Plane:
    area: Polygon
    u: float
    v: float
    z: float

    def height(self, x, y):
        return self.u * x + self.v * y + self.z

    def above(self, other):
        """Part of this face's plan where another roof face hides it."""
        a, b, c = other.u - self.u, other.v - self.v, other.z - self.z
        if abs(a) + abs(b) < 1e-8:
            return other.area if c > 0 else Polygon()
        d = a*a + b*b
        x, y = -a*c/d, -b*c/d
        line = LineString([(x-100*b, y+100*a), (x+100*b, y-100*a)])
        if line.length < 250:
            span = 250 / line.length
            line = LineString([(x-100*span*b, y+100*span*a),
                               (x+100*span*b, y-100*span*a)])
        parts = split(other.area, line).geoms
        for part in parts:
            p = part.representative_point()
            if a*p.x + b*p.y + c > 0:
                return part
        return Polygon()


def roofs(plan):
    """West gable, shallow middle gable, east gable and its west lean-to."""
    definitions = [
        ((-40, -20, -29.06, 20), .688, 0, 6.61 + .688*29.06),
        ((-29.06, -20, -23.95, 20), -.743, 0, 6.61 - .743*29.06),
        ((-29.06, -3.54, 23.93, 1.25), 0, .236, 5.02 - .236*1.25),
        ((-29.06, 1.25, 23.93, 10.1), 0, -.234, 5.02 + .234*1.25),
        ((14.40, -20, 18.35, 11), .21, 0, 4.18 - .21*18.35),
        ((18.35, -20, 23.93, 11), .677, 0, 4.18 - .677*18.35),
        ((23.93, -20, 31, 11), -.672, 0, 7.958 + .672*23.93),
    ]
    return [Plane(plan.intersection(box(*rect)), u, v, z)
            for rect, u, v, z in definitions]


def visible(planes):
    for roof in planes:
        area = roof.area
        for other in planes:
            if other is not roof and area.intersects(other.area):
                area = area.difference(roof.above(other))
        for polygon in getattr(area, 'geoms', (area,)):
            if polygon.geom_type == 'Polygon' and polygon.area > .001:
                yield roof, orient(polygon)


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    plan = orient(Polygon(ring))
    faces = list(visible(roofs(plan)))
    for roof, polygon in faces:
        for tri in constrained_delaunay_triangles(polygon).geoms:
            if tri.area > .0001:
                m.poly([(x, y, roof.height(x, y)) for x, y in list(orient(tri).exterior.coords)[:-1]],
                       'roof_seam', SHEET)

    # Flash the small vertical step where the bridge roof starts above
    # the lower eave of either cross range.
    for upper, high in faces:
        for lower, low in faces:
            if upper is lower:
                continue
            joint = high.boundary.intersection(low.boundary)
            for line in getattr(joint, 'geoms', (joint,)):
                if line.geom_type != 'LineString':
                    continue
                coords = list(line.coords)
                for a, c in zip(coords, coords[1:]):
                    if plan.boundary.distance(Point((a[0]+c[0])/2, (a[1]+c[1])/2)) < .008:
                        continue
                    za, zc = upper.height(*a), upper.height(*c)
                    la, lc = lower.height(*a), lower.height(*c)
                    if min(za-la, zc-lc) < -.002 or max(za-la, zc-lc) < .015:
                        continue
                    dx, dy = c[0]-a[0], c[1]-a[1]
                    length = math.hypot(dx, dy)
                    if length < .015:
                        continue
                    test = Point((a[0]+c[0])/2 - .002*dy/length,
                                 (a[1]+c[1])/2 + .002*dx/length)
                    if not high.contains(test):
                        a, c, za, zc, la, lc = c, a, zc, za, lc, la
                    points = [(*a, la), (*c, lc)]
                    if zc-lc > .002:
                        points.append((*c, zc))
                    if za-la > .002:
                        points.append((*a, za))
                    m.poly(points, 'metal_panel', TRIM)

    # The long south edge and two inside wings enclose the surfaced work yard.
    # Place the broad handling doors on existing pad and drive alignments.
    openings = {
        2: [(13.1, 2.9, .16, 2.37)],
        3: [(4.0, 3.1, -.12, 2.25)],
        4: [(5.1, 2.8, -.19, 2.35)],
        5: [(14.0, 1.15, -.29, 1.81), (20.8, 3.4, -.47, 2.19)],
        6: [(6.5, 2.9, -.80, 1.95)],
        7: [(8.9, 4.25, -.88, 2.26)],
        8: [(18.1, 1.08, -.69, 1.41)],
        9: [(17.7, 1.12, -.40, 1.70)],
    }
    for i, (p, q) in enumerate(zip(ring, ring[1:] + ring[:1])):
        edge = LineString([p, q])
        length = edge.length
        sections = {0., length}
        for _, area in faces:
            for xy in area.exterior.coords:
                pt = Point(xy)
                if edge.distance(pt) < .003:
                    sections.add(round(edge.project(pt), 6))

        def elevation(t):
            point = edge.interpolate(t)
            return max(roof.height(point.x, point.y) for roof, area in faces
                       if area.distance(point) < .006)

        def facade(f, L):
            cuts = [0.]
            cuts.extend(x for x in sorted(sections) if x-cuts[-1] > .02 and length-x > .02)
            cuts.append(length)
            cap = min(elevation(x) for x in cuts) - .045
            ops = [W(x, w, z0, z1) for x, w, z0, z1 in openings.get(i, ())]
            if not lod:
                cursor = 0.
                for o in sorted(ops, key=lambda o: o['x0']):
                    a, c, z0, z1 = (o[key] for key in ('x0', 'x1', 'z0', 'z1'))
                    panel(f, cursor, a, -1.10, cap, 0, WALL, 'metal_panel')
                    panel(f, a, c, -1.10, z0, 0, WALL, 'metal_panel')
                    panel(f, a, c, z1, cap, 0, WALL, 'metal_panel')
                    bx(f, a, c, -.15, -.08, z0, z1, DOOR, 'metal_panel', 'b')
                    for x in (a-.07, c):
                        bx(f, x, x+.07, -.08, .032, z0, z1, TRIM, 'metal_panel', 'b')
                    if c-a > 2:
                        for j in range(1, 8):
                            z = z0 + (z1-z0)*j/8
                            panel(f, a+.06, c-.06, z, z+.025, -.074, BASE, 'metal_panel')
                    else:
                        bx(f, c-.19, c-.10, -.077, -.018, z0+.92, z0+.97, TRIM, 'metal', 'b')
                    cursor = c
                panel(f, cursor, L, -1.10, cap, 0, WALL, 'metal_panel')
            else:
                wall(f, L, -1.10, cap, WALL, ops, lod, 'metal_panel')
            for a, c in zip(cuts, cuts[1:]):
                za, zc = elevation(a), elevation(c)
                f.poly([(a, 0, cap), (c, 0, cap), (c, 0, zc), (a, 0, za)],
                       'metal_panel', WALL)
                if not lod:
                    f.poly([(a, -.035, za-.12), (c, -.035, zc-.12),
                            (c, -.035, zc), (a, -.035, za)], 'metal_panel', TRIM)
            if lod:
                return
            last = 0.
            for o in sorted(ops, key=lambda o: o['x0']):
                if last < o['x0']:
                    panel(f, last, o['x0'], -1.10, .04, .023, BASE, 'concrete')
                last = o['x1']
                bx(f, o['x0']-.09, o['x1']+.09, 0, .055,
                   o['z1'], o['z1']+.10, TRIM, 'metal_panel', 'b')
                bx(f, o['x0'], o['x1'], -.12, .10,
                   o['z0']-.08, o['z0'], BASE, 'concrete', 'b')
            if last < L:
                panel(f, last, L, -1.10, .04, .023, BASE, 'concrete')
            for x in (.09, L-.09):
                if L > .3:
                    bx(f, x-.04, x+.04, 0, .055, .04, elevation(x)-.12,
                       TRIM, 'metal_panel', 'b')
        face(m, p, q, facade)


draw.angle = ANGLE
build = turned(draw)
