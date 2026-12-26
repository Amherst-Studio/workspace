"""Munson Memorial Library on the South Amherst Common.

MEASURED: two intersecting slate gables, roof heights, west court and grade.
FOUND: paired dormers, three brick entry arches, shuttered sash, pale
clapboard wing and its chimney in the Wikimedia Commons exterior photo.
INFERRED: position of the dormers from the aerial and scan returns.
MADE UP: openings beyond the photographed court and service fixtures.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, pitched, turned, uv, wall

NAME = "Munson Memorial Library"
IDS = ["toa-15243"]
ANGLE = 18.19
BRICK = "#ad7d59"
SLATE = "#796d5b"
TRIM = "#e9e4d6"
SIDING = "#d0cfc1"
SHUTTER = "#414c46"
MAIN = [(0.81, 0, 7.09), (-0.79, 0, 12.10)]
WING = [(0, 0.77, 2.04), (0, -0.77, 11.10)]
JOINT = -4.55
NORTH_END = 7.39


def height(plane, x, y):
    a, b, c = plane
    return a*x + b*y + c


def active(x, y):
    main = min(MAIN, key=lambda p: height(p, x, y))
    wing = min(WING, key=lambda p: height(p, x, y))
    if y > NORTH_END or (x < JOINT and y >= .70):
        return wing
    if y < 1.41:
        return main
    return max((main, wing), key=lambda p: height(p, x, y))


def slice_line(a, b, c):
    if abs(a) > abs(b):
        return LineString([((40*b-c)/a, -40), ((-40*b-c)/a, 40)])
    return LineString([(-40, (40*a-c)/b), (40, (-40*a-c)/b)])


def roof(m, ring):
    outline = Polygon(ring)
    planes = MAIN + WING
    lines = [(1, 0, -JOINT), (0, 1, -NORTH_END), (0, 1, -.70), (0, 1, -1.41)]
    for i, p in enumerate(planes):
        for q in planes[:i]:
            lines.append(tuple(a-b for a, b in zip(p, q)))
    cells = [outline]
    for equation in lines:
        line = slice_line(*equation)
        cells = [part for cell in cells for part in split(cell, line).geoms if part.area > 0.00001]
    for cell in cells:
        cell = orient(cell.simplify(0.001))
        sample = cell.representative_point()
        plane = active(sample.x, sample.y)
        points = [(x,y,height(plane,x,y)) for x,y in list(cell.exterior.coords)[:-1]]
        m.poly(points, "roof_slate", SLATE)
        for a,b in zip(points, points[1:]+points[:1]):
            length = math.dist(a[:2],b[:2])
            if length < .003:
                continue
            x,y = (a[0]+b[0])/2, (a[1]+b[1])/2
            outside = (x+(b[1]-a[1])*.015/length,y-(b[0]-a[0])*.015/length)
            if not outline.contains(Point(*outside)):
                continue
            else:
                other = active(*outside)
                low_a, low_b = height(other,*a[:2]),height(other,*b[:2])
                if a[2]+b[2]-low_a-low_b < .05:
                    continue
                material, color = "brick", BRICK
            m.poly([(*a[:2],low_a),(*b[:2],low_b),b,a],material,color)


def sash(x, bottom=.8, width=1.06):
    return W(x,width,bottom,bottom+1.36,frame=TRIM,bars=(2,3),head=None,depth=.17)


def draw(m, record, lod, pieces):
    ring = uv(record["ring"], ANGLE)
    roof(m,ring)
    # Standing-seam flashing at the base of the west slate slope.
    flashing = [(-4.54,-11.55),(-3.90,-11.55),(-3.90,1.32),(-4.54,1.32)]
    m.poly([(x,y,height(MAIN[0],x,y)+.025) for x,y in flashing],"roof_seam","#a9aaa0")
    if not lod:
        for i in range(35):
            y = -11.48 + i*.365
            seam = [(-4.54,y),(-3.90,y),(-3.90,y+.025),(-4.54,y+.025)]
            m.poly([(x,v,height(MAIN[0],x,v)+.038) for x,v in seam],"metal","#b7b6aa")
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            dx,dy = (b[0]-a[0])/L,(b[1]-a[1])/L
            def top(x):
                u,v = a[0]+x*dx,a[1]+x*dy
                return height(active(u-.03*dy,v+.03*dx),u,v)
            distances = [L*j/max(1,math.ceil(L/.3)) for j in range(max(1,math.ceil(L/.3))+1)]
            cap = min(map(top,distances))-.03
            is_wing = i in (3,4,5,6,7)
            material = "clapboard" if is_wing else "brick"
            color = SIDING if is_wing else BRICK
            openings = {
                1:[sash(2.7)], 3:[sash(2.5),sash(6.5)], 4:[sash(2.2),sash(6)],
                5:[sash(2.1)], 7:[sash(2)], 9:[sash(3.1),sash(11.4)],
                10:[sash(x,.6) for x in (2.6,6.7,12.2,16.6)],11:[sash(4.0)],
            }.get(i,[])
            if i == 8:
                openings = [sash(2.4),W(4.85,1.20,.25,2.52,arch=True,depth=.37,frame=TRIM),
                    W(6.85,1.26,.26,2.52,arch=True,door=True,leaf=TRIM,glass="#bfb9a7",depth=.38,frame=TRIM),
                    W(8.85,1.20,.26,2.52,arch=True,depth=.37,frame=TRIM)]
            openings = [o for o in openings if o["z1"] < cap]
            wall(f,L,-1.49,cap,color,openings,lod,material)
            for left,right in zip(distances,distances[1:]):
                f.poly([(left,0,cap),(right,0,cap),(right,0,top(right)),(left,0,top(left))],material,color)
            if lod:
                return
            if i in (1,8,9,11):
                for o in openings:
                    if not o.get("arch"):
                        for x in (o["x0"]-.34,o["x1"]):
                            bx(f,x,x+.34,0,.045,o["z0"],o["z1"],SHUTTER,"wood")
            if i == 8:
                bx(f,6.06,7.64,0,.51,.09,.25,"#a29d8e","stone","bd")
                lamp(f,6.85,2.80)
            if i in (3,8,10):
                x = L-.19
                bx(f,x-.035,x+.035,0,.095,-.10,top(x)-.09,"#a19f91","metal","bd")
        face(m,a,b,facade)
    for v in (-4.1,.65):
        # Dormer cheeks taper into the measured west slate plane.
        x0,x1 = -3.4,-.85
        z0,z1 = height(MAIN[0],x0,v),height(MAIN[0],x1,v)
        eave = z1+.12
        for s in (-1,1):
            y = v+s*.58
            shape = [(x0,y,z0-.13),(x1,y,z1-.10),(x1,y,eave),(x0,y,eave)]
            m.poly(shape if s<0 else shape[::-1],"clapboard",SIDING)
        pitched(m,x0,x1,v-.58,v+.58,eave,31,axis="u",over=.09,color=SLATE,gable=SIDING,lod=lod,ends=(True,False))
        face(m,(x0,v+.58),(x0,v-.58),
             lambda f,L: wall(f,L,z0-.12,eave,SIDING,[W(L/2,.8,z0+.10,eave-.08,bars=(2,3),frame=TRIM,head=None)],lod,"clapboard"))
    m.box(-8.23,-7.41,5.06,5.74,5.9,8.05,"brick",SIDING,"d")
    m.box(-8.29,-7.35,5.0,5.80,8.05,8.16,"stone","#898479","d")


draw.angle = ANGLE
build = turned(draw)
