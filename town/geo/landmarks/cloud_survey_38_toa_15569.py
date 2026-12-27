"""Hipped contemporary residence around a southeast terrace, survey 38.

MEASURED: the roofs are under 8.4 m inside the footprint aside from local
    treetop returns. The long west roof meets the northeast and southeast hips.
FOUND: MassGIS aerials show the north drive, V-shaped roof junction
    and the lower walls facing the southeast terrace.
INFERRED: north is the entrance approach and the terrace faces south and east.
MADE UP: exact sash and door positions, siding and small trim details.
"""
import math
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles, set_precision
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_38_toa_15569'
IDS = ['toa-15569']
ANGLE = 6.4
ROOF, WING = '#6e7773', '#8b9186'
SIDING, TRIM, BASE = '#bcb5a5', '#e0ddd0', '#908a80'


def east(u,v,c):
    angle=math.radians(-49.7)
    return u*math.cos(angle)-v*math.sin(angle),u*math.sin(angle)+v*math.cos(angle),c



def square_eaves(planes, center, angle=0):
    """Align a simple mass's pitches to its footprint and retain center heights."""
    angle = math.radians(angle)
    c, s = math.cos(angle), math.sin(angle)
    axes = [(c,s),(-s,c)]
    adjusted = []
    for a,b,h in planes:
        u,v = max(axes, key=lambda axis: abs(a*axis[0]+b*axis[1]))
        slope = a*u+b*v
        x,y = slope*u,slope*v
        adjusted.append((x,y,h+(a-x)*center[0]+(b-y)*center[1]))
    return adjusted


WEST = square_eaves([(0.554, -0.187, 14.06), (0.075, 0.611, 6.871), (-0.032, -0.837, 8.477)], (-12,.6))
CENTER = square_eaves([(0.058, 0.717, 8.052), (-0.066, -0.958, 8.751), (0.48, 0.002, 11.278)], (-1,.6))
DORMER = square_eaves([(0.762, -0.004, 12.017), (-0.839, -0.015, 2.034), (-0.015, -0.412, 8.434)], (-6,3.8))
NORTH = square_eaves([(0.637, -0.739, 3.554), (-0.355, 0.399, 9.927), (-0.784, -0.632, 18.244), (0.343, 0.286, 4.388)], (9,4.6), -49.7)

SOUTH = square_eaves([(0.402, -0.296, 4.865), (-0.481, 0.592, 13.762), (0.573, 0.457, 6.634), (-0.655, -0.263, 10.4)], (7,-5), -49.7)

BAY = square_eaves([(0.836, -0.009, 8.449), (-0.816, -0.002, 7.24), (-0.003, 0.508, 9.209)], (-.6,-4))
BOUNDARIES=[(1,0,8.88),(1,0,3.6),(1,0,-1.12),
            (0,1,-2.12),(0,1,2.4),(1,0,3.27),east(0,1,-6.12),east(1,0,-3.44)]


def groups(x,y):
    ue,ve=uv([(x,y)],-49.7)[0]
    # The angled wings meet at the intersection of their pitches, not a
    # vertical step at the nominal division between the two masses.
    if ue > 3.44 and x > 1.12:
        return [NORTH, SOUTH]
    if ue > 3.44 and ve > 6.12:
        return [NORTH]
    if x<-8.88:
        return [WEST]
    if -8.88<x<-3.6 and y>2.12:
        return [CENTER,DORMER]
    if -3.27 < x < 1.12 and y < -2.4:
        return [CENTER,BAY]
    if ue<3.44 and x>1.12:
        return [CENTER,NORTH]
    return [CENTER]


def z(p,x,y):
    return p[0]*x+p[1]*y+p[2]


def active(x,y):
    return max((min(pp,key=lambda p:z(p,x,y)) for pp in groups(x,y)),key=lambda p:z(p,x,y))


def cut(p):
    a,b,c=p
    if abs(a)>abs(b):
        return LineString([((-c+40*b)/a,-40),((-c-40*b)/a,40)])
    return LineString([(-40,(-c+40*a)/b),(40,(-c-40*a)/b)])


