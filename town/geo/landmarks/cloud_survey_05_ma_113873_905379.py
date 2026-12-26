"""Connected residential ranges set back from Roosevelt Street in Hadley.

MEASURED: the unequal west and east gables, recessed porch roof and low
north link from the survey scan and footprint.
FOUND: Spring 2025 MassGIS imagery shows pale standing-seam roof sheets,
two flues, and the branch of the drive south and east of the building.
INFERRED: the south entrance and west porch approach from the driveway.
MADE UP: clapboard, openings, and trim. LOOKS UNPROVEN below the roof.
"""
import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, offset, q, turned, uv, wall
from cloud_survey_05_common import casing, entrance, mitred_stations, overhang

NAME = 'cloud_survey_05_ma_113873_905379'
IDS = ['ma-113873_905379']
ANGLE = math.degrees(.022)
ROOF = '#d1d2cc'
PORCH = '#a4a79b'
CLAPBOARD = '#cfc4a5'
WEST = '#9fa88a'
EAST = '#aebec0'
TRIM = '#eee7d5'
GRADE = [-.27,-.23,.05,-.20,-.13,-.25,-.09,.01,-.13,-.06,-.60,-1.02,-1.04,-.87,-.74,-.75,-.57,-.55,-.38,-.44]
GLASS = '#414b4a'
FOUNDATION = '#a6a197'

# Rectangular roof domains are clipped to the survey ring. Each tuple
# has its two bounds in each direction and a height plane z = ay + b.
ROOFS = [
    ((-22,-3,-11.2,.28), .43, 4.923, PORCH),
    ((-22,.28,-11.2,3.81), .657, 6.461, ROOF),
    ((-22,3.81,-11.2,8), -.666, 11.503, ROOF),
    ((-11.2,-3,1.58,1.96), .225, 4.12, PORCH),
    ((-11.2,1.96,1.58,4.617), .639, 5.071, ROOF),
    ((-11.2,4.617,2.04,8), -.644, 10.995, ROOF),
    ((-4.52,7.73,-.89,9.3), -.25, 6.40, PORCH),
    ((1.58,-11,17,-4.392), .672, 11.413, ROOF),
    ((1.58,-4.392,17,2.51), -.640, 5.650, ROOF),
    ((1.58,2.51,6,8), -.439, 5.198, PORCH),
    ((-23,-12,18,10), 0., 4.11, PORCH),
]

# Record edge, position along that edge, width, sill, lintel, door.
OPENINGS = {
    1: [(4.0,1.04,3.8,5.25,False),(8.3,1.05,3.8,5.25,False),
        (12.5,1.04,3.8,5.25,False),(4.0,1.12,1.05,2.55,False),
        (8.3,1.12,1.05,2.55,False),(12.5,1.12,1.05,2.55,False)],
    2: [(2.1,1.10,.92,2.50,False),(5.4,1.10,3.62,5.08,False)],
    5: [(1.48,1.05,.06,2.16,True),(4.25,1.24,.87,2.43,False)],
    7: [(1.60,1.12,.84,2.35,False)],
    9: [(2.5,1.26,1.06,2.58,False),(5.55,1.0,-.10,2.0,True),
        (8.55,1.20,.91,2.43,False),(2.53,.93,3.65,5.00,False),
        (5.55,.93,3.65,5.00,False),(8.55,.93,3.65,5.00,False)],
    10: [(7.7,1.42,.32,1.95,False)],
    11: [(3.65,1.10,-.55,1.55,True),(6.52,1.48,.24,1.90,False),
         (10.25,1.48,.24,1.90,False),(13.25,1.08,.51,1.90,False)],
    12: [(2.8,1.36,.34,1.88,False),(6.8,1.08,-.45,1.65,True),
         (10.05,1.30,.42,1.98,False)],
    13: [(3.2,1.23,.43,2.07,False),(7.3,1.18,.54,2.09,False)],
}


def roof_faces(m, plan):
    remaining = plan
    faces = []
    for bounds, a, b, color in ROOFS:
        region = box(*bounds)
        section = remaining.intersection(region)
        remaining = remaining.difference(region)
        for area in getattr(section,'geoms',(section,)):
            if area.geom_type != 'Polygon' or area.area < .001:
                continue
            area = orient(area)
            faces.append((area,a,b,color))
            for tri in constrained_delaunay_triangles(area).geoms:
                if tri.area > .00015:
                    p = list(orient(tri).exterior.coords)[:-1]
                    m.poly([(x,y,a*y+b) for x,y in p], 'roof_seam', color)
    return faces


