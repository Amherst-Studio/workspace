"""Amherst agricultural warehouse.
MEASURED: rectangular plan, broad flat roof in the roof record and USGS survey.
FOUND: https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
Mottled grey-buff deck with grid lines and service yard toward east.
INFERRED: possible aquaculture use from ponds and tank array.
MADE UP: door layout, vents, cladding, equipment and entrance detailing.
"""
import os
import sys
from math import atan2
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import Mesh, face, wall, W, lamp, louvre, downpipe, bx, q

NAME = 'codex_pond_warehouse'
IDS = ['ma-114169_908986']
BASE = '#888379'
TRIM = '#c9c6b7'
STEEL = '#565e5b'


def build(b, lod, m, pieces):
    hall = Mesh()
    west,east = -23.15,32.22
    south,north = -19.06,19.06
    roof = Mesh()
    for y0,y1 in ((south-.14,0),(0,north+.14)):
        roof.box(west-.14,east+.14,y0,y1,4.77,4.98,'roof_membrane','#beb9a9')
        if not lod:
            for j in range(1,19):
                x=west+3*j
                roof.box(x,x+.066,y0+.01,y1-.01,4.98,4.999,'roof_membrane','#918c7f','d')
            y=(y0+y1)*.46
            roof.box(west,east,y,y+.12,4.98,5.009,'roof_membrane','#837f73','d')
    roof.v=[(x,y,z-.0085*abs(y)) for x,y,z in roof.v]
    hall.add(roof)

    def elevation(f,L):
        colour = ('#a49e8e','#99978a','#9f9c91','#a9a490')[i]
        ops=[]
        if i==0:
            ops.append(W(8,1.12,.06,2.16,door=True,depth=.2,head=None,sill=False,leaf=STEEL))
        if i==2:
            ops.append(W(24,1.1,.15,2.25,door=True,depth=.19,head=None,sill=False,leaf=STEEL))
        if i==3:
            for x in (38,41,44):
                ops.append(W(x,1.82,1.46,2.62,head=None,bars=(2,0),depth=.17))
        wall(f,L,-1,4.8,colour,ops,lod,'block')
        for x in ((15.5,28) if i==0 else (13,) if i==1 else ()):
            bx(f,x-2.03,x+2.03,0,.1,.06,3.72,STEEL,'metal')
            bx(f,x-1.88,x+1.88,.1,.14,.09,3.58,'#85877e','metal_panel')
        bx(f,-.04,L+.04,0,.16,4.51,4.69,TRIM,'metal')
        if lod:
            return
        for x in ((15.5,28) if i==0 else (13,) if i==1 else ()):
            for j in range(1,10):
                z=.12+j*.346
                bx(f,x-1.86,x+1.86,.14,.17,z,z+.037,STEEL,'metal')
            bx(f,x-2.15,x+2.15,0,.31,3.73,3.91,TRIM,'metal')
            bx(f,x-1.92,x+1.92,0,.51,.01,.07,BASE,'concrete')
            for s in (-1,1):
                k=x+2.14*s
                bx(f,k-.092,k+.092,0,.24,.04,3.73,TRIM,'metal')
                f.tube((k,-.68,-.22),(k,-.68,1.09),.096,n=8,slot='metal',color='#aa935a')
                f.tube((k,-.68,.76),(k,-.68,.91),.105,n=8,slot='metal',color=STEEL)
            lamp(f,x+2.58,3.05)
        for o in ops:
            if not o.get('door'):
                continue
            x=(o['x0']+o['x1'])/2
            z=o['z0']
            bx(f,x-.78,x+.78,0,.79,-.19,z,BASE,'concrete')
            bx(f,x-.72,x+.72,0,.17,z+2.12,z+2.27,TRIM,'metal')
            bx(f,x-.42,x-.04,-.155,-.08,z+1.88,z+1.99,TRIM,'metal','')
            for s in (-1,1):
                k=x+.63*s
                bx(f,k-.06,k+.06,0,.12,z,z+2.12,TRIM,'metal')
                k=x+.87*s
                f.tube((k,-.07,z+2.21),(k,-.81,z+2.57),.037,n=6,slot='metal',color=STEEL)
            bx(f,x-1.12,x+1.12,0,1.07,z+2.57,z+2.7,STEEL,'roof_seam')
            bx(f,x-1.14,x+1.14,1.07,1.13,z+2.53,z+2.71,TRIM,'metal','')
            lamp(f,x+1.38,2.16)
            bx(f,x-.91,x-.77,0,.08,1.1,1.35,STEEL,'metal')
        for u in ((1.5,L-1.5) if i!=2 else (L-1.5,)):
            downpipe(f,u,4.35)
        for u in ((4,22),(5,8,40),(33,),(12,15,18,31))[i]:
            louvre(f,u,1.38,2.35,3.38)
            bx(f,u-.76,u+.76,0,.26,3.38,3.49,STEEL,'metal')
        if i in (1,3):
            x=27 if i==3 else 32
            bx(f,x-1,x+.2,0,.32,.85,1.82,STEEL,'metal')
            for j in range(3):
                u=x-.85+j*.35
                bx(f,u,u+.3,.32,.35,.91,1.77,'#8a948b','metal')
                f.tube((u+.15,-.18,-.1),(u+.15,-.18,.85),.044,n=6,slot='metal',color=BASE)
            for k in range(1,8):
                u=k*6.9
                if i==3 and 36 < u < 46:
                    continue
                bx(f,u-.051,u+.051,0,.06,-.2,4.51,BASE,'concrete')
    ring=[(east,south),(east,north),(west,north),(west,south)]
    for i,start in enumerate(ring):
        face(hall,start,ring[(i+1)%4],elevation)

    # Low service wing along the northwest part of the west wall
    hall.box(-27.75,west,2.45,17.3,-1,2.94,'block','#928f81','udr')
    hall.box(-27.86,west-.01,2.31,17.44,2.94,3.14,'roof_membrane','#c5c2b6','d')
    if not lod:
        def annex(f,L):
            for x in (2.4,7.2,11.5):
                louvre(f,x,1.7,1.15,2.29)
            lamp(f,4.7,2.21)
            downpipe(f,L-.56,2.73)
        face(hall,(-27.75,17.3),(-27.75,2.45),annex)
    m.add(hall,yaw=atan2(5.21,65.23))
