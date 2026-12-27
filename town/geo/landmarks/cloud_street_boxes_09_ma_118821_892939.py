"""MacDonald Avenue solar ranch
MEASURED 2024 lidar and survey outline.
FOUND Long light grey gable with a large dark solar array on its west slope. The west projection is driveway in the aerial and ground in the scan. Joined the two measured wall ends across it. The narrow east bump is retained. https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
INFERRED use and entrance orientation.
MADE UP all facade details and finishes.
"""
NAME = 'cloud_street_boxes_09_ma_118821_892939'
IDS = ['ma-118821_892939']
ANGLE = -7.52
WALL = '#638599'
ROOF = '#a9b0ad'
TRIM = '#e2e3d8'
LEAF = '#753e33'
SLOT = 'clapboard'
ENTRIES = [2, 9]
SERVICE = [0, 5]
SPACING = 3.1
PERIOD = 7
WIDTH = 1.46
PROJ = 0.94
UPPER = False
BARS = (1, 1)
# Plan limits, cross-slope coordinate, ridge coordinate, elevation and rise/run
SECTIONS = [
    ((-12, -12, 12, 12), 0, 2.42, 4.81, 0.342),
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
    # The mapped projection crosses open driveway.
    del ring[3:5]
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
                                    door = edge in ENTRIES and j % PERIOD == 0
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
    # Modules follow the west pitch, separated by narrow aluminium rails.
    def array_panel(a,b,c,d,lift,color,slot):
        local.poly([(x,y,4.81+.342*(x-2.42)+lift)
                    for x,y in [(a,c),(b,c),(b,d),(a,d)]],slot,color)
    array_panel(-1.72,1.94,-7.23,7.95,.075,'#8d969b','metal')
    for row in range(9):
        for col in range(3):
            u,v = -1.67+1.19*col,-7.17+1.68*row
            array_panel(u,u+1.14,v,v+1.62,.1,'#263d49','glass')
    m.add(local,yaw=math.radians(ANGLE))
