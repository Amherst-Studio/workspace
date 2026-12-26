"""Lawrence Plain Road residence, 1935 according to the town record.

MEASURED: taller north gable, broad lower middle gable, small south wing.
FOUND: MassGIS 2023 and 2025 show the west approach, north roof step, east
lean-to, muted charcoal roof and middle stack.
INFERRED: cladding, entries, glazing and gutters. LOOKS UNPROVEN.
"""
import math
import os
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import bar, beam, done, door, lamp, slab, stoop, wall

NAME = "cloud_survey_25_ma_111371_896937"
IDS = ["ma-111371_896937"]
PALETTE = dict(wall="#8798a8", trim="#e1dacc", sash="#d9d6cb", door="#555956")
ROOF = "#72736f"


def polygons(g):
    return [p for p in getattr(g,"geoms",(g,)) if p.geom_type=="Polygon" and p.area>.001]


def height(plane,p):
    a,b,c = plane
    return a*p[0]+b*p[1]+c


def partition(wing,plane,other):
    a,b,c = (u-v for u,v in zip(plane,other))
    norm = a*a+b*b
    if norm < 1e-10:
        return [wing] if c<0 else []
    x,y = -a*c/norm,-b*c/norm
    line = LineString(((x-b*150,y+a*150),(x+b*150,y-a*150)))
    return [p for p in polygons(split(wing,line))
            if height(plane,p.representative_point().coords[0])
            <= height(other,p.representative_point().coords[0])]


def envelope(wing,planes):
    for plane in planes:
        regions = [wing]
        for other in planes:
            if other != plane:
                regions = [p for region in regions for p in partition(region,plane,other)]
        for region in regions:
            yield orient(region),plane


def band(a,b):
    return Polygon([(-32,a+.027*32),(32,a-.027*32),(32,b-.027*32),(-32,b+.027*32)])


def seam(mesh,high,low,line):
    a,b = line.coords[0],line.coords[-1]
    za,zb = height(high,a),height(high,b)
    la,lb = height(low,a),height(low,b)
    if max(za-la,zb-lb)<.016:
        return
    if min(za-la,zb-lb)<0:
        t = (za-la)/((za-la)-(zb-lb))
        p = tuple(x+t*(y-x) for x,y in zip(a,b))
        if za<la:
            a,za,la = p,height(high,p),height(high,p)
        else:
            b,zb,lb = p,height(high,p),height(high,p)
    mesh.poly([(*a,la),(*b,lb),(*b,zb),(*a,za)],"clapboard",PALETTE["wall"])


