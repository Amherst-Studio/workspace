"""Linked wooded ranges with a low diagonal passage.
MEASURED  MassGIS and spring 2024 USGS roof planes in the local frame.
FOUND  Access and roof finish from state orthophotos. Links and side notes
in out/research/na312-117.md.
INFERRED  Entrance orientation and use from circulation.
MADE UP  Unseen wall finishes, openings, hardware and drainage.
"""
import os
import sys
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box, LineString, Point
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_na312_103 import entry_steps
from old_campus_common import W, bx, face, lamp, louvre, q, turned, uv, wall, downpipe

NAME = 'cloud_na312_117'
IDS = ['na312-117']
ANGLE = 0
TRIM = '#d6d2bf'
BASE = 2.29
SIDING, WALL = 'clapboard', '#ad9e86'
COVER, ROOF = 'roof_asphalt', '#625f55'


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    plan = Polygon(ring)

    def pitch(region, z, colour=ROOF):
        # Triangulate on each side of a true pitch break. Close the rake to the plate.
        for part in getattr(region, 'geoms', [region]):
            if part.geom_type != 'Polygon' or part.area < .00001:
                continue
            for tri in constrained_delaunay_triangles(part).geoms:
                m.poly([(x,y,z(x,y)) for x,y in list(orient(tri).exterior.coords)[:3]], COVER, colour)
            pts = list(orient(part).exterior.coords)
            for (x,y),(u,v) in zip(pts,pts[1:]):
                a,c = z(x,y),z(u,v)
                mid=Point((x+u)/2,(y+v)/2)
                plate=BASE
                for j,h in ((10,5.38),(20,3.62),(6,2.91)):
                    if LineString([ring[j],ring[(j+1)%len(ring)]]).distance(mid)<.001:
                        plate=h
                m.poly([(x,y,plate),(u,v,plate),(u,v,c-.12),(x,y,a-.12)], SIDING, WALL)
                m.poly([(x,y,a-.12),(u,v,c-.12),(u,v,c),(x,y,a)], 'paint', TRIM)

    from shapely.ops import split

    def valley(part,first,second):
        a,b,c=first
        d,e,f=second
        line=LineString([(x,((d-a)*x+f-c)/(b-e)) for x in (-60,60)])
        for section in split(part,line).geoms:
            pitch(section,lambda x,y:min(a*x+b*y+c,d*x+e*y+f))

    # Western range has unequal pitches, with a long run facing the passage.
    west=Polygon(ring[5:10]+[(-7.1,-2.8)])
    valley(west,(.461,.516,17.35),(-.262,-.3,.152))
    # The low link crosses diagonally beneath tree crowns.
    link=Polygon([ring[5],ring[9],(4.1,.59),(2.45,4.34),(8.05,7.68),(7.8,12),(-10,6)])
    walk=plan.difference(west).intersection(link)
    valley(walk,(-.06,.114,3.084),(.078,-.122,3.43))
    # The steep cross gable meets the long slope just west of the low roof.
    dormer=Polygon([(-14,-6.6),(-10.9,.19),(-8.91,-.8),(-6.9,-2.6),(-11,-6.8)])
    valley(dormer.intersection(plan),(1,-.86,13.62),(-1,.86,-1.22))
    east=plan.difference(west).difference(link)
    ell=box(8,-15,25,1.07).union(box(4,-15,25,-1)).union(Polygon([(13,-4),(24,-4),(24,5),(17.55,4.25),(13.8,1.7)]))
    arm=east.intersection(ell)
    end=box(14.8,-5,23,6)
    valley(arm.intersection(end),(0,.48,5.89),(0,-.36,5.4))
    valley(arm.difference(end),(.41,-.248,-1.04),(-.425,.265,12.646))
    upper=east.difference(ell)
    north=Polygon([(6,10.9),(12.6,9.18),(14.7,7.2),(17,7.4),(17,17),(6,17)])
    valley(upper.intersection(north),(.46,.05,.66),(-.44,-.09,11.77))
    cross=Polygon([(8,5.5),(9,5.36),(15.2,8.33),(14,10),(8,10)])
    valley(upper.difference(north).intersection(cross),(-.28,.46,7.46),(.21,-.47,9.62))
    valley(upper.difference(north).difference(cross),(.29,-.4,5.5),(-.43,-.24,15.65))

    def fronts(f,L):
        ops=[]
        if i in (6,7,8):
            ops=[W(x,1.51,.8,2.14,bars=(1,1),head=None) for x in (1.6,4,6.4,8.8)]
            if i==8:
                ops.append(W(11,1.02,.12,2.22,door=True))
                if not lod:
                    lamp(f,11.86,1.94)
                    entry_steps(f,11,1.55,.12,6,.183)
        if i in (2,9):
            ops=[W(2+j*2.55,1.9,.67,2.12,bars=(2,0),head=None) for j in range(6)]
            if i==9:
                ops[4]=W(12.2,1.36,.17,2.27,door=True)
                if not lod:
                    entry_steps(f,12.2,1.76,.17,6,.158)
                    lamp(f,13.17,1.94)
        if i==11:
            ops=[W(x,1.19,.88,2.17,bars=(1,1),head=None) for x in (2,4,7,9.5)]
        if i==10:
            ops=[W(1.84,2.28,.75,2.46,bars=(2,1)),W(1.84,1.88,3.32,4.99,bars=(1,1))]
        if i==20:
            ops=[W(x,1.36,1.54,2.21,bars=(1,0),head=None) for x in (4.5,7,10,14.5)]
            ops.extend(W(x,1.36,2.57,3.52,bars=(1,0),head=None)
                       for x in (4.5,7,10,14.5))
        if i==9 and not lod:
            for x in (12.18,14.69,16.74):
                q(f,x-.64,x+.64,3.13,4.36,.02,'#3a484b','glass')
                for t in (x-.67,x,x+.67):
                    bx(f,t-.04,t+.04,0,.08,3.13,4.36,TRIM,'wood')
                bx(f,x-.77,x+.77,0,.14,3.03,3.13,TRIM,'wood')
                bx(f,x-.77,x+.77,0,.11,4.36,4.46,TRIM,'wood')
        if i in (17,19) and not lod:
            louvre(f,L/2,1.32,2.57,3.28)
        if i==12 and not lod:
            louvre(f,L/2,1.18,1.47,2.14)
        wall(f,L,-2.45,{10:5.38,20:3.62,6:2.91}.get(i,BASE),WALL,ops,lod,SIDING)
        if not lod and L>8:
            downpipe(f,.24,2.25)
    for i,p in enumerate(ring):
        face(m,p,ring[(i+1)%len(ring)],fronts)


draw.angle = ANGLE
build = turned(draw)
