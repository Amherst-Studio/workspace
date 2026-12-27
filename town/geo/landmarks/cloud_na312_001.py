"""Measured 2024 roof in a 6 degree local frame. See out/research/na312-001.md."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import split, unary_union, polygonize
from shapely.geometry.polygon import orient
from mesh import Mesh


NAME = 'town_line_wings'
IDS = ['na312-001']
ANGLE = 6
WALL, TILE = ('clapboard', 'roof_asphalt')
BODY, TRIM, ACCENT, ROOF = ('#a99b83', '#d7cfbc', '#41514c', '#858581')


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

    # The detached-looking oblique gable joins through the narrow neck.
    garage,main = partition([plan],lambda x,y:.8*x-.6*y+9.3)
    gable(garage,lambda x,y:.635*x+.773*y-6.99,6.23,.81)
    lower, upper = partition(main,lambda x,y:y-3.65)
    link, porch = partition(upper,lambda x,y:y-8)
    gable(porch,lambda x,y:x+.68,3.67,.52)
    gable(link,lambda x,y:y-5.65,4.13,.81)
    # Three east-west ridges and a perpendicular connector.
    tail, lower = partition(lower,lambda x,y:y+14.78)
    gable(tail,lambda x,y:y+17.89,5.49,.81)
    end,middle = partition(lower,lambda x,y:y+8.8)
    west, east = partition(middle,lambda x,y:x-1.7)
    cross,neck = partition(west,lambda x,y:y+1.25)
    gable(cross,lambda x,y:y+4.82,5.78,.91)
    gable(neck,lambda x,y:x-.1,3.94,.53)
    for parts,center,peak in [(east,-.24,5.21),(end,-11.27,5.56)]:
        for p in divide(divide(parts,lambda x,y:x-4.32),lambda x,y:y-center):
            x,y = p.representative_point().coords[0]
            sx,sy = (1 if x>4.32 else -1),(1 if y>center else -1)
            spine, arm = partition([p],lambda x,y:peak-.82*sy*(y-center)-5.43+.85*sx*(x-4.32))
            facet(spine,lambda x,y:5.43-.85*abs(x-4.32))
            facet(arm,lambda x,y,h=peak,c=center:h-.82*abs(y-c))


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


    elevation(2,[(1.8,'pair')],.12)
    elevation(3,[(2,'narrow')],.12)
    elevation(4,[(1.9,'entry')],.1)
    elevation(7,[(2,'narrow'),(8,'narrow')])
    elevation(8,[(2,'pair'),(5.8,'pair')])
    elevation(9,[(2,'window'),(5,'window'),(8,'service')])
    elevation(12,[(1,'narrow')])
    elevation(15,[(2.5,'pair')])
    elevation(17,[(1.6,'pair'),(4.8,'pair')],.24)
    elevation(18,[(1.4,'window'),(3.8,'window')],.2)
    elevation(19,[(2,'entry'),(5,'pair'),(8,'window'),(11,'pair')])
    elevation(20,[(2,'pair'),(5.8,'pair')])
    elevation(21,[(2,'pair'),(5,'pair')],.08)
    elevation(23,[(1.4,'window'),(4,'window')],.17)
    elevation(25,[(1.8,'window')],.17)
    elevation(29,[(2.4,'pair')],.18)
    elevation(30,[(1.8,'pair'),(4.8,'entry'),(7.5,'window')],.15)

