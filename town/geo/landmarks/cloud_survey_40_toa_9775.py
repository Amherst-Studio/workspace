"""North Whitney Street residence, south site (looks unproven).

MEASURED: footprint and grade, shallow front hip, two rear gables, low roof
bands, front bay and south-side deck positions.
FOUND: 2023 and 2025 MassGIS images show the same standing roof layout,
pale main roof and raised south timber decks. State record AMH.401 is nearby.
INFERRED: late nineteenth-century clapboard, tall sash, low east entry and
dark storm door. No verified street-level image.
MADE UP: window spacing, paint, door details and utility fixtures.
"""
import math
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mesh import Mesh
from old_campus_common import W, bx, face, lamp, steps, uv, wall

NAME = 'cloud_survey_40_toa_9775'
IDS = ['toa-9775']
ANGLE = -5.697
SIDING = '#cfc9b8'
TRIM = '#e4dfd1'
GLASS = '#404541'
STONE = '#989083'
WOOD = '#897362'
MAIN = '#c2c4c1'
MIDDLE = '#b8bcb8'
REAR = '#787877'
LOW = '#626b69'


def elevation(plane, x, y):
    a, b, c = plane
    return a*x+b*y+c


def roof_zones(ring):
    """Separate roof volumes read from the photos and sectioned scan."""
    def bounds(west,east,south,north):
        return box(west,south,east,north)

    zones = [
        (bounds(-20,-11,-3.0,5.1), ((0,.51,6.05),(0,-.52,7.0)), REAR),
        (bounds(-11,3.03,-3.51,5.1).difference(bounds(-4.45,2.69,3.03,5.2)),
         ((0,.405,7.82),(0,-.248,7.62)), MIDDLE),
        (bounds(3.03,14.2,-5.15,5.12).difference(bounds(11.54,14.3,-5.29,-4.24)), ((.225,0,6.99),(-.19,0,10.43),
         (0,.092,8.24),(0,-.094,8.15)), MAIN),
        (bounds(12.35,16,-10,4.30), ((-.20,.005,6.95),), MAIN),
        (bounds(-4.45,3.03,2.69,5.4), ((0,-.10,4.42),), LOW),
        (bounds(-5.40,3.03,-6.5,-3.51), ((.01,.11,4.50),), LOW),
        (bounds(3.03,11.6,-6.45,-5.15), ((0,.65,11.0),), MAIN),
        (bounds(11.60,14.25,-7.60,-3.85), ((0,.29,5.56),), MAIN),
        (bounds(-20,17,-10,6), ((0,0,3.79),), LOW),
    ]
    remaining = ring
    for domain, planes, color in zones:
        patch = remaining.intersection(domain)
        remaining = remaining.difference(domain)
        if patch.area < .00001:
            continue
        for plane in planes:
            region = patch
            for competitor in planes:
                if competitor == plane:
                    continue
                a,b,c = (i-j for i,j in zip(plane,competitor))
                norm = math.hypot(a,b)
                if norm < .00001:
                    if c > 0:
                        region = Polygon()
                    continue
                nx,ny = a/norm,b/norm
                x,y = -c/norm*nx,-c/norm*ny
                left = (x-100*ny,y+100*nx)
                right = (x+100*ny,y-100*nx)
                low = Polygon([left,right,(right[0]-100*nx,right[1]-100*ny),
                                     (left[0]-100*nx,left[1]-100*ny)])
                region = region.intersection(low)
            for part in getattr(region,'geoms',(region,)):
                if part.area > .00001:
                    yield part,plane,color


def front_entry(w,x,z,lod):
    bx(w,x-.79,x+.79,0,.85,z-.13,z,STONE,'stone','b')
    if not lod:
        steps(w,x-.76,x+.76,z,.86,.28)
        lamp(w,x+.66,z+1.78)


