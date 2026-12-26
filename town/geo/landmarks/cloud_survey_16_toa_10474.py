"""Iota Gamma Upsilon house.

MEASURED: northern flat deck, taller pitched south block, and low side roofs.
FOUND: the named building in OpenStreetMap and corresponding 2025 MassGIS
footprint and east sidewalk. INVENTED: wall finishes, sash and entry detail.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bays, bx, chimney, face, lamp, pitched, turned, wall

NAME = 'cloud_survey_16_toa_10474'
IDS = ['toa-10474']
PAINT = '#c2b398'
TRIM = '#eee4d0'
DOOR = '#5c5452'
ROOF = '#696b66'


def block(mesh, lod, bounds, height, floors, entry=None, skip=(), foot=-.95):
    x0, x1, y0, y1 = bounds
    ring = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i,a in enumerate(ring):
        if i in skip:
            continue
        b = ring[(i+1)%4]

        def elevation(f, length):
            openings = []
            for x in bays(length, max(1,round(length/3.25)), .15) if length > 1.7 else ():
                rows = (4.74,) if i == 1 and x0 == -8.38 else floors
                if i == 1 and x1 == 7.52 and x < 2.18:
                    continue
                if i == 1 and x0 == 2.66 and length - x < 2.26:
                    continue
                for z in rows:
                    if i == entry and z < 1.5 and abs(x-length/2) < 1.20:
                        continue
                    openings.append(W(x, 1.03, z, z+1.43, bars=(1,1),
                                      frame=TRIM, head=None, depth=.14))
            if i == entry:
                x = length/2
                openings.append(W(x, 1.05, .36, 2.46, door=True,
                                  frame=TRIM, leaf=DOOR, sill=False, head=None))
                if not lod:
                    bx(f,x-.72,x+.72,0,.84,-.15,.36,'#a19a8c','concrete','b')
                    bx(f,x-.72,x+.72,.84,1.15,-.15,.17,'#a19a8c','concrete','b')
                    bx(f,x-.87,x+.87,0,.87,2.55,2.70,TRIM,'wood','b')
                    lamp(f,x+.76,2.12)
            wall(f, length, foot, height, PAINT, openings, lod, 'wood')
            bx(f,.08,length-.08,0,.04,height-.17,height,TRIM,'wood','b')
        face(mesh,a,b,elevation)
    return ring


def draw(mesh, record, lod, pieces):
    floors = (1.03,3.91)
    ring = block(mesh,lod,(-5.22,7.52,1.34,13.55),7.09,floors,skip=(0,))
    face(mesh, (2.66,1.34),(7.52,1.34),
         lambda f,l:wall(f,l,-.95,7.09,PAINT,(),lod,'wood'))
    face(mesh, (-5.22,1.34),(-8.38,1.34),
         lambda f,l:wall(f,l,-.95,7.49,PAINT,(),lod,'wood'))
    face(mesh, (2.66,1.34),(-5.22,1.34),
         lambda f,l:wall(f,l,7.08,7.54,PAINT,(),lod,'wood'))
    mesh.poly([(*p,7.09) for p in ring],'roof_membrane','#525952')
    for x in (-.61,4.52):
        mesh.box(x-.12,x+.12,3.0,12.7,7.09,7.47,'metal_panel','#bbbcb5','d')

    block(mesh, lod, (-8.38, 2.66, -11.62, 1.34), 7.54, floors, skip=(2,))
    pitched(mesh, -8.38, 2.66, -11.62, 1.34, 7.54, 36, axis='v',
            over=.38, color=ROOF, gable=PAINT, lod=lod)
    # Transverse dormer at the main cross-axis. Its fascia stays level.
    cross = (-8.38, 2.66, -7.44, -2.76)
    block(mesh, lod, cross, 9.36, (7.75,), foot=7.54)
    pitched(mesh, *cross, 9.36, 37, over=.32,
            color=ROOF, gable=PAINT, lod=lod)

    east = block(mesh, lod, (2.66, 5.53, -11.62, 1.34), 4.42, (1.10,), skip=(3,))
    south = block(mesh, lod, (-2.7, 5.53, -13.96, -11.62), 4.50, (1.10,), skip=(2,))
    for roof, h in ((east, 4.42), (south, 4.50)):
        mesh.poly([(*p, h) for p in roof], 'roof_seam', ROOF)
    block(mesh, lod, (-1.52, 1.71, -12.58, -11.56), 7.59, (5.05,), skip=(2,), foot=4.50)
    pitched(mesh, -1.52, 1.71, -12.58, -11.56, 7.59, 15,
            axis='v', over=.30, hip=True, color=ROOF, lod=lod)

    block(mesh,lod,(5.53,8.29,-.55,3.02),3.05,(),entry=1,skip=(3,))
    pitched(mesh,5.53,8.29,-.55,3.02,3.05,26,over=.33,color=ROOF,
            gable=PAINT,lod=lod,ends=(False,True))
    chimney(mesh,-2.82,-5.0,11.22,11.70,w=.53,d=.58,lod=lod)


draw.angle = 22.25
build = turned(draw)
