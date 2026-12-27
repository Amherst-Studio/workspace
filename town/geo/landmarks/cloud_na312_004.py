"""Measured 2024 roof in a 14.2 degree local frame. See out/research/na312-004.md."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import split, unary_union, polygonize
from shapely.geometry.polygon import orient
from mesh import Mesh


NAME = 'plumtree_long_hall'
IDS = ['na312-004']
ANGLE = 14.2
WALL, TILE = ('metal_panel', 'roof_seam')
BODY, TRIM, ACCENT, ROOF = ('#a19881', '#d6d1bc', '#485854', '#b9b8b0')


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

    # South and north plane intercepts 7.11 and 6.90 at plan centre.
    south, north = partition([plan], lambda u,v:v+.31)
    facet(south, lambda u,v:7.11+.332*v, '#c9c8c1')
    facet(north, lambda u,v:6.90-.332*v, '#929491')
    for u,v in [(-14,-7.8),(-7.6,7.1),(4,-8),(6,4.6),(15.7,7.4),(18,2.6)]:
        h = 7.005-.332*abs(v+.31)
        m.tube(xyz((u,v),h-.14),xyz((u,v),h+.93),.16,n=8,slot='metal',color='#636762')
        m.tube(xyz((u,v),h+.93),xyz((u,v),h+1.1),.31,.21,n=8,slot='metal',color='#c4c2b5')
    # Pale grid visible near east end of south plane.
    for i in range(6):
        for k in range(3):
            x,y = 14+i*1.12,-5+k*1.39
            m.poly([xyz((u,v),7.21+.332*v) for u,v in
                    [(x,y),(x+1.06,y),(x+1.06,y+1.31),(x,y+1.31)]],'metal','#939b9f')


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
        m.poly([xyz(q, z(*q)) for q in points[:-1]], TILE, color)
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
            m.poly([xyz(a,foot[0]),xyz(d,foot[1]),xyz(d,top[1]),xyz(a,top[0])], WALL, BODY)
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
        if not lod:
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


    # Two paved aprons open onto the long south face.
    elevation(1,[(2,'service'),(6,'pair'),(11,'pair'),(17,'pair'),(21,'bay'),
                 (26,'entry'),(31,'pair'),(38,'bay'),(42,'service'),(45,'narrow')])
    elevation(0,[(3,'service'),(8,'pair'),(13,'pair')])
    elevation(2,[(3,'narrow'),(7,'entry'),(11,'pair'),(15,'pair')])
    elevation(3,[(3,'service'),(8,'pair'),(16,'narrow'),(24,'service'),(33,'pair'),(43,'narrow')],sill=1.32)
    if not lod:
        for u in (-23.35,23.35):
            for v in (-9.22,9.22):
                m.tube(xyz((u,v),.15),xyz((u,v),3.88),.065,slot='metal',color=TRIM)
        for u in (-23.52,23.52):
            vent = Mesh()
            for i in range(7):
                vent.box(-.06,.06,-.87,.27,4.55+i*.135,4.64+i*.135,'metal',ACCENT)
            m.add(vent,xyz((u,0),0),angle)