def facade(mesh,a,b,h0,h1,side,lod):
    minimum = min(h0,h1)
    def draw(w,L):
        openings = []
        entry = side and L>3.02
        width = .86 if L<4.5 else .99
        if L>1.46:
            count = min(5,max(1,round(L/2.05)))
            for j in range(count):
                x = L*(j+.5)/count
                if not (entry and j==count//2):
                    openings.append(W(x,width,.96,2.26,bars=(0,1),depth=.16,
                                      frame=TRIM,glass=GLASS,head=None,sill=not lod))
                if minimum>4.75:
                    openings.append(W(x,width,3.42,4.67,bars=(0,1),depth=.15,
                                      frame=TRIM,glass=GLASS,head=None,sill=not lod))
            if entry:
                x = L*(count//2+.5)/count
                openings.append(W(x,.94,.34,2.44,door=True,depth=.20,frame=TRIM,
                                  leaf='#5c5348',glass=GLASS))
                front_entry(w,x,.34,lod)
        wall(w,L,-1.13,.30,STONE,(),lod,'stone')
        wall(w,L,.30,minimum,SIDING,openings,lod,'clapboard')
        top = [(0,0,minimum),(L,0,minimum)]
        if h1-minimum>.003:
            top.append((L,0,h1))
        if h0-minimum>.003:
            top.append((0,0,h0))
        if len(top)>2:
            w.poly(top,'clapboard',SIDING)
        if not lod and L>.18:
            bx(w,.035,.10,0,.03,.31,minimum,TRIM,'wood','b')
    face(mesh,a,b,draw)


def shell(mesh,regions,lod):
    segments = unary_union([shape.boundary for shape,_,_ in regions])
    for region,plane,color in regions:
        triangles = constrained_delaunay_triangles(region.simplify(.00007)).geoms
        for tri in triangles:
            if tri.area>.00001:
                pts = [(x,y,elevation(plane,x,y)) for x,y in list(orient(tri).exterior.coords)[:-1]]
                mesh.poly(pts,'roof_asphalt',color)
    for line in getattr(segments,'geoms',(segments,)):
        for a,b in zip(line.coords,list(line.coords)[1:]):
            length = math.dist(a,b)
            if length<.008:
                continue
            x,y = (a[0]+b[0])*.5,(a[1]+b[1])*.5
            nx,ny = -(b[1]-a[1])/length,(b[0]-a[0])/length
            choices = []
            for sign in (1,-1):
                probe = Point(x+sign*.001*nx,y+sign*.001*ny)
                choices.append(next((p for d,p,_ in regions if d.covers(probe)),None))
            up,down = choices
            if up==down:
                continue
            if up is None or down is not None and elevation(up,x,y)<elevation(down,x,y):
                a,b = b,a
                up,down = down,up
            if up is None:
                continue
            h0,h1 = elevation(up,*a),elevation(up,*b)
            if down is None:
                # The east side faces North Whitney. South side deck also receives an entry.
                front = (x > 14.8 and b[1]-a[1]>.2) or (-6<x<.7 and y<-3.49 and b[0]>a[0])
                facade(mesh,a,b,h0,h1,front,lod)
                continue
            d0,d1 = elevation(down,*a),elevation(down,*b)
            if max(h0-d0,h1-d1)<.035:
                continue
            pts = [(*a,d0),(*b,d1)]
            if h1-d1>.002:
                pts.append((*b,h1))
            if h0-d0>.002:
                pts.append((*a,h0))
            mesh.poly(pts,'clapboard',SIDING)


def decks(mesh,lod):
    """South-side timber landings in the areas visible in both aerial years."""
    for a,b,c,d,z in ((-10.0,-5.44,-5.02,-2.84,.37),(-1.26,2.28,-6.20,-5.16,.35)):
        mesh.box(a,b,c,d,z-.15,z,'wood',WOOD,'d')
        if lod:
            continue
        for x in (a+.10,b-.10):
            mesh.box(x-.035,x+.035,c+.06,c+.14,-.49,z+.86,'wood',WOOD,'d')
        mesh.box(a,b,c+.06,c+.13,z+.81,z+.89,'wood',TRIM)
        for k in range(max(1,int((b-a)/.17))):
            x=a+.13+k*.17
            if x<b-.14:
                mesh.box(x-.014,x+.014,c+.08,c+.11,z+.05,z+.81,'wood',TRIM)


def build(record,lod,mesh,pieces):
    local = Mesh()
    ring = Polygon(uv(record['ring'],ANGLE))
    shell(local,list(roof_zones(ring)),lod)
    # Upper sash on the main east wall, above the lower entry roof.
    def east_sash(w,length):
        for fraction in (.19,.49,.79):
            x = length*fraction
            bx(w,x-.48,x+.48,.012,.104,4.93,6.31,TRIM,'wood','b')
            bx(w,x-.39,x+.39,.104,.119,5.01,6.22,GLASS,'glass','b')
            if not lod:
                bx(w,x-.39,x+.39,.120,.15,5.57,5.62,TRIM,'wood','b')
                bx(w,x-.54,x+.54,.115,.192,4.89,4.96,TRIM,'wood','b')
        if not lod:
            bx(w,0,length,.01,.075,7.58,7.72,TRIM,'wood','b')
    face(local,(14.2,-3.96),(14.2,4.18),east_sash)
    decks(local,lod)
    for x,y,z in ((5.45,1.12,9.24),(10.05,1.07,9.31)):
        local.box(x-.20,x+.20,y-.22,y+.22,7.9,z,'brick','#776357','d')
    mesh.add(local,yaw=math.radians(ANGLE))