def build(record,lod,mesh,pieces):
    ring = record["ring"]
    footprint = Polygon(ring)
    east_limit = Polygon([(3.14,-25),(25,-25),(25,26),(2.02,26)])
    south = footprint.intersection(band(-30,-11.0))
    middle = footprint.intersection(band(-11.0,2.55))
    north = footprint.intersection(band(2.55,30))
    wings = (
        (south,((.4809,-.0135,3.7111),(-.465,.012,5.14),(.012,.48,11.45))),
        (middle,((.4127,-.0187,6.3398),(-.421,.018,5.94))),
        (north.difference(east_limit),((.8005,-.0358,10.773),(-.42,-.022,7.10))),
        (north.intersection(east_limit),((-.3859,.0187,4.9751),)),
    )
    panels = [(p,plane) for wing,planes in wings for part in polygons(wing)
              for p,plane in envelope(part,planes)]
    for panel,plane in panels:
        mesh.poly([(*p,height(plane,p)) for p in panel.exterior.coords[:-1]],
                  "roof_asphalt",ROOF)
        for a,b in zip(panel.exterior.coords,list(panel.exterior.coords)[1:]):
            segment = LineString((a,b))
            if segment.length<.02 or footprint.boundary.distance(segment.interpolate(.5,normalized=True))<.001:
                continue
            stops = sorted({0.,segment.length,*(segment.project(Point(p)) for other,_ in panels
                              for p in other.exterior.coords if segment.distance(Point(p))<.002)})
            for lo,hi in zip(stops,stops[1:]):
                if hi-lo<.004:
                    continue
                q = segment.interpolate((lo+hi)/2)
                neighbor = next((other for p,other in panels if other!=plane and p.boundary.distance(q)<.002),None)
                if neighbor is not None:
                    seam(mesh,plane,neighbor,LineString((segment.interpolate(lo),segment.interpolate(hi))))

    doors = {6: (5.55,), 8: (.85,), 14: (10.0,)}
    windows = {1:[(2,3.2,1.2,2.5),(8.5,9.55,1.24,2.54),(5,6.1,4.6,5.89)],
               6:[(2.9,4.3,1.2,2.49),(8.3,9.6,1.2,2.49),(14.3,15.5,1.2,2.49)],
               12:[(2.6,3.75,1.1,2.4)],
               14:[(2.1,3.15,1.08,2.46),(7.0,8.1,1.12,2.49),(17.7,18.7,1.14,2.42)]}
    for i,a in enumerate(ring):
        b = ring[(i+1)%len(ring)]
        segment = LineString((a,b))
        stops = sorted({0.,segment.length,*(segment.project(Point(p)) for panel,_ in panels
                       for p in panel.exterior.coords if segment.distance(Point(p))<.002)})
        for lo,hi in zip(stops,stops[1:]):
            if hi-lo<.005:
                continue
            u,v = [segment.interpolate(t).coords[0] for t in (lo,hi)]
            midpoint = segment.interpolate((lo+hi)/2)
            plane = next(p for shape,p in panels if shape.distance(midpoint)<.002)
            ds = [x-lo for x in doors.get(i,()) if lo+.49<x<hi-.49]
            ws = [(l-lo,r-lo,z,h) for l,r,z,h in windows.get(i,()) if lo+.05<l<r<hi-.05]
            if i==14 and not ws and not ds and hi-lo>3.6 and min(height(plane,u),height(plane,v))>2.5:
                center = (hi-lo)/2
                ws = [(center-.53,center+.53,.97,2.25)]
            z0,z1=height(plane,u),height(plane,v)
            ws=[w for w in ws if w[3]<min(z0,z1)-.18]
            frame=wall(mesh,u,v,-.55,[(0,z0),(hi-lo,z1)],PALETTE,lod,
                       wins=ws,holes=[(x-.46,x+.46,.21,2.31) for x in ds],k=i)
            for x in ds:
                door(frame,x,.21,PALETTE,lod)
                if not lod:
                    stoop(frame,x,0,.21,-.12,1.27,lod)
                    if i==6:
                        slab(frame,[(x-.81,-.75,2.63),(x+.81,-.75,2.63),
                                    (x+.81,0,2.85),(x-.81,0,2.85)],ROOF,lod,t=.079,edge=PALETTE["trim"])
                        for bracket in (x-.62,x+.62):
                            beam(frame,(bracket,-.48,2.57),(bracket,-.04,2.34),.061,.073,PALETTE["trim"])
                    if x+.7<hi-lo:
                        lamp(frame,x+.64,2.3)
            if not lod:
                bar(frame,0,hi-lo,-.55,.13,0,.027,"#9b978a","concrete")
            if hi-lo>.10:
                beam(frame,(.025,-.146,z0-.065),(hi-lo-.025,-.146,z1-.065),
                     .332,.12,PALETTE["trim"])
            done(mesh,frame)

    x,y = -2.3,-5.4
    z = height((.4127,-.0187,6.3398),(x,y))
    mesh.box(x-.28,x+.28,y-.22,y+.22,z-.21,z+.72,"brick","#886b59","d")
    mesh.box(x-.32,x+.32,y-.26,y+.26,z+.72,z+.81,"concrete","#aca59b","d")
