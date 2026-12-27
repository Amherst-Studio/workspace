"""Sunderland, cross_gable_homestead.
MEASURED 2024 west cross, broken centre slope, lower link and east ridge.
FOUND grey roofs on MassGIS spring imagery. Links in research.
INFERRED garage and house. MADE UP siding, sash, doors and drainage.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_103 import entry_steps
from old_campus_common import (Mesh, face, wall, W, bx, q, lamp, downpipe,
                               louvre, pitched, FRAME, DARK, METAL, uv, turned)


NAME = 'cross_gable_homestead'
IDS = ['na312-120']


from shapely.geometry import Polygon, LineString
from shapely.ops import split
from shapely.geometry.polygon import orient

SIDING = '#b7ae9b'


def draw(m,b,lod,pieces):
    ring = uv(b['ring'], draw.angle)
    plan = Polygon(ring)

    # Partition at the wing breaks first. Inside the west cross the
    # two diagonal valleys are where the opposed 1:1 slopes meet.
    def section(poly, lines, profile, colour):
        facets = [poly]
        for line in lines:
            facets = [piece for a in facets for piece in split(a,line).geoms]
        for facet in facets:
            if facet.area < .00001:
                continue
            pts = list(orient(facet.simplify(.0001)).exterior.coords)
            m.poly([(x,y,profile(x,y)) for x,y in pts[:-1]],'roof_asphalt',colour)
            for a,c in zip(pts,pts[1:]):
                mid = LineString([a,c]).interpolate(.5,normalized=True)
                if poly.boundary.distance(mid) > .00001:
                    continue
                u,v = profile(*a),profile(*c)
                m.poly([(*a,2.4),(*c,2.4),(*c,v-.11),(*a,u-.11)],'clapboard',SIDING)
                m.poly([(*a,u-.11),(*c,v-.11),(*c,v),(*a,u)],'paint',FRAME)

    def vertical(x):
        return LineString([(x,-20),(x,20)])

    def across(y):
        return LineString([(-20,y),(20,y)])

    def cut(poly,x):
        return sorted(split(poly,vertical(x)).geoms,key=lambda p:p.centroid.x)

    west, rest = cut(plan,-4.93)
    main, rest = cut(rest,3.09)
    link, east = cut(rest,6.86)
    section(west,[vertical(-8.08),across(-1.33),
                  LineString([(-18.08,-11.33),(1.92,8.67)]),
                  LineString([(-18.08,8.67),(1.92,-11.33)])],
            lambda x,y: 8.02-min(abs(x+8.08),abs(y+1.33)),'#575658')
    section(main,[across(y) for y in (-3.31,-1.61,.09)],
            lambda x,y: max(5.48-abs(y+1.61),4.08-.18*abs(y+1.61)),'#686668')
    section(link,[across(-1.23)],
            lambda x,y: 3.92-.395*abs(y+1.23),'#605f5d')
    section(east,[vertical(10.52)],
            lambda x,y: 5.21-.63*abs(x-10.52),'#747578')

    for i,(a,c) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def side(f,L):
            ops = []
            if i==3:
                for x in (L*.28,L*.72):
                    bx(f,x-1.45,x+1.45,0,.09,-.25,2.22,'#7b776b','wood')
                    if not lod:
                        for j in range(4):
                            bx(f,x-1.44,x+1.44,.09,.12,.4+j*.5,.46+j*.5,FRAME,'paint')
                lamp(f,L*.5,1.85)
            elif i in (5,15):
                ops.append(W(L*.5,1.04,.08,2.19,door=True,leaf='#3f5356'))
                if not lod:
                    lamp(f,L*.5+.85,1.82)
                    bx(f,L*.5-.84,L*.5+.84,0,.47,2.24,2.37,FRAME,'paint')
                    entry_steps(f, L*.5, 1.64, .08, *((4, .18) if i == 5 else (7, .175)))
            elif L>3:
                count = round(L/2.9)
                ops = [W(L*(k+.5)/count,1.03,.8,2.13,bars=(1,1)) for k in range(count)]
            wall(f,L,-1.2,2.4,SIDING,ops,lod,'clapboard')
            if not lod:
                bx(f,0,.1,0,.06,-.14,2.4,FRAME,'paint')
                if L>6:
                    downpipe(f,L-.16,2.65)
            if i in (9,13):
                for x in (L*.33,L*.67):
                    bx(f,x-.49,x+.49,0,.06,3.46,4.8,FRAME,'paint')
                    for z in (3.53,4.16):
                        q(f,x-.41,x+.41,z,z+.56,.075,DARK,'glass')
        face(m,a,c,side)


draw.angle = 33.5
build = turned(draw)
