"""Contemporary Amherst residence. Exterior only.

MEASURED: lidar gables, hipped rear projection, garage cross roof and front shed.
FOUND: south drive, low front roof and warm charcoal shingles in the 2023
MassGIS orthophoto (see the evidence note).
INFERRED: grade-level garage entry on the south face and recessed entry under
the front roof. MADE UP: siding, trim, glazing, door layout and service details.
"""
import sys
from pathlib import Path

from shapely.geometry import LineString, MultiPoint, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, wall

ID = 'ma-119575_899690'
NAME = 'cloud_survey_17_ma_119575_899690'
IDS = [ID]
SEAT = {ID: 0.0}

ROOF = '#70694f'
SIDING = '#a6a399'
TRIM = '#d3cfc2'
FOUNDATION = '#77736b'
METAL = '#666963'
FOOT = -1.26

# Each roof branch is the lower envelope of its planes (u, v, constant).
# At a cross ridge the higher branch wins.
MAIN = (((.51, .026, 11.8), (-.51, -.025, 7.25)),)
CROSS = (((0, .50, 7.69), (0, -.50, 7.69)),)
REAR = (((.50, 0, 6.68), (-.50, 0, 4.63), (0, -.47, 10.56)),)
GARAGE = (
    ((.47, 0, 1.03), (-.48, 0, 10.4), (0, .49, 4.00), (0, -.49, 8.80)),
    ((0, .48, 3.63), (0, -.48, 6.60), (-.44, 0, 10.38)),
)
PORCH = (((0, .22, 5.27),),)


def height(branches, u, v):
    return max(min(a*u + b*v + c for a, b, c in branch) for branch in branches)


def block(mesh, bounds, branches, facades, lod):
    u0, v0, u1, v1 = bounds
    area = box(*bounds)
    planes = list(dict.fromkeys(p for branch in branches for p in branch))
    boundaries = []
    for i, (a, b, c) in enumerate(planes):
        for d, e, g in planes[:i]:
            x, y, z = a-d, b-e, c-g
            if abs(x) + abs(y) < 1e-8:
                continue
            if abs(x) > abs(y):
                boundaries.append(LineString([(-(z+y*t)/x, t) for t in (-40, 40)]))
            else:
                boundaries.append(LineString([(t, -(z+x*t)/y) for t in (-40, 40)]))
    panels = [area]
    for line in boundaries:
        panels = [part for panel in panels for part in split(panel, line).geoms
                  if part.area > 1e-4]
    for panel in panels:
        corners = [(round(x, 5), round(y, 5)) for x, y in panel.exterior.coords]
        clean = MultiPoint(corners).convex_hull.simplify(.0001)
        if clean.area < 1e-4:
            continue
        points = list(orient(clean).exterior.coords)[:-1]
        mesh.poly([(u, v, height(branches, u, v)) for u, v in points],
                  'roof_asphalt', ROOF)

    corners = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for i, p0 in enumerate(corners):
        p1 = corners[(i+1) % 4]
        edge = LineString([p0, p1])
        cuts = {0.0, edge.length}
        for line in boundaries:
            hit = edge.intersection(line)
            if hit.geom_type == 'Point' and not hit.is_empty:
                cuts.add(edge.project(hit))
        points = [edge.interpolate(d).coords[0] for d in sorted(cuts)]
        tops = [height(branches, *p) for p in points]
        cap = min(tops)-.12

        def draw(f, length):
            openings = [o for o in facades[i] if o['z1'] < cap-.06]
            wall(f, length, FOOT, cap, SIDING, openings, lod, 'clapboard')
            for a, b, h0, h1 in zip(points, points[1:], tops, tops[1:]):
                x, y = edge.project(Point(a)), edge.project(Point(b))
                if y-x < .005:
                    continue
                if h1-.12 > cap+.001:
                    f.poly([(x,0,cap),(y,0,cap),(y,0,h1-.12)], 'clapboard', SIDING)
                if h0-.12 > cap+.001:
                    f.poly([(x,0,cap),(y,0,h1-.12),(x,0,h0-.12)], 'clapboard', SIDING)
                f.poly([(x,0,h0-.12),(y,0,h1-.12),(y,0,h1),(x,0,h0)],
                       'paint', TRIM)
            if lod:
                return
            for x in (.13, length-.13):
                bx(f, x-.055, x+.055, .008, .055, -.60, cap, TRIM, 'paint')
            for opening in openings:
                if opening.get('door'):
                    x0, x1, z = opening['x0'], opening['x1'], opening['z0']
                    bx(f, x0-.13, x1+.13, .01, .48, min(-.12, z-.13), z, FOUNDATION, 'concrete')
                    if x1-x0 < 2:
                        x = x1+.24
                        bx(f, x-.06, x+.06, .015, .135, z+1.72, z+1.96, METAL, 'metal')
        face(mesh, p0, p1, draw)


