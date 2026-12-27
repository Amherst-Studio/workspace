"""Residential compound roof with a south-facing solar array.

MEASURED: tall west ridge and north hip, middle connector, low northeast
projection, east gable and bay from LiDAR. FOUND: the 2025 MassGIS aerial
shows the array, broad chimney cap, small roof lights, and south drive.
INFERRED: clapboard, trim, bay windows, doors and service fittings.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_route9_common import (
    Body, Polygon, W, box, bx, gable, hipped, level, slope_, stand, tile, turned, uv,
)

NAME = 'cloud_survey_31_toa_15898'
IDS = ['toa-15898']
ROOF = '#6d7872'
TRIM = '#d5d3c9'
GLASS = '#354647'


def solar(mesh, eastern, lod):
    count, rows = (11, 3) if not lod else (4, 1)
    x0, x1, y0, y1 = 4.76, 16.93, -6.21, -2.98
    dx, dy = (x1-x0)/count, (y1-y0)/rows
    for i in range(count):
        for j in range(rows):
            u, v = x0+i*dx, y0+j*dy
            outline = [(u,v),(u+dx-.035,v),(u+dx-.035,v+dy-.034),(u,v+dy-.034)]
            mesh.poly([(a,b,eastern.z(a,b)+.12) for a,b in outline],
                      'metal', '#a6b4b5')
            active = [(u+.031,v+.032),(u+dx-.067,v+.032),
                      (u+dx-.067,v+dy-.066),(u+.031,v+dy-.066)]
            mesh.poly([(a,b,eastern.z(a,b)+.135) for a,b in active],
                      'glass', '#485b69' if (i+j)%3 else '#536675')


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], draw.angle)
    outline = Polygon(ring).buffer(.28, join_style=2)
    west = Body(outline.intersection(box(-17,-6.94,-2.65,8.16)), [
        slope_('u',-15.81,7.62,.77),
        slope_('u',-2.70,7.45,-.582),
        slope_('v',7.83,7.52,-.77),
        slope_('v',-6.89,11.02,.60),
    ], color=ROOF, trim=TRIM)
    connector = gable(-2.84,4.20,-5.42,7.75,2.93,7.62,c=2.78,eave2=4.35,
                      over=.32,end=.19,color='#79807a',trim=TRIM)
    east = gable(4.20,17.40,-6.81,3.04,3.95,7.10,c=-1.95,eave2=3.94,
                 over=.31,end=.29,color='#687270',trim=TRIM)
    roofs = [
        level(outline, 3.32, color='#777d76', trim=TRIM),
        west, connector, east,
        hipped(-13.0,-8.22,-9.15,-6.54,6.13,.90,cap=8.33,over=.29,
               sides='WES',color='#737d78',trim=TRIM),
        level((-6.57,-2.76,7.58,11.99),4.47,color='#6e7974',trim=TRIM),
    ]
    west.cheek = ('clapboard','#a69d88')
    connector.cheek = ('clapboard','#b4a792')

    def look(zone, neighbour, length, side, a, b):
        u = (a[0]+b[0])/2
        v = (a[1]+b[1])/2
        ops = []
        entry = None
        if side == 'S' and -3 < u < 4 and length > 5:
            entry = (length*.39, -.65, 1.25)
        elif side == 'N' and v > 10:
            entry = (length*.53, .08, .98)
        elif side == 'E' and u > 16:
            entry = (length*.61, -1.19, .99)
        if entry:
            x,z,w = entry
            ops.append(W(x,w,z,z+2.10,depth=.24,bars=(1,1),case=TRIM,
                         frame='#817769',glass=GLASS,sill=False))
        if length > 1.70:
            for i in range(max(1,round(length/3.22))):
                n = max(1,round(length/3.22))
                x = length*(i+.5)/n
                if entry and abs(x-entry[0]) < entry[2]*.5+.67:
                    continue
                base = .32 if u < 0 else -.04
                ops.append(W(x,1.18,base+.51,base+1.81,depth=.19,bars=(0,1),
                             frame=TRIM,case=TRIM,glass=GLASS))
                if u < -3.4:
                    ops.append(W(x,1.05,3.7,5.02,depth=.15,bars=(0,1),
                                 frame=TRIM,case=TRIM,glass=GLASS))
                    if length > 5.5:
                        ops.append(W(x,.95,6.17,7.22,depth=.15,bars=(0,1),
                                     frame=TRIM,case=TRIM,glass=GLASS))

        def details(f, length, kept):
            if lod or not entry:
                return
            x,z,w = entry
            bx(f,x-w*.63,x+w*.63,0,.46,z-.17,z-.015,'#a19a87','concrete')
            bx(f,x-w*.67,x+w*.67,.002,.55,z+2.25,z+2.40,TRIM,'wood')
            bx(f,x+.11,x+.15,-.19,-.11,z+1.01,z+1.14,'#5e5548','metal')

        return dict(color='#b5a990' if u <= 4 else '#a69d89',slot='clapboard',
                    ops=ops,base=(.43,'stone','#878374'),extra=details)

    stand(mesh, tile(ring, [], ('compound',0,dict(bodies=roofs))),
          lod, -1.43, look)
    solar(mesh, east, lod)
    # Broad light flashing and a smaller raised chimney on the west ridge.
    for x0,x1 in ((-11.07,-10.292),(-10.292,-9.13)):
        flashing = [(x0,-1.58),(x1,-1.58),(x1,1.06),(x0,1.06)]
        mesh.poly([(x,y,west.z(x,y)+.032) for x,y in flashing], 'metal', '#c1c3b7')
    mesh.box(-10.4,-9.70,-.94,.28,11.28,12.41,'brick','#736859','d')
    if not lod:
        for x,y in ((-.04,-2.58),(2.62,-.26)):
            v0,v1 = y-.43,y+.43
            u0,u1 = x-.43,x+.43
            p=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
            mesh.poly([(u,v,connector.z(u,v)+.07) for u,v in p],'glass','#46504d')


draw.angle = 2.85
build = turned(draw)
