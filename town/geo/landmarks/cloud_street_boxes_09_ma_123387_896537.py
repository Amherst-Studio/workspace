"""Channel Drive waterfront ranch
MEASURED 2024 lidar and survey outline.
FOUND The isolated lakeside roof between the turning drive and shoreline has the exact southwest return and long grey gable of the scan, despite the old box displacement. Drive on the north side. https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
INFERRED use and entrance orientation.
MADE UP all facade details and finishes.
"""
NAME = 'cloud_street_boxes_09_ma_123387_896537'
IDS = ['ma-123387_896537']
ANGLE = 29.54
WALL = '#899988'
ROOF = '#82847e'
TRIM = '#e4e0d2'
LEAF = '#60362b'
SLOT = 'clapboard'
ENTRIES = [2, 6]
SERVICE = [0, 4]
SPACING = 3.1
PERIOD = 9
WIDTH = 1.75
PROJ = 1.32
UPPER = False
BARS = (2, 1)
# Plan limits, cross-slope coordinate, ridge coordinate, elevation and rise/run
SECTIONS = [
    ((-6.35, -4.28, 20, 15), 1, 2.35, 5.23, 0.46),
    ((-20, -4.28, -6.35, 15), 1, -0.1, 4.15, 0.43),
    ((-20, -15, 20, -4.28), 0, -8.5, 3.86, 0.33),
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
    m.add(local,yaw=math.radians(ANGLE))
