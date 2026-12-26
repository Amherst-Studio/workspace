"""Hadley office used by The Dowd Agencies.

MEASURED: intersecting gables from the laser scan and the MassGIS aerial.
FOUND: the company's exterior photo shows tan siding, a forward gable,
a recessed glazed entrance and dark framed windows.
INFERRED: secondary entrances face the rear lot.
MADE UP: rear and end wall openings, trim details and hardware.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union
from shapely.geometry import LineString

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import flat, square
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_29_ma_111491_900130'
IDS = ['ma-111491_900130']
ANGLE = 34.5
EAVE = 5.04
SIDING = '#c2be97'
TRIM = '#786854'
SHINGLES = '#554704'
GLASS = '#394746'

# Planes written as heights a*u + b*v + c. The north cross-gable has
# the same ridge all the way to its end, while the entry canopy is lower.
MAIN = ((0, .425, 8.22), (0, -.427, 7.66))
NORTH = ((.422, 0, 6.61), (-.425, 0, 8.16))
SOUTH = ((.47, 0, 7.83), (-.53, 0, 7.70))
PORCH = ((.45, 0, 5.79), (-.48, 0, 6.95))


def height(plane, u, v):
    a, b, c = plane
    return a*u + b*v + c


def winning(u, v):
    planes = [MAIN]
    if v >= 0:
        planes.append(NORTH)
    if v <= -2.0:
        planes.append(SOUTH if v >= -7.75 else PORCH)
    return max((min(pair, key=lambda p: height(p, u, v)) for pair in planes),
               key=lambda p: height(p, u, v))


def seam(p, q):
    a, b, c = (p[i]-q[i] for i in range(3))
    d = math.hypot(a, b)
    if d < .001 or abs(c)/d > 36:
        return None
    u, v = -a*c/(d*d), -b*c/(d*d)
    return LineString([(u-b/d*60, v+a/d*60), (u+b/d*60, v-a/d*60)])


def roof_cuts():
    planes = (*MAIN, *NORTH, *SOUTH, *PORCH)
    cuts = [LineString([(-60, v), (60, v)]) for v in (0, -2, -7.75)]
    cuts.extend(line for i, p in enumerate(planes) for q in planes[i+1:]
                if (line := seam(p, q)) is not None)
    return cuts


def roof(mesh, outline):
    cuts = roof_cuts()
    patches = [outline]
    for line in cuts:
        patches = [part for patch in patches for part in split(patch, line).geoms
                   if part.area > .00002]
    # Merge back the subdivisions that share a plane.
    groups = {}
    for patch in patches:
        p = patch.representative_point()
        groups.setdefault(winning(p.x, p.y), []).append(patch)
    for plane, group in groups.items():
        flat(mesh, unary_union(group).simplify(.004), lambda u, v: height(plane, u, v),
             'roof_asphalt', SHINGLES)



def roof_returns(mesh, outline):
    """Close the short gable rise behind the entrance canopy."""
    for v in (-7.75, -2, 0):
        axis = LineString([(-40, v), (40, v)])
        edges = outline.intersection(axis)
        spans = list(getattr(edges, 'geoms', [edges]))
        for edge in spans:
            if edge.geom_type != 'LineString' or edge.length < .02:
                continue
            us = {p[0] for p in edge.coords}
            for cut in roof_cuts():
                cross = edge.intersection(cut)
                if cross.geom_type == 'Point' and not cross.is_empty:
                    us.add(cross.x)
            us = sorted(us)
            for a, b in zip(us, us[1:]):
                if b-a < .005:
                    continue
                middle = (a+b)/2
                near = winning(middle, v-.0001)
                far = winning(middle, v+.0001)
                za, zb = height(near, a, v), height(near, b, v)
                zc, zd = height(far, a, v), height(far, b, v)
                if max(abs(zc-za), abs(zd-zb)) < .005:
                    continue
                polygon = [(a, v, za), (b, v, zb), (b, v, zd), (a, v, zc)]
                if (zc+zd) < (za+zb):
                    polygon.reverse()
                if abs(za-zc) < .001:
                    polygon.remove((a, v, zc))
                if abs(zb-zd) < .001:
                    polygon.remove((b, v, zd))
                mesh.poly(polygon, 'clapboard', SIDING)


def window(x, width=1.04):
    return W(x, width, 1.48, 2.88, frame=TRIM, glass=GLASS,
             bars=(1, 0), depth=.19, head=None, sill=False)


def draw_wall(mesh, a, b, i, lod):
    def features(f, length):
        windows = []
        if i == 5:
            windows = [window(x) for x in (1.20, 3.05, 6.20, 9.95)]
        elif i == 7:
            windows = [W(length/2, 1.80, .61, 2.71, frame=TRIM, glass=GLASS,
                         bars=(1, 0), depth=.29, head=None, sill=False)]
        elif i == 9:
            windows = [window(x, 1.45) for x in (1.55, 4.8)]
        elif i in (1, 2, 4, 10, 12):
            windows = [window(length*t) for t in (.25, .66)]
        elif i == 13:
            windows = [W(length*.45, 1.12, .02, 2.12, door=True, frame=TRIM,
                         head=None, depth=.26), window(length*.76)]
        top = min(EAVE, *(height(winning(*p), *p) for p in (a, b)))
        wall(f, length, -1.12, top, SIDING, windows, lod, 'clapboard')
        bx(f, 0, length, 0, .07, top-.14, top, TRIM, 'wood', 'b')
        if lod:
            return
        if i == 7:
            bx(f, .46, length-.46, 0, .77, -.07, .19, '#a59a85', 'concrete', 'b')
            bx(f, .64, length-.64, 0, .55, .18, .40, '#a59a85', 'concrete', 'b')
            bx(f, .79, length-.79, 0, .33, .39, .61, '#a59a85', 'concrete', 'b')
            bx(f, length/2-.7, length/2+.7, 0, .07, 3.20, 3.73, '#d9d2ba', 'paint', 'b')
            for center in (length/2-.19, length/2+.19):
                bx(f, center-.11, center+.11, -.28, -.21, 1.64, 1.678, TRIM, 'metal')
        if i in (5, 9, 10, 13):
            for x in (.12, length-.12):
                bx(f, x-.048, x+.048, .02, .11, .15, top-.13, TRIM, 'wood', 'b')
    face(mesh, a, b, features)

    # The roof sections meeting each exterior edge also define the gable wall.
    length = math.dist(a, b)
    z0 = min(EAVE, *(height(winning(*p), *p) for p in (a, b)))
    edge = LineString([a, b])
    offsets = {0., length}
    for cut in roof_cuts():
        cross = edge.intersection(cut)
        if cross.geom_type == 'Point' and not cross.is_empty:
            offsets.add(edge.project(cross))
    offsets = sorted(offsets)
    for lo, hi in zip(offsets, offsets[1:]):
        if hi-lo < .01:
            continue
        middle = edge.interpolate((lo+hi)/2)
        plane = winning(middle.x, middle.y)
        start, end = [(p.x, p.y, max(z0, height(plane, p.x, p.y)))
                      for p in (edge.interpolate(lo), edge.interpolate(hi))]
        low1, low2 = (*start[:2], z0), (*end[:2], z0)
        if end[2] > z0+.002:
            mesh.poly([low1, low2, end], 'clapboard', SIDING)
        if start[2] > z0+.002:
            mesh.poly([low1, end, start], 'clapboard', SIDING)


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], ANGLE))
    outline = orient(Polygon(ring))
    overhang = outline.buffer(.28, join_style=2)
    roof(mesh, overhang)
    roof_returns(mesh, overhang)
    for index, a in enumerate(ring):
        draw_wall(mesh, a, ring[(index+1) % len(ring)], index, lod)
    mesh.box(-7.9, -7.24, -.28, .42, 7.75, 8.31, 'brick', '#a49278')


draw.angle = ANGLE
build = turned(draw)