def close_roof_steps(m, faces, plan):
    for high,a,b,roof_color in faces:
        for low,c,d,_ in faces:
            if high is low:
                continue
            joint = high.boundary.intersection(low.buffer(.002))
            for line in getattr(joint,'geoms',(joint,)):
                if line.geom_type != 'LineString':
                    continue
                coords = list(line.coords)
                for start,end in zip(coords,coords[1:]):
                    dx,dy = end[0]-start[0],end[1]-start[1]
                    length = math.hypot(dx,dy)
                    x,y = (start[0]+end[0])/2,(start[1]+end[1])/2
                    if length < .025 or plan.boundary.distance(Point(x,y)) < .019:
                        continue
                    gap_start = (a-c)*start[1]+b-d
                    gap_end = (a-c)*end[1]+b-d
                    if max(gap_start,gap_end) < .025:
                        continue
                    if min(gap_start,gap_end) < 0:
                        frac = gap_start/(gap_start-gap_end)
                        crossing = (start[0]+frac*dx,start[1]+frac*dy)
                        start,end = (crossing,end) if gap_start < 0 else (start,crossing)
                        dx,dy = end[0]-start[0],end[1]-start[1]
                        length = math.hypot(dx,dy)
                        if length < .025:
                            continue
                        x,y = (start[0]+end[0])/2,(start[1]+end[1])/2
                    if not high.contains(Point(x-.002*dy/length,y+.002*dx/length)):
                        start,end = end,start
                    p = [(*start,c*start[1]+d),(*end,c*end[1]+d)]
                    for xy in (end,start):
                        if (a-c)*xy[1]+b-d > .002:
                            p.append((*xy,a*xy[1]+b))
                    if len(p) >= 3:
                        color = WEST if x < -11.2 else CLAPBOARD
                        m.poly(p,'wood',color)
                    if x < -11.2 and abs(y-.28) < .012 and abs(dy) < .003 and length > .12:
                        along_x = (end[0]-start[0])/length
                        outer = [(u,v-.36*along_x) for u,v in (start,end)]
                        overhang(m,(start,end),outer,lambda xy:a*xy[1]+b,roof_color,TRIM)


def draw(m, record, lod, pieces):
    ring = uv(record['ring'],ANGLE)
    plan = orient(Polygon(ring))
    faces = roof_faces(m,plan)
    close_roof_steps(m,faces,plan)
    projected = offset(ring,.36)

    for i,(p,t) in enumerate(zip(ring,ring[1:]+ring[:1])):
        line = LineString([p,t])
        cuts = [0.]
        for at in sorted(line.project(Point(v)) for face_,_,_,_ in faces
                         for v in face_.exterior.coords if line.distance(Point(v)) < .004):
            if at-cuts[-1] > .025 and line.length-at > .025:
                cuts.append(at)
        cuts.append(line.length)

        def facet(left,right):
            mid = line.interpolate((left+right)/2)
            return max(((a,b,c) for area,a,b,c in faces if area.distance(mid) < .009),
                       key=lambda ab:ab[0]*mid.y+ab[1])

        def facade(f,length):
            facets = [facet(left,right) for left,right in zip(cuts,cuts[1:])]
            heights = [lambda xy,a=a,b=b:a*xy[1]+b for a,b,_ in facets]
            projected_cuts = mitred_stations(line,cuts,projected[i],
                                             projected[(i+1)%len(ring)],heights)
            for at in (0.,length):
                if not lod and i in (2,4,6,9,11,12):
                    point = line.interpolate(at)
                    roof = max(a*point.y+b for area,a,b,_ in faces if area.distance(point)<.012)
                    lo,hi = (.012,.102) if at == 0 else (length-.102,length-.012)
                    bx(f,lo,hi,.003,.035,-1.25,roof-.14,TRIM,'wood')
            for k,(left,right) in enumerate(zip(cuts,cuts[1:])):
                mid = line.interpolate((left+right)/2)
                color = WEST if mid.x < -11.2 else EAST if i in (10,11,12,13,14) else CLAPBOARD
                inner = [line.interpolate(x).coords[0] for x in (left,right)]
                height = heights[k]
                zl,zr = (height(xy) for xy in inner)
                overhang(m,inner,projected_cuts[k:k+2],height,facets[k][2],TRIM)
                cap = min(zl,zr)-.05
                ops = [W(x-left,w,z0,z1,door=door,frame=TRIM,leaf='#38594f',
                         glass=GLASS,bars=(1,0),depth=.16,head=None,sill=False)
                       for x,w,z0,z1,door in OPENINGS.get(i,())
                       if left+.12 < x-w/2 and x+w/2 < right-.12 and z1 < cap-.1]
                part = type(f)()
                wall(part,right-left,-1.34,cap,color,ops,lod,'wood')
                f.add(part,at=(left,0,0))
                f.poly([(left,0,cap),(right,0,cap),(right,0,zr),(left,0,zl)],'wood',color)
                if lod:
                    continue
                for o in ops:
                    casing(f,left+o['x0'],left+o['x1'],o['z0'],o['z1'],TRIM,o.get('door',False))
                last = left
                for o in sorted((o for o in ops if o.get('door')),key=lambda o:o['x0']):
                    x0,x1 = left+o['x0'],left+o['x1']
                    q(f,last,x0,-1.34,.23,.02,FOUNDATION,'concrete')
                    grade = GRADE[i]+(GRADE[(i+1)%len(ring)]-GRADE[i])*(x0+x1)/(2*length)
                    entrance(f,x0,x1,o['z0'],o['z1'],grade,TRIM,FOUNDATION,hood=i in (5,9,11,12))
                    if i == 9:
                        bx(f,x1+.43,x1+.56,.02,.13,2.05,2.28,'#544f45','metal')
                        bx(f,x1+.45,x1+.54,.12,.15,2.08,2.23,'#bdad82','glass','b')
                    last = x1
                q(f,last,right,-1.34,.23,.02,FOUNDATION,'concrete')
        face(m,p,t,facade)
    for x,y,z in ((-17.2,3.10,8.44),(-6.2,4.02,7.64)):
        m.box(x-.22,x+.22,y-.22,y+.22,z-.28,z+.37,'brick','#846f5d','d')
        if not lod:
            m.box(x-.26,x+.26,y-.26,y+.26,z+.37,z+.44,'stone','#adab9b','d')


draw.angle = ANGLE
build = turned(draw)
