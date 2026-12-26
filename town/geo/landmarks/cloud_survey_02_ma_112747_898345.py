"""Two cross gables and a lower central link on East Hadley Road.

Measured from the survey scan: transverse ridges, asymmetric slopes and
lower connecting roof. MassGIS confirms the dark gable roofs, contrasting
metal plane, and southwest solar array. The driveway reaches the northwest
side. Wall finishes, fenestration and entrance arrangement are inferred.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mesh import Mesh
from old_campus_common import W, bx, face, lamp, wall

NAME = 'cloud_survey_02_ma_112747_898345'
IDS = ['ma-112747_898345']
ANGLE = math.atan2(.86136, .50799)
C, S = math.cos(ANGLE), math.sin(ANGLE)
SIDING, TRIM = '#a39681', '#dbd9d2'
ASPHALT, METAL = '#49474a', '#777b7b'
GLASS = '#414c51'


def west(u, v):
    return 9.28 - max((-10.64-u)*1.04, (u+10.64)*.94)


def link(u, v):
    return 6.65 - max((-.53-v)*.92, (v+.53)*.55)


def east(u, v):
    return 8.59 - max((8.57-u)*.40, (u-8.57)*.88)


def patches(site):
    """Split a continuous crossing valley and the stepped southeast wing."""
    cuts = [((-10.64, -35), (-10.64, 35)), ((8.57, -35), (8.57, 35)),
            ((4.48, -35), (4.48, 35)), ((-35, -.53), (35, -.53))]
    for dv in (.92, -.55):
        # The southwest and center slopes meet where west(u, v) == link(u, v).
        intercept = 9.28 - .94*10.64 - 6.65 - .53*dv
        cuts.append(tuple(((intercept - dv*v)/.94, v) for v in (-35, 35)))
    cells = [site]
    for a, b in cuts:
        cells = [piece for cell in cells
                 for piece in split(cell, LineString([a, b])).geoms if piece.area > .001]
    return cells


def shape(u, v):
    if u >= 4.48:
        return east
    if u < -9:
        return west
    return west if west(u, v) > link(u, v) else link


def build(record, lod, mesh, pieces):
    model = Mesh()
    site = orient(Polygon([(C*x+S*y, -S*x+C*y) for x, y in record['ring']]), sign=1)
    cells = patches(site)
    cover = site.buffer(.36,join_style=2)
    edge_breaks = set()
    for cell in patches(cover):
        xy = list(orient(cell, sign=1).exterior.coords)
        p = cell.representative_point()
        plane = shape(p.x, p.y)
        color = METAL if plane is east and p.x < 8.57 else ASPHALT
        slot = 'roof_seam' if color == METAL else 'roof_asphalt'
        roof_ring = list(orient(cell.simplify(.0004), sign=1).exterior.coords)
        model.poly([(x, y, plane(x, y)) for x, y in roof_ring[:-1]], slot, color)
        for (x, y), (u, v) in zip(xy, xy[1:]):
            if abs(x-4.48) < .002 and abs(u-4.48) < .002:
                edge_breaks.update((y, v))
    for a, b in zip(sorted(edge_breaks), sorted(edge_breaks)[1:]):
        if b - a < .005 or not cover.covers(Point(4.48, (a+b)/2)):
            continue
        h = shape(4.47, (a+b)/2)
        model.poly([(4.48,b,h(4.48,b)),(4.48,a,h(4.48,a)),
                    (4.48,a,east(4.48,a)),(4.48,b,east(4.48,b))],
                   'clapboard', SIDING)

    # The roof planes project past the frame. Close the underside and the
    # fascia around the outside of the narrow eave band.
    for cell in patches(cover):
        p = cell.representative_point()
        plane = shape(p.x,p.y)
        band = cell.difference(site)
        regions = band.geoms if band.geom_type == 'MultiPolygon' else (band,)
        for region in regions:
            if region.geom_type != 'Polygon' or region.area < .002:
                continue
            ring = list(orient(region.simplify(.001),sign=1).exterior.coords)
            model.poly([(x,y,plane(x,y)-.14) for x,y in ring[-2::-1]],
                       'wood',TRIM)
            for (x,y),(u,v) in zip(ring,ring[1:]):
                mid = Point((x+u)/2,(y+v)/2)
                if cover.boundary.distance(mid) < .001 and math.hypot(u-x,v-y)>.005:
                    za,zb = plane(x,y),plane(u,v)
                    model.poly([(x,y,za-.14),(u,v,zb-.14),(u,v,zb),(x,y,za)],'paint',TRIM)

    perimeter = list(site.exterior.coords)
    for (x, y), (u, v) in zip(perimeter, perimeter[1:]):
        length = math.hypot(u-x, v-y)
        line = LineString([(x,y),(u,v)])
        points = {0., length}
        for cell in cells:
            for point in list(cell.exterior.coords)[:-1]:
                node = Point(point)
                if line.distance(node) < .001:
                    points.add(round(line.project(node), 6))
        points = sorted(points)
        spans = []
        for a, b in zip(points, points[1:]):
            if b-a < .005:
                continue
            p, q = line.interpolate(a), line.interpolate(b)
            mid = line.interpolate((a+b)/2)
            plane = shape(mid.x, mid.y)
            spans.append((a,b,plane(p.x,p.y),plane(q.x,q.y)))
        if not spans:
            continue
        lower = min(min(a,b) for _,_,a,b in spans)
        approach = x < -13.8 and u < -13.8

        def exterior(f, size):
            openings = []
            if approach:
                openings.append(W(size*.40,1.05,.04,2.14,door=True,frame=TRIM,glass=GLASS))
            if size > 4 and lower > 2.4:
                centers = (size*.16, size*.7) if approach else tuple(size*(j+.5)/max(1,int(size/3.7))
                                                            for j in range(max(1,int(size/3.7))))
                for center in centers:
                    openings.append(W(center,1.19,1.00,2.24,frame=TRIM,glass=GLASS,
                                      bars=(0,1),depth=.15,head=None,sill=False))
                    if lower > 5.1:
                        openings.append(W(center,1.19,3.84,4.93,frame=TRIM,glass=GLASS,
                                          bars=(0,1),depth=.15,head=None,sill=False))
            wall(f,size,-.40,-.02,'#85827a',slot='concrete')
            wall(f,size,-.02,lower,SIDING,openings,lod,slot='clapboard')
            for a,b,za,zb in spans:
                top = [(s,0,z) for s,z in ((b,zb),(a,za)) if z > lower+.001]
                if top:
                    f.poly([(a,0,lower),(b,0,lower),*top],'clapboard',SIDING)
            if not lod:
                for opening in openings:
                    if opening.get('door'):
                        continue
                    x0,x1,z0,z1 = (opening[key] for key in ('x0','x1','z0','z1'))
                    for x in (x0,x1):
                        bx(f,x-.025,x+.025,0,.023,z0,z1,TRIM,'wood')
                    for z in (z0,z1):
                        bx(f,x0-.035,x1+.035,0,.036,z-.032,z+.012,TRIM,'wood')
            if approach and not lod:
                bx(f,size*.4-.89,size*.4+.89,0,1.01,-.25,-.09,'#9b9388','concrete')
                bx(f,size*.4-.85,size*.4+.85,0,.72,-.09,.035,'#a29b90','concrete')
                bx(f,size*.4-.74,size*.4+.74,0,.69,2.22,2.36,TRIM,'wood')
                lamp(f,size*.4+.98,2.34)

        face(model,(x,y),(u,v),exterior)

    # Modules on the outside pitch of the southeast cross gable.
    for i in range(4):
        for j in range(8):
            x,y = 9.35+i*.89,-4.42+j*1.12
            panel = [(x,y),(x+.84,y),(x+.84,y+1.08),(x,y+1.08)]
            model.poly([(a,b,east(a,b)+.08) for a,b in panel],'metal_panel','#344653')
    mesh.add(model,yaw=ANGLE)
