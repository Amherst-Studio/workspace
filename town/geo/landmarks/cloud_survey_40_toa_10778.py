"""Hillside, the Chancellor's House, University of Massachusetts Amherst.

MEASURED: 2015 scan, steep main hips, southeast and north gables, low porch
and east wing, paired chimneys, footprint and ground profile.
FOUND: the 2025 MassGIS aerial and the university's Chancellor's House
photograph series show the house, encircling porch and carriage approach.
INFERRED: restrained pale siding and light trim, following grayscale tones
and visible walls in the aerial. Exact modern sash and doors are uncertain.
MADE UP: porch baluster count, wall lamps, service door and exact trim depths.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import polygonize, unary_union

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh import Mesh
from old_campus_common import W,bx,face,lamp,steps,uv,wall

NAME = 'cloud_survey_40_toa_10778'
IDS = ['toa-10778']
ANGLE = 36.035
WALL = '#cac6b7'
TRIM = '#e5e0d0'
ROOF = '#535451'
GLASS = '#454b48'


def z_at(plane, x, y):
    a,b,c = plane
    return a*x+b*y+c


def roof_regions(footprint):
    # A smaller height wins within each hip, and the higher adjoining mass
    # wins where a cross-gable intersects the main roof.
    volumes = [
        (box(-10.1,-12.65,4.53,3.95),
         [(.863,0,16.037),(-1.033,0,9.32),(0,1.032,19.697),(0,-1.004,10.669)]),
        (box(-10.35,-8.1,-4.8,-3.1),
         [(0,.87,15.38),(0,-.95,6.26),(.86,0,16.3)]),
        (box(-7.6,-5.1,4.56,3.38),
         [(0,.968,12.444),(0,-.89,10.536)]),
        (box(-3.28,2.2,4.9,9.34),
         [(.839,0,9.594),(-.992,0,11.029)]),
        (box(-6.03,-14.11,2.17,-8.3),
         [(1.102,0,12.011),(-.949,0,9.326)]),
        (box(.76,6.37,16.23,14.4),
         [(0,.871,-2.812),(0,-.51,9.253)]),
        (box(-12.45,-13.78,-5.92,3.27),[(0,.009,4.515)]),
        (box(2.12,-8.01,5.67,-3.57),[(-.379,-.011,5.242)]),
        (box(-13,-15,17,15),[(0,0,3.45)]),
    ]
    lines = [footprint.boundary]
    facets = []
    for domain, planes in volumes:
        domain = domain.intersection(footprint)
        if domain.is_empty:
            continue
        lines.append(domain.boundary)
        facets.extend((domain,p) for p in planes)
    for i,(a,p) in enumerate(facets):
        for b,q in facets[i+1:]:
            if a.intersection(b).area < .02:
                continue
            h,k,v = (x-y for x,y in zip(p,q))
            if abs(h)+abs(k)<.001:
                continue
            if abs(h)>abs(k):
                l = LineString([(-(k*y+v)/h,y) for y in (-19,19)])
            else:
                l = LineString([(x,-(h*x+v)/k) for x in (-21,21)])
            if l.intersects(a.intersection(b)):
                lines.append(l)
    sections = {}
    for cell in polygonize(unary_union(lines)):
        p = cell.representative_point()
        if cell.area < .000005 or not footprint.covers(p):
            continue
        x,y = p.x,p.y
        choose = (min(ps,key=lambda q:z_at(q,x,y)) for domain,ps in volumes if domain.covers(p))
        plane = max(choose,key=lambda q:z_at(q,x,y))
        sections.setdefault(plane,[]).append(cell)
    regions = []
    for plane,cells in sections.items():
        joined = unary_union(cells).buffer(0)
        parts = joined.geoms if joined.geom_type=='MultiPolygon' else (joined,)
        regions.extend((part,plane) for part in parts)
    return regions


def sash(x,z,width=.91):
    return W(x,width,z,z+1.47,frame=TRIM,glass=GLASS,depth=.21,
             bars=(0,2),head=None,sill=False)


def porch(f, width, lod):
    z = .47
    bx(f,0,width,0,1.18,z-.17,z,'#847c68','wood')
    steps(f,width*.39,width*.61,z,1.19,.29)
    bx(f,0,width,0,1.24,3.0,3.14,TRIM,'wood')
    if lod:
        return
    for x in (.07,width*.37,width*.63,width-.07):
        bx(f,x-.055,x+.055,1.07,1.18,z,3.0,TRIM,'wood')
    for a,b in ((.12,width*.34),(width*.66,width-.12)):
        bx(f,a,b,1.08,1.15,z+.88,z+.94,TRIM,'wood')
        for i in range(max(2,round((b-a)/.15))):
            x = a+(i+.5)*.15
            if x<b-.03:
                bx(f,x-.018,x+.018,1.09,1.13,z+.05,z+.9,TRIM,'wood')


def elevation(mesh,a,b,z0,z1,lod,entry):
    height = min(z0,z1)
    def draw(f,length):
        opens = []
        if length>2.25:
            count = max(1,round(length/1.9))
            for i in range(count):
                x = (i+.5)*length/count
                if height>2.8 and not (entry and i==count//2):
                    opens.append(sash(x,1.02))
                if height>5.4:
                    opens.append(sash(x,4.02))
        if entry:
            opens.append(W(length/2,1.0,.48,2.58,door=True,leaf='#5a5142',
                           frame=TRIM,glass=GLASS,depth=.24))
            porch(f,length,lod)
            if not lod:
                lamp(f,length/2+.71,2.37)
        wall(f,length,-.67,.41,'#918e85',(),lod,'stone')
        wall(f,length,.41,height,WALL,opens,lod,'clapboard')
        if abs(z0-z1)>.005:
            p = [(0,0,height),(length,0,height)]
            if z1-height>.002:
                p.append((length,0,z1))
            if z0-height>.002:
                p.append((0,0,z0))
            f.poly(p,'clapboard',WALL)
    face(mesh,a,b,draw)


def build(record,lod,mesh,pieces):
    f = Mesh()
    ring = Polygon(uv(record['ring'],ANGLE))
    regions = roof_regions(ring)
    # Noded linear edges also reveal vertical differences at the porch and wing.
    edges = unary_union([r.boundary for r,_ in regions])
    for region,plane in regions:
        p = orient(region.simplify(.0001))
        from shapely import constrained_delaunay_triangles
        for triangle in constrained_delaunay_triangles(p).geoms:
            if triangle.area > .00002:
                f.poly([(x,y,z_at(plane,x,y)) for x,y in list(orient(triangle).exterior.coords)[:-1]],
                       'roof_asphalt',ROOF)
    for edge in edges.geoms:
        for (a,b),(c,d) in zip(edge.coords,list(edge.coords)[1:]):
            length = math.hypot(c-a,d-b)
            if length<.006:
                continue
            x,y = (a+c)*.5,(b+d)*.5
            nx,ny = -(d-b)/length,(c-a)/length
            found = []
            for sign in (1,-1):
                probe = Point(x+sign*.001*nx,y+sign*.001*ny)
                found.append(next((p for r,p in regions if r.covers(probe)),None))
            left,right = found
            if left==right:
                continue
            if left is None or right is not None and z_at(left,x,y)<z_at(right,x,y):
                a,b,c,d = c,d,a,b
                left,right = right,left
            if left is None:
                continue
            z0,z1 = z_at(left,a,b),z_at(left,c,d)
            if right is None:
                entry = length>3.4 and ((abs(b-6.42)<.04 and abs(d-6.42)<.04) or max(a,c)<-12.31)
                elevation(f,(a,b),(c,d),z0,z1,lod,entry)
            else:
                w0,w1 = z_at(right,a,b),z_at(right,c,d)
                if max(z0-w0,z1-w1)<.04:
                    continue
                pts = [(a,b,w0),(c,d,w1)]
                if z1-w1>.003:
                    pts.append((c,d,z1))
                if z0-w0>.003:
                    pts.append((a,b,z0))
                f.poly(pts,'clapboard',WALL)
    points = list(ring.exterior.coords)
    # The drive-end and long garden gables have tall sash above the mid-storey band.
    for edge,centres,z in ((16,(.3,.52,.74),4.15),(21,(.22,.44,.69),4.14)):
        a,b = points[edge:edge+2]

        def gable_wall(w,length):
            for fraction in centres:
                x = length*fraction
                bx(w,x-.5,x+.5,.027,.13,z-.055,z+1.46,TRIM,'wood')
                bx(w,x-.409,x+.409,.13,.14,z+.04,z+1.36,GLASS,'glass')
                if not lod:
                    bx(w,x-.41,x+.41,.141,.17,z+.63,z+.69,TRIM,'wood')
                    bx(w,x-.55,x+.55,.10,.18,z-.075,z-.02,TRIM,'wood')
            if not lod:
                bx(w,.07,length-.07,.032,.088,3.36,3.52,TRIM,'wood')
        face(f,a,b,gable_wall)
    for x,y,bottom,top in ((-2.45,-3.05,12.02,14.65),(.93,2.22,9.8,12.45)):
        f.box(x-.33,x+.33,y-.31,y+.31,bottom,top-.12 if not lod else top,'brick','#785c52','du' if not lod else 'd')
        if not lod:
            f.box(x-.37,x+.37,y-.35,y+.35,top-.12,top,'stone','#9c9081','d')
    mesh.add(f,yaw=math.radians(ANGLE))