def roof_sections(ring):
    """Separate the fitted planes and dissolve cuts within the same surface."""
    plan = set_precision(Polygon(ring).buffer(.35, join_style='mitre'), .0001)

    def divide(cells, plane):
        return [piece for cell in cells for piece in split(cell, cut(plane)).geoms
                if piece.area > 1e-8]

    cells = [plan]
    for boundary in BOUNDARIES:
        cells = divide(cells, boundary)
    surfaces = {}
    for cell in cells:
        sample = cell.representative_point()
        variants = list(dict.fromkeys(p for group in groups(sample.x, sample.y) for p in group))
        parts = [cell]
        for i, plane in enumerate(variants):
            for other in variants[:i]:
                cross = tuple(a-b for a,b in zip(plane, other))
                if abs(cross[0])+abs(cross[1]) > 1e-8:
                    parts = divide(parts, cross)
        for part in parts:
            p = part.representative_point()
            surfaces.setdefault(active(p.x, p.y), []).append(part)
    roofs = []
    for plane, parts in surfaces.items():
        joined = unary_union([set_precision(p, .0001) for p in parts])
        for poly in joined.geoms if joined.geom_type == 'MultiPolygon' else [joined]:
            if poly.area > 1e-7:
                roofs.append((orient(poly), plane))
    return plan, roofs


def roof_join(m, a, b, upper, lower):
    """Close an exposed roof step and cap the upper edge with fascia."""
    high = [z(upper,*a), z(upper,*b)]
    low = [z(lower,*a), z(lower,*b)]
    gaps = [h-l for h,l in zip(high,low)]
    if max(gaps) < .002:
        return
    cuts = [0., 1.]
    for depth in (0., .13):
        if (gaps[0]-depth)*(gaps[1]-depth) < 0:
            cuts.append((depth-gaps[0])/(gaps[1]-gaps[0]))
    cuts.sort()

    def point(t, height):
        return (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]), height)

    def strip(start,end,lo0,lo1,hi0,hi1,slot,colour):
        left, right = hi0-lo0 > .00001, hi1-lo1 > .00001
        if not (left or right) or (end-start)*math.dist(a,b) < .0001:
            return
        points = [point(start,lo0),point(end,lo1)]
        if right:
            points.append(point(end,hi1))
        if left:
            points.append(point(start,hi0))
        m.poly(points,slot,colour)

    for start,end in zip(cuts,cuts[1:]):
        h0,h1 = [high[0]+t*(high[1]-high[0]) for t in (start,end)]
        l0,l1 = [low[0]+t*(low[1]-low[0]) for t in (start,end)]
        if h0+h1 <= l0+l1:
            continue
        trim0,trim1 = max(l0,h0-.13),max(l1,h1-.13)
        strip(start,end,l0,l1,trim0,trim1,'clapboard',SIDING)
        strip(start,end,trim0,trim1,h0,h1,'paint',TRIM)


def roof(m, ring, lod):
    plan, roofs = roof_sections(ring)
    for section, plane in roofs:
        colour = WING if plane in NORTH or plane in SOUTH else ROOF
        for tri in constrained_delaunay_triangles(section).geoms:
            if tri.area < 1e-8:
                continue
            top = [(x,y,z(plane,x,y)) for x,y in list(orient(tri).exterior.coords)[:3]]
            m.poly(top, 'roof_asphalt', colour)
            m.poly([(x,y,h-.13) for x,y,h in reversed(top)], 'paint', TRIM)

        for ring_boundary in (section.exterior, *section.interiors):
            coords = list(ring_boundary.coords)
            for a,b in zip(coords,coords[1:]):
                if math.dist(a,b) < .0002:
                    continue
                middle = Point((a[0]+b[0])*.5, (a[1]+b[1])*.5)
                if plan.boundary.distance(middle) < .0003:
                    h0, h1 = z(plane,*a), z(plane,*b)
                    m.poly([(*a,h0-.13), (*b,h1-.13), (*b,h1), (*a,h0)], 'paint', TRIM)
                    continue
                # Follow the planes on the lower side of this edge, even
                # when the two polygon outlines round to different vertices.
                for lo,hi,other in plane_profile(a,b,-.001):
                    start = tuple(x+lo*(y-x) for x,y in zip(a,b))
                    end = tuple(x+hi*(y-x) for x,y in zip(a,b))
                    roof_join(m,start,end,plane,other)
    for x,y,w,h in [(-11.7,1.5,.52,.28),(-4.9,-1.5,.63,.42),(7.92,1.61,.42,.19)]:
        base=z(active(x,y),x,y)
        m.box(x-w/2,x+w/2,y-.26,y+.26,base-.25,base+h,'metal_panel','#6b6960','d')


