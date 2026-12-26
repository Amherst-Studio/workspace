"""Roadside connected ranges on Mount Warner Road, Hadley.

MEASURED: roof slopes on two axes, east and west front roof heights,
rear lean-to, and perimeter grade from the laser and ground surveys.
FOUND: MassGIS 2025 shows the same two street gables, north range and
turnaround, pale front sheets, darker back panels, and two flues.
INFERRED: entrances face the paved south approach, with a work door
on the west grade. The state inventory documents mixed historic use.
MADE UP: most doors and sash, trim, and siding. LOOKS UNPROVEN.
"""
import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, offset, q, turned, uv, wall
from cloud_survey_05_common import casing, entrance, mitred_stations, overhang

NAME = 'cloud_survey_05_ma_113516_903551'
IDS = ['ma-113516_903551']
ROAD = .433
REAR = .102
PALE = '#cfd1cc'
BLUE_GRAY = '#b1bcb8'
SIDING = '#aab49c'
HOUSE = '#9b7863'
TRIM = '#efe3cd'
BASE = '#aaa497'
GLASS = '#475451'

# End elevations at the original perimeter vertices, in survey order.
GRADE = [-3.09,-3.58,-3.34,-1.74,-.34,.39,-.03,-.02,-.07,.17,-.54,-1.97,-2.14,-2.94]


def zone(plan, angle, bounds, plane, color):
    """Clip a fitted plane's domain to the record, in the road frame."""
    change = math.degrees(ROAD-angle)
    points = list(box(*bounds).exterior.coords)[:-1]
    area = plan.intersection(Polygon(uv(points,change)))
    a,b,c = plane
    cos,sin = math.cos(ROAD-angle),math.sin(ROAD-angle)
    return area,(a*cos+b*sin,-a*sin+b*cos,c),color


