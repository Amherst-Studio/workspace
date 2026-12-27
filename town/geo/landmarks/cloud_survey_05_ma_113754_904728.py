"""Agricultural building along Roosevelt Street in Hadley.

MEASURED: main gable, east annex and south shed heights from the survey.
FOUND: MassGIS 2025 aerial shows the drive to the east and white-sheet
main roof with a cooler annex and a long, narrow tail to the south.
INFERRED: road view from west, service entry from the east loop.
MADE UP: wall materials and openings where the aerial cannot see them.
"""
import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_05_ma_113754_904728'
IDS = ['ma-113754_904728']
ANGLE = math.degrees(math.atan(.016))
WALL = '#b1afa0'
TRIM = '#ddded5'
DOOR = '#7e8178'


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    plan = orient(Polygon(ring))
    # Partition in order of roof height. The main range has a pitched
    # overhang beyond the west end of the surveyed south wall.
    specs = [
        (box(-11, -6.8, -3.52, 20), .637, 0, 11.12, '#d9dbd8'),
        (box(-3.52, -6.8, 2.6, 20), -.641, 0, 6.74, '#d9dbd8'),
        (box(2.6, 4.1, 8, 20), -.555, 0, 6.52, '#d9dbd8'),
        (box(2.6, -6.8, 6.65, .6), -.224, 0, 6.07, '#d9dbd8'),
        (box(6.65, -11.25, 11, .6), -.51, 0, 8.26, '#c1c9cc'),
        (box(4.2, -11.25, 6.65, -6.8), .50, 0, 1.28, '#c1c9cc'),
        (box(2.6, .6, 11, 4.14), 0, -.43, 4.78, '#c1c9cc'),
        (box(-3, -27, 4.35, 5.23), .121, 0, 3.11, '#d8dad7'),
        (box(-12, -27, 12, 20), 0, 0, 3.1, '#d1d4d0'),
    ]
    remaining = plan
    faces = []
    for bounds, u, v, z, color in specs:
        section = remaining.intersection(bounds)
        remaining = remaining.difference(bounds)

        def h(x, y, u=u, v=v, z=z):
            return u*x + v*y + z

        for area in getattr(section, 'geoms', (section,)):
            if area.geom_type != 'Polygon' or area.area < .0003:
                continue
            area = orient(area)
            faces.append((area, h))
            for tri in constrained_delaunay_triangles(area).geoms:
                if tri.area > .0001:
                    m.poly([(*p, h(*p)) for p in list(orient(tri).exterior.coords)[:-1]],
                           'roof_seam', color)

    # A long dark strip is visible on the south shed. The overhead image
    # establishes the finish, but does not distinguish glazing from a patch.
    strip = [(-.52, -14.8), (.62, -14.8), (.62, -6.95), (-.52, -6.95)]
    m.poly([(u, v, 3.128+.121*u) for u, v in strip], 'metal_panel', '#8c8c83')

    # Close the exposed upper walls where annexes join the taller block.
    for high, top in faces:
        for low, bottom in faces:
            if low is high:
                continue
            joint = high.boundary.intersection(low.boundary)
            for line in getattr(joint, 'geoms', (joint,)):
                if line.geom_type != 'LineString' or line.length < .015:
                    continue
                pts = list(line.coords)
                for a, c in zip(pts, pts[1:]):
                    mid = ((a[0]+c[0])/2, (a[1]+c[1])/2)
                    if plan.boundary.distance(Point(mid)) < .008 or top(*mid)-bottom(*mid) < .03:
                        continue
                    dx, dy = c[0]-a[0], c[1]-a[1]
                    norm = math.hypot(dx, dy)
                    if norm < .015:
                        continue
                    if not high.contains(Point(mid[0]-.002*dy/norm, mid[1]+.002*dx/norm)):
                        a, c = c, a
                    za, zc = max(top(*a), bottom(*a)), max(top(*c), bottom(*c))
                    panel = [(*a, bottom(*a)), (*c, bottom(*c))]
                    if zc-bottom(*c) > .002:
                        panel.append((*c, zc))
                    if za-bottom(*a) > .002:
                        panel.append((*a, za))
                    if len(panel) > 2:
                        m.poly(panel, 'metal_panel', WALL)

    entries = {
        0: [(18.7, 1.15, -.04, 2.06)],
        1: [(4.4, 2.5, -.03, 2.38)],
        2: [(6.0, 1.18, -.15, 1.95)],
        3: [(3.2, 3.08, -.38, 2.07)],
        6: [(7.7, 3.15, -.40, 2.12)],
        7: [(2.3, 1.14, -.19, 1.91)],
        10: [(3.8, 1.16, -.06, 2.04)],
        13: [(8.1, 2.8, -.02, 2.27)],
    }
    for i, (a, c) in enumerate(zip(ring, ring[1:]+ring[:1])):
        edge = LineString([a, c])
        length = edge.length
        positions = sorted({edge.project(Point(p)) for area, _ in faces
                            for p in area.exterior.coords if edge.distance(Point(p)) < .004})
        cuts = [0.]
        for pos in positions:
            if pos-cuts[-1] > .018 and length-pos > .018:
                cuts.append(pos)
        cuts.append(length)

        def build_wall(f, L):
            for start, end in zip(cuts, cuts[1:]):
                mid = edge.interpolate((start+end)/2)
                candidates = [h for area, h in faces if area.distance(mid) < .006]
                h = max(candidates, key=lambda h: h(mid.x, mid.y))
                za, zc = [h(*edge.interpolate(t).coords[0]) for t in (start, end)]
                cap = min(za, zc) - .035
                visible_entries = [W(x-start, width, z0, min(z1, cap-.10),
                                     frame=TRIM, glass=DOOR, depth=.13, bars=(0, 0),
                                     head=None, sill=False)
                                   for x, width, z0, z1 in entries.get(i, ())
                                   if x-width/2 > start+.08 and x+width/2 < end-.08]
                part = type(f)()
                wall(part, end-start, -1.0, cap, WALL, visible_entries, lod, 'metal_panel')
                f.add(part, at=(start, 0, 0))
                f.poly([(start, 0, cap), (end, 0, cap), (end, 0, zc), (start, 0, za)],
                       'metal_panel', WALL)
                if not lod:
                    f.poly([(start, -.035, za-.11), (end, -.035, zc-.11),
                            (end, -.035, zc), (start, -.035, za)], 'metal_panel', TRIM)
                    for o in visible_entries:
                        u0, u1 = start+o['x0'], start+o['x1']
                        z0, z1 = o['z0'], o['z1']
                        bx(f, u0-.06, u1+.06, 0, .06, z1, z1+.08, TRIM, 'metal_panel')
                        bx(f, u0, u1, .005, .16, z0-.08, z0, '#9b998b', 'concrete', 'bd')
                        if u1-u0 > 2.0:
                            for j in range(1, 7):
                                z = z0+(z1-z0)*j/7
                                q(f, u0+.10, u1-.10, z, z+.023, -.092, '#97998d', 'metal_panel')
                        else:
                            bx(f, u1-.20, u1-.11, -.09, -.02, z0+1, z0+1.045, TRIM, 'metal')
        face(m, a, c, build_wall)


draw.angle = ANGLE
build = turned(draw)
