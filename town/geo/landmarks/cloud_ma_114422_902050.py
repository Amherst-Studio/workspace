"""Hartford Cleaners. Local X runs along the storefront towards the entry."""
import math
from mesh import Mesh
from letters import sign

NAME = 'Hartford Cleaners'
IDS = ['ma-114422_902050']
WALL, TRIM, ROOF = '#ddd5cb', '#f4f2ed', '#a0967e'
BLUE, RED, FRAME = '#006094', '#ea3529', '#232326'


def build(b, lod, m, pieces):
    house = Mesh()
    def box(x, X, y, Y, z, Z, color=WALL, slot='stucco'):
        house.box(x, X, y, Y, z, Z, slot, color)

    # Cross section of each gable, including a solid soffit and two rake boards.
    def gable(left, peak, right, start, end, eave, ridge, cross=False):
        roof = Mesh()
        section = [(left,eave), (peak,ridge), (right,eave)]
        roof.extrude([(u,h-.18) for u,h in section], start, end, 'stucco', WALL)
        for (a,h),(d,k) in zip(section,section[1:]):
            roof.extrude([(a,h),(d,k),(d,k-.18),(a,h-.18)],
                         start-.22,end+.22,'roof_asphalt',ROOF)
            for face in [start-.23,end+.18]:
                roof.extrude([(a,h),(d,k),(d,k-.24),(a,h-.24)],
                             face,face+.05,'paint',TRIM)
        for u in [left,right]:
            roof.box(start-.24,end+.24,u-.055,u+.055,eave-.27,eave-.06,'metal',TRIM)
        if not lod:
            roof.box(start-.23,end+.23,peak-.085,peak+.085,ridge-.075,ridge+.035,
                     'roof_asphalt','#746d65')
        house.add(roof,yaw=-math.pi/2 if cross else 0)

    # Main long ridge, west drive-through, rear dormer and nested entrance gables.
    gable(-8.58,.47,9.04,-6.02,7.64,4.44,9.55)
    gable(-3.21,1.96,6.76,-9.84,-5.26,4.43,7.25)
    gable(-3.34,.38,4.1,-8.93,-2.56,4.64,8.36,True)
    gable(-.06,4.24,7.36,0,6.62,5.55,9.52,True)
    gable(.97,4.27,7.36,5.19,10.02,5.36,8.61,True)

    box(-5.45,6.62,-7.34,8.62,-.39,4.35)
    box(6.62,7.24,-7.34,8.62,-.39,4.35)
    box(-5.45,7.24,-7.42,-7.31,3.18,4.42)
    box(-5.45,-4.07,-7.57,-7.33,-.39,3.23)
    box(-1.1,-.91,-7.57,-7.33,.83,3.23)
    box(1.99,3.47,-7.57,-7.33,-.39,3.23)
    box(5.66,7.24,-7.57,-7.33,-.39,3.23)
    box(-5.45,3.47,-7.6,-7.32,-.39,.86,'#aa9d89','stone')
    box(-5.45,3.47,-7.66,-7.31,.82,.92,'#cdbda6','stone')
    if not lod:
        for j in range(5):
            x = -5.45
            while x < 3.44:
                d = min(3.47,x+.34+.16*math.sin(8*x+2*j))
                box(x,d-.012,-7.63,-7.58,j*.165,j*.165+.152,
                    ['#c4b58b','#cfbf9f','#b6a483'][int(17*x+j)%3],'stone')
                x = d

    def glazing(a,d,sill,count):
        box(a,d,-7.425,-7.345,sill,3.22,'#27333a','glass')
        for i in range(count+1):
            x = a+i*(d-a)/count
            box(x-.037,x+.037,-7.535,-7.41,sill,3.24,FRAME,'metal')
        for h in [sill,2.38,3.17]:
            box(a,d,-7.54,-7.415,h,h+.075,FRAME,'metal')
    glazing(-4.07,-1.1,.9,3)
    glazing(-.91,1.99,.9,3)
    glazing(3.47,5.66,.04,2)
    box(3.39,5.74,-7.64,-7.33,-.23,.04,'#aaa9a4','concrete')
    # Supplied terrain stations in the storefront frame. Tie into the level sill.
    xs = (2.76, 3.44, 4.56, 5.65, 6.43)
    rows = [
        (-10.13, (10, 7, -7, -22, -33)),
        (-9.55, (16, 18, 3, -12, -23)),
        (-8.80, (26, 27, 20, 4, -6)),
        (-8.00, (34, 36, 39, 28, 14)),
        (-7.64, (39, 40, 40, 40, 26)),
    ]
    grid = [[(x,y,h/1000) for x,h in zip(xs,heights)] for y,heights in rows]
    for front, back in zip(grid, grid[1:]):
        for a,b0,c,d in zip(front,front[1:],back[1:],back):
            house.poly([a,b0,c], 'concrete', '#bcb7ad')
            house.poly([a,c,d], 'concrete', '#bcb7ad')
    rim = grid[0] + [row[-1] for row in grid[1:-1]] + grid[-1][::-1] + [
        row[0] for row in grid[-2:0:-1]]
    for a,b0 in zip(rim,rim[1:]+rim[:1]):
        house.poly([(*a[:2],-.16),(*b0[:2],-.16),b0,a], 'concrete', '#aea99f')
    box(-5.43,-5.32,-7.75,-7.59,-.23,4.22,TRIM,'metal')
    box(3.45,5.69,-7.55,-7.41,.81,.92,FRAME,'metal')
    if not lod:
        for x in (4.43,4.70):
            box(x-.024,x+.024,-7.66,-7.61,.86,1.33,TRIM,'metal')
            for z in (.87,1.3):
                box(x-.024,x+.024,-7.63,-7.51,z,z+.03,TRIM,'metal')
        box(4.22,4.55,-7.6,-7.52,2.24,2.37,FRAME,'metal')
        box(5.88,6.03,-7.66,-7.56,1.07,1.27,FRAME,'metal')

    # Keep the west lane and the forecourt portico open at grade.
    for x,y in [(-9.44,-2.65),(-9.44,5.91),(2.39,-9.55),(6.81,-9.55)]:
        box(x-.39,x+.39,y-.39,y+.39,-.39,.68,'#bfaf96','stone')
        box(x-.36,x+.36,y-.36,y+.36,.67,3.38)
        box(x-.41,x+.41,y-.41,y+.41,.66,.74,TRIM)
        box(x-.4,x+.4,y-.4,y+.4,2.98,3.18,TRIM)
    box(-9.78,-5.39,-3.07,6.41,3.34,4.29)
    box(1.85,7.33,-9.99,-7.32,3.17,5.21)
    box(.97,7.36,-10.02,-6.44,5.04,5.2)
    box(1.85,7.33,-7.36,-6.51,4.19,5.14)
    box(1.07,1.86,-9.86,-6.56,5.00,5.09,TRIM)
    box(-.05,7.34,-6.65,-4,4.19,5.39)
    box(-3.34,4.1,6,8.94,4.1,4.51)
    for h,H,col in [(3.11,3.36,RED),(3.36,3.94,BLUE),(3.94,4.09,TRIM)]:
        for a,d,y in [(-5.53,1.86,-7.67),(1.79,7.35,-10.05),(-9.81,-5.41,-3.15)]:
            box(a,d,y,y+.19,h,H,col,'metal' if col == RED else 'paint')
        for x,y,Y in [(1.79,-10,-7.5),(7.18,-10,8.69),(-9.84,-3.12,6.44)]:
            box(x,x+.17,y,Y,h,H,col,'metal' if col == RED else 'paint')
    box(3.12,5.88,-10.23,-9.95,5.56,7.06,'#817967','metal')
    box(3.18,5.82,-10.26,-10.22,5.62,7, '#fff2cb','paint')
    for word,z in [('Hartford',6.37),('Cleaners',5.78)]:
        sign(house,word,4.5,-10.27,z,.45,depth=.025,color='#a52d42',lod=lod)
    box(3.48,5.52,-10.18,-9.96,5.05,5.46,TRIM)
    sign(house,'DRIVE THRU',4.5,-10.19,5.14,.223,depth=.022,color=FRAME,lod=lod)
    if not lod:
        for x in (2.95,6.13):
            box(x-.17,x+.17,-8.92,-8.57,3.13,3.19,TRIM,"metal")
        box(7.24,7.35,3.9,4.26,2.51,2.7,FRAME,"metal")
        box(7.24,7.43,.72,1.12,.45,1.31,"#98999a","metal")
        box(7.24,7.31,.87,.94,-.23,2.6,"#777778","metal")
    # Service counter and rear steel door are inferred.
    box(-5.52,-5.44,.3,2.54,1,2.57,FRAME,'metal')
    box(-5.54,-5.51,.38,2.46,1.09,2.48,'#30414a','glass')
    box(-5.71,-5.42,.2,2.66,.94,1.05,TRIM,'metal')
    box(-2.48,-1.16,8.6,8.95,-.12,.04,"#bcb7ad","concrete")
    box(-2.4,-1.24,8.61,8.72,.04,2.24,FRAME,'metal')
    box(-2.33,-1.31,8.7,8.74,.04,2.16,'#aca9a2','metal')
    if not lod:
        box(-2.24,-2.04,8.74,8.82,.92,.97,FRAME,'metal')
        box(-2,-1.63,8.62,8.88,2.51,2.67,FRAME,'metal')
        for x in [-5.38,7.09]:
            box(x,x+.11,8.62,8.75,-.28,4.36,TRIM,'metal')
        for z in [1.3,1.55,1.8,2.05]:
            box(2.1,3.4,8.62,8.77,z,z+.14,'#827e74','metal')
    m.add(join_faces(house),yaw=math.radians(36.44))


def join_faces(source):
    """Trim the flush joints where portico, belts and window frames cross."""
    import numpy as np
    import shapely as sh
    result = Mesh()
    planes = {}
    vertices = np.array(source.v)
    for ids, slot, color, smooth in reversed(source.f):
        p = vertices[list(ids)]
        n = np.cross(p[1]-p[0], p[2]-p[0])
        n /= np.linalg.norm(n)
        axis = np.argmax(abs(n))
        distance = n @ p[0]
        key = tuple(np.round([*n, distance], 8))
        face = sh.Polygon(np.delete(p, axis, axis=1))
        remainder = face
        for prior in planes.setdefault(key, []):
            if prior.intersects(remainder):
                remainder = remainder.difference(prior)
        planes[key].append(face)
        if abs(face.area-remainder.area) < 1e-9:
            result.poly(p,slot,color)
            continue
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(remainder)):
            if tri.area < 1e-8:
                continue
            q = np.insert(np.array(tri.exterior.coords)[:3],axis,0.,axis=1)
            q[:,axis] = (distance-q@n)/n[axis]
            if np.cross(q[1]-q[0], q[2]-q[0]) @ n < 0:
                q = q[::-1]
            result.poly(q,slot,color)
    return result