def plane_profile(a, b, inset):
    """Trace actual roof plane transitions on one side of a line."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(dx, dy)

    def xy(t):
        return (a[0]+t*dx-inset*dy/length, a[1]+t*dy+inset*dx/length)

    def crossings(planes, lo, hi):
        for p in planes:
            start, end = z(p,*xy(lo)), z(p,*xy(hi))
            if start*end < 0:
                t = lo+(hi-lo)*start/(start-end)
                if lo+1e-7 < t < hi-1e-7:
                    yield t

    domains = sorted({0., 1., *crossings(BOUNDARIES,0.,1.)})
    profile = []
    for lo,hi in zip(domains,domains[1:]):
        variants = list(dict.fromkeys(p for g in groups(*xy((lo+hi)/2)) for p in g))
        joints = (tuple(a-b for a,b in zip(p,q))
                  for i,p in enumerate(variants) for q in variants[:i])
        marks = sorted({lo,hi,*crossings(joints,lo,hi)})
        for start,end in zip(marks,marks[1:]):
            plane = active(*xy((start+end)/2))
            if profile and profile[-1][2] == plane:
                profile[-1] = (profile[-1][0],end,plane)
            else:
                profile.append((start,end,plane))
    return profile


def wall_profile(a, b):
    def height(p, t):
        x,y = (u+t*(v-u) for u,v in zip(a,b))
        return z(p,x,y)-.12

    return [(lo,hi,height(p,lo),height(p,hi))
            for lo,hi,p in plane_profile(a,b,.00001)]

def draw(m,record,lod,pieces):
    ring=uv(record['ring'],ANGLE)
    roof(m,ring,lod)
    def win(x,width,bottom=1.17):
        return W(x,width,bottom,bottom+1.34,bars=(int(width>1.4),1),head=None,frame=TRIM,depth=.17)
    def door(x,w,bottom=.18):
        return W(x,w,bottom,bottom+2.10,door=True,depth=.20,frame=TRIM)
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            profile = wall_profile(a,b)
            cap = min(min(h0,h1) for _,_,h0,h1 in profile)-.012

            def top(t):
                for lo,hi,h0,h1 in profile:
                    if lo <= t <= hi:
                        return h0+(h1-h0)*(t-lo)/(hi-lo)
                return profile[-1][-1]

            ops={
                0:[win(2.4,1.3),win(6.73,1.52),door(10.06,1.65),
                   win(13.45,2.4),win(18.16,1.42),win(20.5,1.27)],
                2:[win(1.31,1.13)],3:[win(2.1,1.06)],
                4:[win(2.2,1.65),win(4.7,1.51)],
                6:[win(2.05,1.38),door(5.54,1.95),win(7.2,1.22)],
                8:[win(1.05,1.03)],
                10:[win(2.0,1.34),win(4.68,1.68),win(6.35,1.22)],
                11:[win(2.21,1.36),door(5.63,1.93)],
                12:[win(2.13,1.37)],13:[door(3.31,2.0),win(5.85,1.63)],
                14:[win(2.5,1.31),win(5.9,1.29)],15:[win(3.34,1.46)],
            }.get(i,[])
            ops=[o for o in ops if o['z1']<cap]
            wall(f,L,-.68,cap,SIDING,ops,lod,'clapboard')
            for s0,s1,h0,h1 in profile:
                f.poly([(s0*L,0,cap),(s1*L,0,cap),
                        (s1*L,0,h1),(s0*L,0,h0)],'clapboard',SIDING)
            for o in ops:
                if o.get('door'):
                    x=(o['x0']+o['x1'])/2
                    bx(f,o['x0']-.23,o['x1']+.23,0,.81,-.46,o['z0'],BASE,'concrete','bd')
                    if not lod:
                        bx(f,x-.10,x+.10,0,.12,o['z1']+.20,o['z1']+.40,'#4d4c46','metal_panel')
            if not lod and i in (0,3,6,10,13,15):
                x=L-.20
                bx(f,x-.037,x+.037,0,.08,-.36,top(x/L)-.11,TRIM,'paint')
        face(m,a,b,facade)


draw.angle=ANGLE
build=turned(draw)
