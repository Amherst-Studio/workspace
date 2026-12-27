"""Measured 2024 roof in a 19 degree local frame. See out/research/na312-006.md."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import split, unary_union, polygonize
from shapely.geometry.polygon import orient
from mesh import Mesh


NAME = 'woodland_radial'
IDS = ['na312-006']
ANGLE = 19
WALL, TILE = ('clapboard', 'roof_asphalt')
BODY, TRIM, ACCENT, ROOF = ('#a59b86', '#d8d1ba', '#62473d', '#43464a')


def divide(parts, line):
    """Partition by the zero contour of an affine function."""
    c = line(0, 0)
    a, b = line(1, 0)-c, line(0, 1)-c
    u = np.array([a, b])
    center = -c*u/(u@u)
    v = np.array([b, -a])*100/np.linalg.norm(u)
    blade = LineString([center-v, center+v])
    return [q for p in parts for q in split(p, blade).geoms if q.area > 1e-7]


def build(b, lod, m, pieces):
    angle = math.radians(ANGLE)
    co, si = math.cos(angle), math.sin(angle)
    rotate = np.array([[co, -si], [si, co]])
    plan = Polygon(np.array(b['ring']) @ rotate)
    surfaces = []

    def facet(parts, plane, color=ROOF):
        surfaces.extend((p, plane, color) for p in parts)

    def partition(parts, line):
        left, right = [], []
        for p in divide(parts, line):
            (left if line(*p.representative_point().coords[0]) < 0 else right).append(p)
        return left, right

    def gable(parts, line, height, slope):
        left, right = partition(parts, line)
        facet(left, lambda x,y: height + slope*line(x,y))
        facet(right, lambda x,y: height - slope*line(x,y))


    def xyz(q, z):
        return (* (rotate @ q), z)

    # Three hips along the spine with lower end roofs and crossing gables.
    south, mid = partition([plan],lambda u,v:v+14.4)
    mid, turret = partition(mid,lambda u,v:v-15.46)
    gable(south,lambda u,v:u-1.1,6.42,.62)
    # Faceted end cap over the north bay, rising into the upper hip.
    for i in range(8):
        theta = i*math.pi/4
        def cross(x,y,t=theta):
            return math.cos(t)*(y-18)-math.sin(t)*(x-1.7)
        _, sector = partition(turret,cross)
        sector,_ = partition(sector,lambda x,y:cross(x,y,theta+math.pi/4))
        t = theta+math.pi/8
        facet(sector,lambda x,y,t=t:6.77-.63*((x-1.7)*math.cos(t)+(y-18)*math.sin(t)))
    spine = lambda u,v:8.22-.65*abs(u-2.24)
    for p in divide(mid,lambda u,v:u-2.24):
        s = 1 if p.representative_point().x>2.24 else -1
        low,high = partition([p],lambda u,v:v+2)
        high,upper = partition(high,lambda u,v:v-8.6)
        for band,center,peak in [(low,-8.9,7.81),(high,3.62,7.25 if s<0 else 6.38),(upper,11.54,6.83)]:
            for q in divide(band,lambda u,v:v-center):
                t = 1 if q.representative_point().y>center else -1
                core,arm = partition([q],lambda u,v:peak-.66*t*(v-center)-8.22+.65*s*(u-2.24))
                facet(core,spine)
                facet(arm,lambda u,v,c=center,h=peak:h-.66*abs(v-c))
    chimney = Mesh()
    chimney.box(1.46,2.85,6.8,8.7,7.4,9.64,'brick','#865e4f')
    chimney.box(1.38,2.93,6.72,8.78,9.65,9.81,'stone',TRIM)
    m.add(chimney,(0,0,0),angle)


    # Node all valleys and close the exposed sides of roof height changes.
    cells = polygonize(unary_union([p.boundary for p,_,_ in surfaces]))
    for cell in cells:
        if cell.area < 1e-6:
            continue
        pt = cell.representative_point()
        face = next(((z,c) for p,z,c in surfaces if p.covers(pt)), None)
        if not face:
            continue
        z, color = face
        points = list(orient(cell).exterior.coords)
        outline = list(orient(cell.simplify(.00001)).exterior.coords)
        m.poly([xyz(q, z(*q)) for q in outline[:-1]], TILE, color)
        for a,d in zip(points, points[1:]):
            u,v = np.subtract(d,a)
            length = math.hypot(u,v)
            if length < .001:
                continue
            test = (np.add(a,d)/2 + np.array([v,-u])*.0001/length)
            from shapely.geometry import Point
            other = next((h for p,h,_ in surfaces if p.contains(Point(test))), None)
            top = [z(*a),z(*d)]
            foot = [other(*a),other(*d)] if other else [-1.2,-1.2]
            if sum(top)-sum(foot)<.001:
                continue
            foot = np.minimum(top,foot)
            side = [xyz(a,foot[0]),xyz(d,foot[1])]
            if top[1]-foot[1] > .0001:
                side.append(xyz(d,top[1]))
            if top[0]-foot[0] > .0001:
                side.append(xyz(a,top[0]))
            m.poly(side, WALL, BODY)
            if not lod and min(np.subtract(top,foot))>.2:
                shift = np.array([v,-u])*.038/length
                m.poly([xyz(a+shift,top[0]-.17),xyz(d+shift,top[1]-.17),
                        xyz(d+shift,top[1]),xyz(a+shift,top[0])], 'paint', TRIM)
                m.poly([xyz(a,top[0]),xyz(a+shift,top[0]),xyz(d+shift,top[1]),xyz(d,top[1])], TILE,color)

    ring = np.array(b['ring'])
    def elevation(edge, bays, floor=0, sill=.89):
        start = ring[edge]
        dx,dy = ring[(edge+1)%len(ring)]-start
        span = math.hypot(dx,dy)
        wall = Mesh()
        def panel(x,width,lo,hi,depth,slot,color):
            wall.box(x-width/2,x+width/2,-depth,-.009,lo,hi,slot,color,skip='b')
        if not lod and floor < 2:
            panel(span/2,span-.03,-1.17,floor+.18,.035,'concrete','#837e73')
            for x in (.082,span-.082):
                panel(x,.13,floor+.2,2.57+floor,.055,'paint',TRIM)
        for x,kind in bays:
            door = kind in ('entry','service','bay')
            width = {'pair':1.94,'bay':3.35,'entry':1.14,'narrow':.68}.get(kind,1.04)
            lo = floor + (.08 if door else sill)
            hi = floor + (3.35 if kind=='bay' else 2.22)
            panel(x,width+.16,lo-.07,hi+.09,.075,'paint',TRIM)
            panel(x,width,lo,hi,.089,'metal' if door else 'glass',ACCENT if door else '#354850')
            if lod:
                continue
            for side in (-1,1):
                panel(x+side*(width/2+.04),.065,lo-.05,hi+.07,.132,'paint',TRIM)
            panel(x,width+.23,hi+.09,hi+.16,.16,'wood',TRIM)
            if kind=='bay':
                for i in range(1,7):
                    panel(x,width-.04,lo+i*.45,lo+i*.45+.028,.11,'metal','#484e4d')
                for i in range(4):
                    panel(x+(i-1.5)*.76,.65,lo+1.9,lo+2.17,.115,'glass','#293a42')
            elif door:
                panel(x,width*.64,lo+.96,hi-.19,.112,'glass','#2f4248')
                panel(x+.39,.046,lo+.82,lo+1.11,.15,'metal','#b8b09c')
                panel(x,width+.31,lo-.16,lo-.01,.46,'concrete','#999387')
                if kind=='entry':
                    panel(x,width+.64,hi+.24,hi+.37,.78,'metal',ACCENT)
                    for sign in (-1,1):
                        wall.tube((x+sign*.75,-.04,hi-.21),(x+sign*.75,-.65,hi+.24),.032,slot='metal',color=ACCENT)
            else:
                panel(x,width+.25,lo-.11,lo-.045,.19,'stone','#a19b8c')
                panel(x,width-.02,(hi+lo)/2,(hi+lo)/2+.046,.115,'paint',TRIM)
                panel(x,.082 if kind=='pair' else .035,lo+.01,hi-.01,.12,'paint',TRIM)
        m.add(wall,(*start,0),math.atan2(dy,dx))


    elevation(0,[(1.4,'window'),(4,'pair'),(7,'window')],.28)
    elevation(2,[(1.6,'pair'),(5,'window'),(8,'narrow')],.64)
    for edge in range(3,7):
        elevation(edge,[(1.45,'pair')],.45)
    elevation(8,[(2,'pair'),(5.8,'pair')],.28)
    elevation(9,[(1.4,'window'),(4.1,'window')],.19)
    elevation(10,[(1.5,'pair'),(4.3,'entry'),(6.9,'pair')],.17)
    elevation(10,[(4.92,'pair')],3.34)
    elevation(18,[(3.8,'window')],3.24)
    elevation(21,[(8.35,'pair')],3.36)
    elevation(11,[(2.1,'pair')],.07)
    elevation(13,[(2,'window'),(5,'pair')])
    elevation(14,[(2.4,'pair')])
    elevation(15,[(2.1,'window')])
    elevation(17,[(2.7,'pair')],.19)
    elevation(18,[(1.7,'pair'),(5.6,'pair')],.4)
    elevation(19,[(3,'service')],.45)
    elevation(21,[(2,'pair'),(5,'pair'),(8,'entry'),(11,'pair'),(15,'pair'),(18,'window')],.31)

