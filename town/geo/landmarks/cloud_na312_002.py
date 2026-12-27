"""Measured 2024 roof in a 22.4 degree local frame. See out/research/na312-002.md."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import split, unary_union, polygonize
from shapely.geometry.polygon import orient
from mesh import Mesh


NAME = 'lead_mine_cross'
IDS = ['na312-002']
ANGLE = 22.4
WALL, TILE = ('clapboard', 'roof_asphalt')
BODY, TRIM, ACCENT, ROOF = ('#bbb7a4', '#e3dfce', '#465954', '#808381')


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

    # Central east-west roof, north garage and projecting south gable.
    north = lambda x,y: 7.68-abs(x-4.18)*.99
    south = lambda x,y: 7.01-abs(x+5.65)*.98
    main = lambda x,y: 8.57-abs(y+3.22)*.99
    rear, rest = partition([plan],lambda x,y:y+3.22)
    deck, rear = partition(rear,lambda x,y:y+7.95)
    terrace, wing = partition(deck,lambda x,y:-x-2.15)
    facet(terrace,lambda x,y:1.12,'#b2aa97')
    for parts,axis,slope,wingroof in [(rest,4.18,.99,north),(rear,-5.65,.98,south)]:
        for p in divide(parts,lambda x,y:x-axis):
            a = p.representative_point().x
            sign = 1 if a>axis else -1
            direction = 1 if parts is rest else -1
            ridge = 7.68 if parts is rest else 7.01
            def line(x,y):
                return ridge-sign*slope*(x-axis)-8.57+direction*.99*(y+3.22)
            core,cross = partition([p],line)
            # Measured dormer ridges on both faces of the long roof.
            for center in ([-2.48] if direction>0 else [-11.2,4.05]):
                outer, inner = partition(core,lambda x,y:x-center+2.15)
                inner, right = partition(inner,lambda x,y:x-center-2.15)
                core = outer+right
                for patch in divide(inner,lambda x,y:x-center):
                    flank = 1 if patch.representative_point().x>center else -1
                    below, cap = partition([patch],lambda x,y:8.58-.97*flank*(x-center)-8.57+direction*.99*(y+3.22))
                    core.extend(below)
                    facet(cap,lambda x,y,c=center:8.58-.97*abs(x-c))
            facet(core,main)
            facet(cross,wingroof)
    gable(wing,lambda x,y:x+5.65,7.01,.98)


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


    # Steep fall to the west. Pair of high drive doors on the approach.
    elevation(1,[(2,'entry'),(6,'bay'),(10.4,'bay')],.49)
    elevation(2,[(1.8,'pair'),(5.7,'pair')],1.09)
    elevation(3,[(2,'narrow'),(6,'pair'),(9,'narrow')],.58)
    elevation(4,[(2,'pair'),(5.8,'pair'),(9,'entry'),(12,'pair')],.43)
    elevation(5,[(1.6,'pair'),(4.8,'pair'),(8,'pair')],.14)
    elevation(6,[(2.6,'pair')],.15)
    elevation(7,[(1.4,'window'),(3.8,'window')],.15)
    elevation(8,[(1.4,'pair'),(4.35,'pair')],.12)
    elevation(8,[(2.35,'pair')],3.4)
    elevation(6,[(1.95,'window')],4.26)
    elevation(4,[(3.75,'window')],4.26)
    elevation(5,[(4.75,'pair')],3.42)
    elevation(2,[(4.35,'pair')],3.58)
    for u,v in [(-7,-6.7),(5.75,-5.1)]:
        stack = Mesh()
        stack.box(-.45,.45,-.49,.49,4.5,9.07,'brick','#80594c')
        stack.box(-.5,.5,-.55,.55,9.08,9.23,'stone','#aaa69c')
        m.add(stack,xyz((u,v),0),angle)
    elevation(12,[(1.5,'window')],.23)
    elevation(13,[(1.6,'pair'),(4.3,'window')],.49)
    elevation(0,[(1.5,'narrow')],.53)