def window(x, z, width=1.08, tall=1.25):
    return W(x, width, z, z+tall, frame=TRIM, depth=.145, bars=(1, 1), head=False)


def entry(x, z, width=1.08):
    return W(x, width, z, z+2.10, door=True, frame=TRIM, depth=.17,
             leaf='#656354', head=False)


def draw(mesh, b, lod, pieces):
    block(mesh, (-10.72,-3.42,1.72,7.62), MAIN, (
        (window(3.45,4.64), window(6.25,4.64,1.55), window(9.5,4.64)),
        (window(2.3,1.05), window(8.3,1.12), window(5.6,3.85)),
        (window(2.3,1.2), window(9.2,1.12), window(8.6,3.85)),
        (window(2.1,-.06), window(2.1,2.55), window(8.4,2.55)),
    ), lod)
    block(mesh, (-13.13,-3.39,-8.2,2.53), CROSS, (
        (window(1.16,.25), window(1.16,2.92)),
        (),
        (window(3.9,.15),),
        (window(1.45,.05), window(4.55,.05),
         window(1.45,2.64), window(4.55,2.64)),
    ), lod)
    block(mesh, (-5.57,7.56,1.48,12.83), REAR, (
        (),
        (window(2.9,1.32),),
        (window(1.7,1.3), window(5.1,1.3), entry(3.46,.35)),
        (window(2.55,1.23,1.52),),
    ), lod)
    block(mesh, (1.69,-.57,15.93,7.63), GARAGE, (
        (window(2.1,.95), W(9.15,2.70,.34,2.6,depth=.16,head=False,sill=False,bars=(0,0)),
         W(12.36,2.70,.34,2.6,depth=.16,head=False,sill=False,bars=(0,0))),
        (window(3.25,1.28,1.55),),
        (window(2.4,1.06), window(7.7,1.07), entry(11.9,.36)),
        (),
    ), lod)
    block(mesh, (-10.77,-5.62,1.57,-3.40), PORCH, (
        (window(2.2,1.07,1.76), entry(6.68,.33), window(9.52,1.04,1.58)),
        (window(1.10,1.16,.86),),
        (),
        (window(1.1,1.13,.88),),
    ), lod)

    # Two sectional doors under the driveway-facing cross roof.
    def garage_doors(f, length):
        for x in (9.15,12.36):
            for edge in (x-1.35, x+1.35):
                bx(f, edge-.035, edge+.035, .005, .055, .34, 2.64, TRIM, 'paint')
            bx(f, x-1.31, x+1.31, .005, .055, 2.59, 2.65, TRIM, 'paint')
            q(f, x-1.25, x+1.25, .36, 2.53, .101 if lod else -.115, '#99968a', 'paint')
            if not lod:
                for z in (.78,1.21,1.64,2.08):
                    q(f, x-1.24, x+1.24, z, z+.024, -.107, '#716e65', 'paint')
    face(mesh, (1.69,-.57), (15.93,-.57), garage_doors)

    if not lod:
        def service(f, length):
            bx(f, 4.12, 4.53, .007, .12, 1.13, 1.59, METAL, 'metal')
            f.tube((4.32,-.08,.10),(4.32,-.08,1.13),.023,.023,6,'metal',METAL)
        face(mesh, (15.93,7.63), (1.69,7.63), service)


draw.angle = 23.57
build = turned(draw)
