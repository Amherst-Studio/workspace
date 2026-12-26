"""Red-roof garage and office on River Drive, Hadley.

MEASURED: Survey ring and grade, skewed main ridge and low south annex.
FOUND: MassGIS and Esri show the red roof and vehicle apron on the west.
INFERRED: The survey lists auto repair. The current trade name is unverified.
MADE UP: Service bay locations, office openings and trim.
"""
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_10_ma_110653_901930'
IDS = ['ma-110653_901930']
ROOF = '#bc5940'
SIDING = '#b5a28d'
TRIM = '#e0cfb8'
BASE = '#8b8377'
JOIN = -7.5


def section(x, y):
    return x - .085*y


def main_height(x, y):
    u = section(x, y)
    breaks = (-7.0, -4.0, -1.15, 2.7, 7.6, 10.0, 15.0)
    heights = (2.6, 4.18, 8.72, 9.93, 8.85, 5.03, 4.35)
    for a, b, za, zb in zip(breaks, breaks[1:], heights, heights[1:]):
        if u <= b:
            return za+(zb-za)*max(0, (u-a)/(b-a))
    return heights[-1]


def annex_height(x, y):
    return 2.58 + .012*x


def zones(ring):
    join = LineString([(x, JOIN-.099*x) for x in (-40, 40)])
    for zone in split(Polygon(ring), join).geoms:
        p = zone.representative_point()
        if p.y+.099*p.x < JOIN:
            yield zone, annex_height
        else:
            patches = [zone]
            for u in (-7, -4, -1.15, 2.7, 7.6, 10):
                line = LineString([(u+.085*y, y) for y in (-40, 40)])
                patches = [part for patch in patches for part in split(patch, line).geoms]
            for patch in patches:
                yield patch, main_height


def build(record, lod, mesh, pieces):
    ring = record['ring']
    shape = Polygon(ring)
    for patch, height in zones(ring):
        points = list(orient(patch).exterior.coords[:-1])
        mesh.poly([(x, y, height(x, y)) for x, y in points], 'roof_seam', ROOF)
        for a, b in zip(points, points[1:]+points[:1]):
            mid = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
            on_shell = shape.boundary.distance(mid) < .00001
            join_wall = (height == main_height and
                         all(abs(p[1]+.099*p[0]-JOIN) < .00001 for p in (a,b)))
            if not (on_shell or join_wall):
                continue
            za, zb = height(*a), height(*b)
            low = min(za, zb)
            bottom = -.48

            def draw(f, span):
                if join_wall:
                    f.poly([(0, 0, annex_height(*a)-.018),
                            (span, 0, annex_height(*b)-.018),
                            (span, 0, zb), (0, 0, za)], 'metal_panel', SIDING)
                    return
                ops = []
                if on_shell and span > 2 and low > 2.36:
                    if a[1] > b[1] and mid.x < -8 and span > 8:
                        for t in (.28, .71):
                            w = 2.55
                            z = 2.26
                            left, right = t*span-w/2, t*span+w/2
                            q(f, left, right, .08, z, .065, '#757476', 'metal_panel')
                            if not lod:
                                for h in (.54, .99, 1.44, 1.89):
                                    q(f, left, right, h, h+.025, .074,
                                      '#555758', 'metal')
                                for u in (left-.07, right):
                                    bx(f, u, u+.07, .04, .105, .08, z, TRIM, 'metal')
                    elif height == annex_height and span > 4:
                        ops.append(W(span*.54, .96, .12, 2.23, door=True,
                                     frame=TRIM, head=None, depth=.14))
                    elif span > 3.6:
                        ops.append(W(span*.52, 1.14, 1.19, 2.26, bars=(1, 1),
                                     frame=TRIM, head=None, depth=.15))
                if on_shell:
                    q(f, 0, span, bottom, .12, 0, BASE, 'concrete')
                wall(f, span, .12 if on_shell else bottom, low, SIDING,
                     ops, lod, slot='metal_panel')
                cap = [(0, 0, low), (span, 0, low)]
                if zb > low+.002:
                    cap.append((span, 0, zb))
                if za > low+.002:
                    cap.append((0, 0, za))
                if len(cap) > 2:
                    f.poly(cap, 'metal_panel', SIDING)
                f.poly([(0, -.026, za-.13), (span, -.026, zb-.13),
                        (span, -.026, zb), (0, -.026, za)], 'metal', TRIM)
            face(mesh, a, b, draw)
