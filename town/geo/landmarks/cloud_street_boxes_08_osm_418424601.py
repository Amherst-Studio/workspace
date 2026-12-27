"""West Street campus block. MEASURED west gable, transverse roof, monitor and skirts.
FOUND https://www.openstreetmap.org/way/418424601 campus police mapping.
INFERRED workshop conversion. MADE UP brick elevations, doors and trim.
"""
import os
import sys
import math
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (uv, turned, face, wall, W, bays, bx, q, shade, flat_roof, plant)

NAME = 'street_boxes_08_osm_418424601'
IDS = ['osm-418424601']

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient


def plane(m, polygon, height, base, material, color, edge, trim):
    """Clip each real roof plane to its plan and close the walls to its underside."""
    points = list(orient(polygon).exterior.coords)
    top = [(x,y,height(x,y)) for x,y in points]
    m.poly(top[:-1],material,color)
    for a,b in zip(top,top[1:]):
        lo = (*a[:2],a[2]-.14)
        hi = (*b[:2],b[2]-.14)
        m.poly([lo,hi,b,a],'metal',trim)
        m.poly([(*a[:2],base),(*b[:2],base),hi,lo],edge[0],edge[1])


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], draw.angle)
    plan = Polygon(ring)
    # West mill gable, transverse link, entrance roof and raised monitor.
    def roof(bounds, h):
        plane(m,plan.intersection(box(*bounds)),h,5.1,'roof_seam','#434543',
              ('brick','#864f3e'),'#585b58')

    for a,c in [(-25,-11.2),(-11.2,-3.2)]:
        roof((a,-20,c,20),lambda x,y:11.08-.106*abs(x+11.2))
    roof((-3.2,2,25,8.1),lambda x,y:9.82)
    roof((-3.2,8.1,5.5,20),lambda x,y:8.54)
    roof((5.5,8.1,25,20),lambda x,y:5.31)
    sections = [(-3.2,0,5.45,5.45),(0,3.55,5.45,8.25),(3.55,6.7,8.25,8.66),
                (6.7,10,9.69,9.84),(10,13.35,9.84,9.69),(13.35,16.6,8.66,8.21),
                (16.6,20.1,8.21,5.44),(20.1,25,5.44,5.44)]
    for a,c,h,k in sections:
        roof((a,-20,c,2),lambda x,y:h+(k-h)*(x-a)/(c-a))

    for i,a in enumerate(ring):
        def front(f,L):
            if i == 2:  # Shared party wall
                wall(f,L,-1.2,5.1,"#864f3e",(),lod)
                return
            ops = []
            for j,x in enumerate(bays(L,max(1,round(L/3.45)),.18)):
                entry = (i,j) in [(6,2),(3,4),(1,1)]
                if entry:
                    ops.append(W(x,1.86,.1,2.68,door=True,leaf='#27493f'))
                    bx(f,x-1.36,x+1.36,0,1.32,2.78,2.98,'#416054','metal','')
                    bx(f,x-1.17,x+1.17,0,.85,-.32,.1,'#b7aea1','concrete','')
                elif i==1 and j in (8,9,10):
                    ops.append(W(x,2.86,.06,3.68,glass='#666867',bars=(0,9),sill=False))
                else:
                    ops.append(W(x,1.65,1.04,3.24,frame='#bebcad',bars=(2,3)))
                if i in (0,6) or i==1 and x<16:
                    # Upper windows occupy a second full storey of the west wing.
                    if not lod:
                        q(f,x-.94,x+.94,5.8,8.3,.01,'#cbc3ac','stone')
                        q(f,x-.81,x+.81,5.93,8.17,.026,'#31434a','glass')
                        for dx in (-.28,.28):
                            q(f,x+dx-.03,x+dx+.03,5.93,8.17,.04,'#bbb5a1','wood')
                        for z in (6.65,7.4):
                            q(f,x-.81,x+.81,z,z+.06,.05,'#bbb5a1','wood')
                    else:
                        q(f,x-.81,x+.81,5.93,8.17,.026,'#31434a','glass')
            wall(f,L,-1.2,5.1,shade('#864f3e',1-.016*(i%3)),ops,lod)
        face(m,a,ring[(i+1)%len(ring)],front)
    plant(m,-6,4,10.51,1.2,1.6,.88,lod)


draw.angle = 34.97
build = turned(draw)
