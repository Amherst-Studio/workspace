"""Cohan Dormitory, Amherst College campus. LOOKS UNPROVEN at ground level.

MEASURED: town footprint, low eaves and clipped ridges from the scan.
FOUND: OpenStreetMap identifies Cohan Dormitory. MassGIS imagery shows
the offset wings, approach recesses and rooftop skylights.
INFERRED: institutional brick and sash appropriate to the 1916 record.
MADE UP: all unverified opening positions, construction colors and hardware.
"""

from pathlib import Path
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from cloud_common import square, slope, tile
from cloud_downtown_2_common import Body, W_, E_, N_, S_, stand, lamp, spout, cells
from old_campus_common import W, bays, turned, uv

NAME = 'cloud_survey_44_toa_9210'
IDS = ['toa-9210']
ROOF = '#687375'
BRICK = '#996351'
STONE = '#d0c5ac'
GLASS = '#3d4d50'
GRADE = {
    0: (-1.18,-1.21), 1: (-1.21,-1.18,-1.15), 2: (-1.15,-1.17),
    3: (-1.17,-1.16), 4: (-1.16,-1.15,-.58), 5: (-.58,-.69),
    6: (-.69,-.98), 7: (-.98,-.91), 8: (-.91,-.62,.13,1.19),
    9: (1.19,2.01), 10: (2.01,1.70), 11: (1.70,1.81,1.65),
    12: (1.65,1.93), 13: (1.93,1.07), 14: (1.07,-.21,-.88),
    15: (-.88,-1.21), 16: (-1.21,-1.29), 17: (-1.29,-1.21),
    18: (-1.21,-1.32,-1.37,-1.31), 19: (-1.31,-1.18),
}


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], draw.angle))
    outline = Polygon(ring)
    grade = slope(ring, GRADE)

    def roof_part(x0,x1,y0,y1,planes,cap=13.12):
        return Body(outline.intersection(box(x0,y0,x1,y1)),
                    [*planes,(0,0,cap)],slot='roof_slate',color=ROOF,
                    trim=STONE,thick=0)

    bodies = [
        roof_part(-20,-12.10,-14,4.5,[W_(-19.49,9.85,.90),E_(-12.10,9.87,.87)],13.03),
        roof_part(-9.28,-1.58,-4.2,14,[W_(-9.27,9.35,1.02),E_(-1.59,9.48,1.04)],13.08),
        roof_part(12.15,20,-5.0,14,[W_(12.16,9.61,1.01),E_(19.50,9.43,.98)],13.04),
        roof_part(1.57,8.91,-14,2.1,[W_(1.59,9.44,1.01),E_(8.89,8.98,.98)],12.76),
        roof_part(-9.31,19.60,-2.30,9.55,[N_(9.53,9.52,.91),S_(-2.30,9.62,1.05)]),
        roof_part(-19.6,8.94,-9.72,2.26,[N_(2.23,9.48,.91),S_(-9.70,9.46,1.00)]),
    ]
    zones = tile(ring,[],('building',0,dict(bodies=bodies)))

    def facade(zone, nb, length, side, p0, p1):
        mx,my = ((u+v)/2 for u,v in zip(p0,p1))
        g = grade(mx,my)
        entry = (side == 'N' and 9.45 < my < 9.61 and length > 10
                 or side == 'S' and -9.8 < my < -9.6 and length > 10)
        windows = []
        xs = bays(length,max(1,round(length/2.5)),.22)
        for x in xs:
            if length < 2.1:
                break
            t = x/length
            gx = grade(p0[0]+t*(p1[0]-p0[0]),p0[1]+t*(p1[1]-p0[1]))
            for z in (.67,3.56,6.52):
                if z < gx+.27 or entry and z < g+2.55 and abs(x-length/2)<1.55:
                    continue
                windows.append(W(x,1.02,z,z+1.45,bars=(1,2),frame=STONE,
                                 depth=.20,glass=GLASS,head='flat',sill=True))
        if entry:
            windows.append(W(length/2,1.75,g+.15,g+2.45,door=True,
                             frame=STONE,leaf='#4e4c42',glass=GLASS,depth=.26))

        def detail(f, length, fitted):
            if lod or nb is not None:
                return
            if length > 6:
                spout(f,length-.28,color='#9f9c90')
            if entry:
                for x in (length/2-1.24,length/2+1.24):
                    lamp(f,x,g+2.15)

        return dict(color=BRICK,slot='brick',ops=windows,
                    base=(min(g+.5,1.2),'stone','#a8a08d'),extra=detail)

    stand(mesh,zones,lod,-1.48,facade,cope=STONE,g=grade)
    # Close the vertical returns where a tall wing meets a lower roof.
    for body, plane, polygon in cells(bodies):
        polygon = orient(polygon)
        for boundary in (polygon.exterior,*polygon.interiors):
            points = list(boundary.coords)
            for a,b in zip(points,points[1:]):
                length = math.dist(a,b)
                mid = Point((a[0]+b[0])/2,(a[1]+b[1])/2)
                if length < .06 or body.poly.boundary.distance(mid) > .002:
                    continue
                dx,dy = (b[1]-a[1])*.025/length,(a[0]-b[0])*.025/length
                outside = Point(mid.x+dx,mid.y+dy)
                if not outline.buffer(-.02).contains(outside):
                    continue
                adjacent = [other for other in bodies if other is not body and
                            other.poly.contains(outside)]
                if not adjacent:
                    continue
                high = [plane[0]*x+plane[1]*y+plane[2] for x,y in (a,b)]
                low = [max(other.z(x+dx,y+dy) for other in adjacent) for x,y in (a,b)]
                if sum(high) - sum(low) < .09:
                    continue
                low = [min(h,l) for h,l in zip(high,low)]
                panel = [(*a,low[0]),(*b,low[1]),(*b,high[1]),(*a,high[0])]
                mesh.poly(list(dict.fromkeys(panel)),'brick',BRICK)
    for x,y in ((-2.0,4.9),(-2.9,-4.2)):
        mesh.box(x-1.58,x+1.58,y-.45,y+.45,13.06,13.24,'metal_panel','#a9aead','d')
        mesh.box(x-1.42,x+1.42,y-.35,y+.35,13.24,13.38,'glass','#667981','d')
        if not lod:
            for k in (-1,-.5,0,.5,1):
                mesh.box(x+k-.026,x+k+.026,y-.35,y+.35,13.38,13.42,
                         'metal_panel','#b9bfbe','d')


draw.angle = -1.1
build = turned(draw)
