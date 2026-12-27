"""Island Road steep-gabled house
MEASURED 2024 lidar and survey outline.
FOUND Tan roof in deep shade, facing the road to the south. The 2024 returns resolve a steep central gable, shallow rear lean-to and lower entrance roof. Ground returns at the outer end of the southern projection suggest an open approach. https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
INFERRED use and entrance orientation.
MADE UP all facade details and finishes.
"""
NAME = 'cloud_street_boxes_09_ma_107187_894247'
IDS = ['ma-107187_894247']
ANGLE = 24.3
WALL = '#d1af71'
ROOF = '#92714f'
TRIM = '#ece1c8'
LEAF = '#304841'
SLOT = 'clapboard'
ENTRIES = [6, 0]
SERVICE = [3, 7]
SPACING = 2.56
PERIOD = 5
WIDTH = 1.18
PROJ = 1.06
UPPER = True
BARS = (1, 2)
# Plan limits, cross-slope coordinate, ridge coordinate, elevation and rise/run
SECTIONS = [
    ((-12, -5.64, 12, 5.43), 0, -1, 10, 0.856),
    ((-12, 5.43, 12, 12), 1, 5.43, 3.95, 0.34),
    ((-12, -12, 12, -5.64), 0, 1.35, 3.93, 0.42),
]
import os
from shapely import constrained_delaunay_triangles
import sys
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import Mesh, uv, face, wall, W, shade, bx, bays, lamp, math


def build(b, lod, m, pieces):
    local = Mesh()
    ring = uv(b['ring'], ANGLE)
    # The last strip of the approach is at grade.
    ring[6:8] = [(ring[j][0],-7.08) for j in (6,7)]
    footprint = Polygon(ring)
    eaves = footprint.buffer(.38, join_style=2)
    for bounds, axis, ridge, peak, pitch in SECTIONS:
        clip = box(*bounds)
        def height(p):
            return peak - pitch * abs(p[axis] - ridge)

        for side in (-1, 1):
            lo, hi = (-100, ridge) if side < 0 else (ridge, 100)
            half = box(lo,-100,hi,100) if axis == 0 else box(-100,lo,100,hi)
            region = clip.intersection(half)
            for shell, roof in ((footprint, False), (eaves, True)):
                cut = shell.intersection(region)
                for part in getattr(cut, 'geoms', [cut]):
                    if part.area < .001:
                        continue
                    path = list(orient(part).exterior.coords)
                    if roof:
                        for tri in constrained_delaunay_triangles(part).geoms:
                            top = [(*p,height(p)) for p in list(orient(tri).exterior.coords)[:-1]]
                            local.poly(top, "roof_asphalt", ROOF if pitch else "#474743")
                            local.poly([(x,y,z-.14) for x,y,z in reversed(top)], "wood", TRIM)
                    for a,c in zip(path,path[1:]):
                        if math.dist(a,c) < .005:
                            continue
                        mid = tuple((x+y)/2 for x,y in zip(a,c))
                        h,k = height(a),height(c)
                        if roof:
                            if abs(mid[axis]-ridge) > .001 and shell.boundary.distance(Point(mid)) < .001:
                                local.poly([(*a,h-.14),(*c,k-.14),(*c,k),(*a,h)],'wood',TRIM)
                            continue
                        # Close changes in roof level along the party walls.
                        if footprint.boundary.distance(Point(mid)) > .001:
                            if abs(mid[axis]-ridge) > .001 :
                                dx,dy = (a[1]-c[1]),(c[0]-a[0])
                                def inset(p,z):
                                    t = .012/math.dist(a,c)
                                    return (p[0]+t*dx,p[1]+t*dy,z)
                                local.poly([inset(a,-1.2),inset(c,-1.2),inset(c,k-.08),inset(a,h-.08)],SLOT,WALL)
                            continue
                        edge = min(range(len(ring)), key=lambda i: math.dist(ring[i],mid)+math.dist(mid,ring[i-1])-math.dist(ring[i],ring[i-1]))-1
                        edge %= len(ring)
                        base = min(h,k)-.1
                        color = shade(WALL, 1-.018*(edge%3))
                        def elevation(f,L):
                            openings = []
                            if L > 1.85 and base > 2.19:
                                count = max(1,round(L/SPACING))
                                for j,x in enumerate(bays(L,count)):
                                    door = edge in ENTRIES and j % PERIOD == 0 and mid[0] < ridge
                                    if door:
                                        openings.append(W(x,1.06,.1,2.2,door=True,leaf=LEAF,depth=.21))
                                        if not lod:
                                            bx(f,x-.8,x+.8,-.04,.85,-.24,.1,'#918979','concrete','')
                                            if base > 2.95:
                                                bx(f,x-.96,x+.96,-.05,PROJ,2.57,2.72,TRIM,'wood','')
                                                bx(f,x-1,x+1,-.06,PROJ+.05,2.72,2.8,LEAF,'metal','')
                                            if L/count>2.25:
                                                lamp(f,x+.79,1.78)
                                    else:
                                        openings.append(W(x,min(WIDTH,L/count-.58),.83,2.15,depth=.15,
                                                          frame=TRIM,bars=BARS,head=None))
                                    if base > 4.4 and UPPER:
                                        z = min(base-.25,5.2)
                                        openings.append(W(x,1.12,z-1.33,z,frame=TRIM,depth=.14,bars=(1,1),head=None))
                            wall(f,L,-1.2,base,color,openings,lod,SLOT)
                            if not lod and L>2.5:
                                bx(f,.055,.15,-.04,.035,.05,base-.09,TRIM,'wood')
                                if edge in SERVICE:
                                    bx(f,L-.24,L-.14,-.03,.09,.15,base-.02,'#64635d','metal')
                                    bx(f,L-.48,L-.25,0,.13,.97,1.36,'#787977','metal')
                        face(local,a,c,elevation)
                        if abs(h-k)>.001:
                            local.poly([(*a,base),(*c,base),(*c,k-.085),(*a,h-.085)],SLOT,color)
    # Paired sash windows above the lower additions and a louvred attic vent.
    for sign,plane in [(1,-5.64),(-1,5.43)]:
        end = Mesh()
        for x in ((.04,2.35) if sign==1 else (-2.6,-.3,1.95)):
            bx(end,x-.58,x+.58,-.025,.035,4.04,5.58,TRIM,"wood")
            bx(end,x-.47,x+.47,.035,.054,4.15,5.47,"#334451","glass")
            bx(end,x-.025,x+.025,.054,.075,4.15,5.47,TRIM,"wood")
            bx(end,x-.47,x+.47,.054,.087,4.78,4.84,TRIM,"wood")
            bx(end,x-.67,x+.67,-.02,.18,3.97,4.06,TRIM,"wood","")
        bx(end,-.35,.35,-.02,.03,7.45,8.25,LEAF,"wood")
        for j in range(7):
            z=7.5+.1*j
            bx(end,-.33,.33,.03,.085,z,z+.04,TRIM,"wood")
        local.add(end,at=(0,plane,0),yaw=0 if sign==1 else math.pi)
    m.add(local,yaw=math.radians(ANGLE))
