"""Cross-gabled residence and northeast solar wing, survey 38.

MEASURED: the scan shows the main cross ridge, rear gable and lower wing.
FOUND: MassGIS aerial shows the curved drive, northeast solar slopes,
    front approach on the southeast, and rear hardstanding.
INFERRED: the northeast wing serves the drive and the low front bay the walk.
MADE UP: fills and colours below the eaves, opening and entrance details.
"""
import math
from pathlib import Path
import sys

from shapely import STRtree, constrained_delaunay_triangles, set_precision
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_38_toa_15227'
IDS = ['toa-15227']
ANGLE = 54
ROOF, WING, PANEL = '#817a6f', '#777970', '#333c41'
SIDING, TRIM, BASE = '#bcb0a1', '#e0dacb', '#928578'
HALL = [(.71,0,10.89),(-.69,0,7.72),(0,.55,10.54),(0,-.34,9.59)]
WEST = [(0,.64,5.20),(0,-.62,9.55)]
WEST_JOINT = [(0,.61,7.36),(0,-.68,9.50),(.42,0,10.93),(-.6,0,5.1)]
REAR = [(.67,0,8.76),(-.73,0,3.3)]
ENTRY = [(.76,0,8.82),(-.65,0,4.45),(0,.66,10.91)]
GARAGE = [(0,.46,6.02),(0,-.44,4.18)]


BOUNDARIES = [(1,0,-2.48),(0,1,-6.79),(1,0,7.84),(0,1,7.63),
              (0,1,.45),(0,1,-5.5),(1,0,5.2)]


def groups(x,y):
    if x > 2.48:
        return [GARAGE]
    if y > 6.79:
        return [REAR]
    if x < -7.84:
        return [WEST]
    if y < -7.63:
        return [ENTRY]
    if -.45 < y < 5.50 and x < -5.2:
        return [HALL,WEST_JOINT]
    return [HALL]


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
    tree = STRtree([p.boundary for p,_ in roofs])
    for index, (section, plane) in enumerate(roofs):
        colour = WING if plane in GARAGE else ROOF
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
                edge = LineString([a,b])
                for j in tree.query(edge):
                    if j == index:
                        continue
                    boundary, other = roofs[j]
                    shared = edge.intersection(boundary.boundary)
                    for line in shared.geoms if hasattr(shared, 'geoms') else [shared]:
                        if line.geom_type != 'LineString' or line.length < .0002:
                            continue
                        ends = list(line.coords)
                        if edge.project(Point(ends[0])) > edge.project(Point(ends[-1])):
                            ends.reverse()
                        for start,end in zip(ends,ends[1:]):
                            roof_join(m,start,end,plane,other)
    for v0,v1,p in [(-5.3,-1.73,GARAGE[0]),(-1.44,1.55,GARAGE[1])]:
        n=8 if not lod else 1
        for k in range(n):
            a,b=6.0+9.25*k/n,6.0+9.25*(k+1)/n-.05
            corners = [(a,v0),(b,v0),(b,v1),(a,v1)]
            panel = [(x,y,z(p,x,y)+.05) for x,y in corners]
            m.poly(panel,'paint',PANEL)
            for start,end in zip(panel,panel[1:]+panel[:1]):
                m.poly([(start[0],start[1],start[2]-.055),
                        (end[0],end[1],end[2]-.055),end,start],'metal',PANEL)
    x,y=-5.51,3.55
    h=z(active(x,y),x,y)
    m.box(x-.34,x+.34,y-.26,y+.26,h-.27,h+.72,'brick','#837064','d')


def wall_profile(a, b):
    """Trace actual plane transitions on an exterior wall, including gables."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(dx, dy)

    def xy(t, inset=0):
        return (a[0]+t*dx-inset*dy/length, a[1]+t*dy+inset*dx/length)

    def crossings(planes, lo, hi):
        for p in planes:
            start, end = z(p,*xy(lo, .00001)), z(p,*xy(hi, .00001))
            if start*end < 0:
                t = lo+(hi-lo)*start/(start-end)
                if lo+1e-7 < t < hi-1e-7:
                    yield t

    domains = sorted({0., 1., *crossings(BOUNDARIES,0.,1.)})
    profile = []
    for lo,hi in zip(domains,domains[1:]):
        variants = list(dict.fromkeys(p for g in groups(*xy((lo+hi)/2,.00001)) for p in g))
        joints = (tuple(a-b for a,b in zip(p,q))
                  for i,p in enumerate(variants) for q in variants[:i])
        marks = sorted({lo,hi,*crossings(joints,lo,hi)})
        for start,end in zip(marks,marks[1:]):
            plane = active(*xy((start+end)/2, .00001))
            if profile and profile[-1][2] == plane:
                profile[-1] = (profile[-1][0],end,plane)
            else:
                profile.append((start,end,plane))
    return [(lo,hi,z(p,*xy(lo))-.12,z(p,*xy(hi))-.12)
            for lo,hi,p in profile]


def draw(m,record,lod,pieces):
    ring=uv(record['ring'],ANGLE)
    roof(m,ring,lod)
    def win(x,w,bottom=1.13):
        return W(x,w,bottom,bottom+1.33,bars=(int(w>1.45),1),frame=TRIM,head=None,depth=.17)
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
                0:[win(2.15,1.28),win(2.15,1.23,3.79)],
                1:[win(1.45,1.17),win(4.45,1.19),win(2.85,1.17,3.76)],
                3:[win(1.56,1.53)],
                5:[win(1.3,1.18)],
                7:[win(2.1,1.6),win(3.96,1.22,3.71)],
                8:[win(1.3,1.24),W(3.41,1.37,.1,2.2,door=True,depth=.22,frame=TRIM),win(5.4,1.20)],
                10:[win(1.02,.95)],
                12:[win(4.0,.92,1.34),win(8.8,.92,1.34)],
                13:[W(1.9,2.61,.03,2.22,door=True,depth=.16,frame=TRIM),
                    W(5.57,2.59,.03,2.22,door=True,depth=.16,frame=TRIM)],
                14:[win(4.1,1.17),win(8.35,1.16)],
                16:[win(1.2,.94)],
                17:[win(2.1,1.62),win(5.1,1.17)],
                18:[win(2.23,1.3),win(5.78,1.78)],
                19:[win(1.83,1.37)],
            }.get(i,[])
            ops=[o for o in ops if o['z1']<cap]
            wall(f,L,-.55,cap,SIDING,ops,lod,'clapboard')
            for s0,s1,h0,h1 in profile:
                f.poly([(s0*L,0,cap),(s1*L,0,cap),
                        (s1*L,0,h1),(s0*L,0,h0)],'clapboard',SIDING)
            if i not in (8, 13):
                q(f,0,L,-.55,-.08,.018,BASE,'concrete')
            if i==8:
                bx(f,2.24,4.59,0,.88,-.23,.10,BASE,'concrete','bd')
                if not lod:
                    for x in (2.46,4.32):
                        bx(f,x-.045,x+.045,.66,.75,.10,2.44,TRIM,'wood')
                    bx(f,2.28,4.49,0,.89,2.44,2.55,TRIM,'wood')
            if not lod and i in (1,8,12,14,18):
                x=L-.19
                bx(f,x-.034,x+.034,0,.07,-.14,top(x/L)-.09,TRIM,'paint')
        face(m,a,b,facade)


draw.angle=ANGLE
build=turned(draw)