def draw(m, b, lod, pieces):
    ring = uv(b['ring'],math.degrees(ROAD))
    plan = orient(Polygon(ring))
    home_s=(-.033,.684,22.003)
    home_n=(.022,-.691,1.365)
    shop_s=(-.009,.665,14.354)
    shop_n=(-.008,-.655,1.427)
    east_s=(.025,.651,13.360)
    east_n=(-.022,-.632,.666)
    barn_w=(.599,.001,4.811)
    barn_e=(-.599,-.026,9.905)
    link_w=(.625,.007,4.607)
    link_e=(-.654,.001,8.333)
    regions = [
        (ROAD,(-27,-21,-14.41,-11.00),home_s,PALE,home_n),
        (ROAD,(-27,-21,-15.10,-11.00),home_n,PALE,home_s),
        (ROAD,(-15.2,-14.3,-14.41,-11.00),(.04,-.52,.8),'#aeb0a6',None),
        (ROAD,(-16,-14.1,-3.06,-5.75),shop_s,PALE,shop_n),
        (ROAD,(-16,-14.1,-3.06,-5.75),shop_n,PALE,shop_s),
        (ROAD,(-3.06,-14.2,11.2,-6.16),east_s,PALE,east_n),
        (ROAD,(-3.06,-14.2,11.2,-6.16),east_n,PALE,east_s),
        (REAR,(-2,21.47,10.2,29),(.010,-.310,10.396),'#b7c1bc',None),
        (REAR,(-2,7.56,10.2,21.47),barn_w,BLUE_GRAY,barn_e),
        (REAR,(-2,7.56,10.2,21.47),barn_e,BLUE_GRAY,barn_w),
        (REAR,(-2,-9.8,7.7,7.56),link_w,PALE,link_e),
        (REAR,(-2,-9.8,7.7,7.56),link_e,PALE,link_w),
        (ROAD,(-27,-25,20,29),(0,0,4.40),PALE,None),
    ]
    remaining = plan
    faces = []
    for angle,bounds,plane,color,counter in regions:
        area, coeff, color = zone(remaining,angle,bounds,plane,color)
        if counter is not None and not area.is_empty:
            _, other, _ = zone(remaining,angle,bounds,counter,color)
            a,d,c = (x-y for x,y in zip(coeff,other))
            mag = a*a+d*d
            x,y = -a*c/mag,-d*c/mag
            ridge = LineString([(x-100*d,y+100*a),(x+100*d,y-100*a)])
            sections = [part for poly in getattr(area,"geoms",(area,))
                        if poly.geom_type == "Polygon" for part in split(poly,ridge).geoms]
            area = unary_union([part for part in sections
                                if a*part.representative_point().x + d*part.representative_point().y + c < 0])
        remaining = remaining.difference(area)
        a,b,c = coeff
        for patch in getattr(area,'geoms',(area,)):
            if patch.geom_type != 'Polygon' or patch.area < .001:
                continue
            patch = orient(patch)
            faces.append((patch,coeff,color))
            for tri in constrained_delaunay_triangles(patch).geoms:
                if tri.area > .00015:
                    m.poly([(x,y,a*x+b*y+c) for x,y in list(orient(tri).exterior.coords)[:-1]],
                           'roof_seam',color)

    # Cap gable ends that stand above a neighbouring room or roof apron.
    def height(coeff,p):
        a,b,c = coeff
        return a*p[0]+b*p[1]+c

    for upper,hi,_ in faces:
        for lower,lo,_ in faces:
            if upper is lower:
                continue
            joint = upper.boundary.intersection(lower.buffer(.002))
            for line in getattr(joint,'geoms',(joint,)):
                if line.geom_type != 'LineString':
                    continue
                pts = list(line.coords)
                for p,t in zip(pts,pts[1:]):
                    dx,dy = t[0]-p[0],t[1]-p[1]
                    dist = math.hypot(dx,dy)
                    x,y = (p[0]+t[0])/2,(p[1]+t[1])/2
                    if dist < .025 or plan.boundary.distance(Point(x,y)) < .02:
                        continue
                    gap_start = height(hi,p)-height(lo,p)
                    gap_end = height(hi,t)-height(lo,t)
                    if max(gap_start,gap_end) < .032:
                        continue
                    if min(gap_start,gap_end) < 0:
                        frac = gap_start/(gap_start-gap_end)
                        crossing = (p[0]+frac*dx,p[1]+frac*dy)
                        p,t = (crossing,t) if gap_start < 0 else (p,crossing)
                        dx,dy = t[0]-p[0],t[1]-p[1]
                        dist = math.hypot(dx,dy)
                        if dist < .025:
                            continue
                        x,y = (p[0]+t[0])/2,(p[1]+t[1])/2
                    if not upper.contains(Point(x-.003*dy/dist,y+.003*dx/dist)):
                        p,t = t,p
                    p0,t0 = height(lo,p),height(lo,t)
                    p1,t1 = height(hi,p),height(hi,t)
                    panel = [(*p,p0),(*t,t0)]
                    if t1-t0 > .003:
                        panel.append((*t,t1))
                    if p1-p0 > .003:
                        panel.append((*p,p1))
                    if len(panel)>2:
                        m.poly(panel,'wood',HOUSE if x<-14.6 else SIDING)

    # Positions along the surveyed faces. The paved forecourt serves the
    # south rooms, while the lower north range meets the field grade.
    entries = {
        0: [(9.1,1.0,-.20,1.10,False),(15.0,1.05,-.12,1.16,False)],
        1: [(5.7,2.8,-3.15,-.83,True)],
        2: [(8.7,1.0,-.15,1.18,False),(17.0,1.14,-.16,1.20,False),
            (27.5,1.15,.13,1.47,False)],
        3: [(4.6,1.2,.48,1.86,False)],
        5: [(3.5,1.22,1.04,2.50,False),(7.7,1.10,4.4,5.88,False)],
        6: [(2.0,1.1,1.12,2.55,False),(6.3,1.1,1.13,2.56,False),
            (2.0,1.1,4.55,6.00,False),(6.3,1.1,4.55,6.00,False)],
        7: [(2.28,1.11,.96,2.48,False),(5.85,1.04,.13,2.23,True),
            (9.45,1.12,.96,2.48,False),(2.28,1.04,4.49,5.84,False),
            (5.85,1.04,4.49,5.84,False),(9.45,1.04,4.49,5.84,False)],
        9: [(3.0,1.34,.91,2.36,False),(6.56,1.04,.14,2.24,True),
            (11.7,1.25,.74,2.20,False),(16.65,1.15,.66,2.12,False),
            (21.00,1.14,.62,2.08,False)],
        10: [(4.2,1.23,.35,1.79,False)],
        12: [(4.5,1.2,-.65,.72,False),(8.9,1.12,-.50,.96,False)],
    }
    projected = offset(ring,.36)
    for i,(p,t) in enumerate(zip(ring,ring[1:]+ring[:1])):
        line=LineString([p,t])
        cuts=[0.]
        for x in sorted(line.project(Point(v)) for area,_,_ in faces
                        for v in area.exterior.coords if line.distance(Point(v)) < .004):
            if x-cuts[-1] > .028 and line.length-x > .028:
                cuts.append(x)
        cuts.append(line.length)
        g0,g1 = GRADE[i],GRADE[(i+1)%len(ring)]
        color = HOUSE if i in (5,6,7,8) else SIDING

        def facet(start,end):
            mid = line.interpolate((start+end)/2)
            return max(((coef,c) for a,coef,c in faces if a.distance(mid)<.010),
                       key=lambda item:height(item[0],(mid.x,mid.y)))

        def facade(f,length):
            facets = [facet(a,b) for a,b in zip(cuts,cuts[1:])]
            heights = [lambda xy,coeff=coef:height(coeff,xy) for coef,_ in facets]
            projected_cuts = mitred_stations(line,cuts,projected[i],
                                             projected[(i+1)%len(ring)],heights)
            for k,(start,end) in enumerate(zip(cuts,cuts[1:])):
                ga = g0+(g1-g0)*start/length
                gc = g0+(g1-g0)*end/length
                inner = [line.interpolate(x).coords[0] for x in (start,end)]
                roof_height = heights[k]
                za,zc = (roof_height(xy) for xy in inner)
                overhang(m,inner,projected_cuts[k:k+2],roof_height,facets[k][1],TRIM)
                cap = min(za,zc)-.045
                floor = max(ga,gc)-.23
                ops = [W(x-start,w,z0,z1,door=door,frame=TRIM,leaf='#3e555a',
                         glass=GLASS,bars=(1,0),head=None,depth=.16,sill=False)
                       for x,w,z0,z1,door in entries.get(i,())
                       if start+.1<x-w/2 and x+w/2<end-.1 and floor < z0 and z1 < cap-.02]
                part = type(f)()
                wall(part,end-start,floor,cap,color,ops,lod,'wood')
                f.add(part,at=(start,0,0))
                f.poly([(start,0,ga-.34),(end,0,gc-.34),(end,0,floor),(start,0,floor)],
                       'concrete',BASE)
                f.poly([(start,0,cap),(end,0,cap),(end,0,zc),(start,0,za)],'wood',color)
                if lod:
                    continue
                for o in ops:
                    casing(f,start+o['x0'],start+o['x1'],o['z0'],o['z1'],TRIM,o.get('door',False))
                for o in (o for o in ops if o.get('door')):
                    x0,x1,z = start+o['x0'],start+o['x1'],o['z0']
                    grade = g0+(g1-g0)*(x0+x1)/(2*length)
                    entrance(f,x0,x1,z,o['z1'],grade,TRIM,BASE,hood=i in (7,9))
                    if i in (7,9):
                        bx(f,x1+.17,x1+.30,.017,.124,z+2.0,z+2.22,'#655c4a','metal')
        face(m,p,t,facade)
    for x,y,z in ((-21.0,-16.2,11.50),(-8.1,-10.4,7.52)):
        m.box(x-.24,x+.24,y-.23,y+.23,z-.28,z+.36,'brick','#886e58','d')
        if not lod:
            m.box(x-.28,x+.28,y-.28,y+.28,z+.36,z+.43,'stone',BASE,'d')


draw.angle = math.degrees(ROAD)
build = turned(draw)
