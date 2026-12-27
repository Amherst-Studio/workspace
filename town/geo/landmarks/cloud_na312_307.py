"""Quonquont Farm event barn and tiled silo.
FOUND Farm exterior renovation and silo-repair photographs.
INFERRED North covered entry facing the parking court.
MADE UP Secondary sash, lights, brace sizes and door hardware.
MEASURED MassGIS 106431_911101 checked against USGS MA_Western_1_B24.
Sources and side notes in out/research/na312-307.md.
"""
import math
import os
import sys

from mesh import Mesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import (W, bx, column, downpipe, face, lamp, louvre, q,
                               shade, steps, wall)


def build(b, lod, m, pieces):
    body = Mesh()
    draw(body, lod)
    m.add(body, at=SHIFT, yaw=math.radians(ANGLE))


def pitch(m, a, b, profile, plate, colour, cross=False, slot='roof_asphalt'):
    """Sweep a surveyed eave-to-eave section. Close the rakes down to the wall."""
    def point(u, v, z):
        return (v, u, z) if cross else (u, v, z)

    def panel(vertices, material, tint):
        m.poly(vertices[::-1] if cross else vertices, material, tint)

    for (v, z), (w, h) in zip(profile, profile[1:]):
        panel([point(a,v,z), point(b,v,z), point(b,w,h), point(a,w,h)], slot, colour)
        for u in (a,b):
            for low, high, material, tint in (
                    ((plate,plate),(z-.13,h-.13),SIDING,WALL),
                    ((z-.13,h-.13),(z,h),'paint',TRIM)):
                ends = [point(u,v,low[0]), point(u,w,low[1]),
                        point(u,w,high[1]), point(u,v,high[0])]
                panel(ends if u == b else ends[::-1], material, tint)
    for v,z in (profile[0],profile[-1]):
        edge = [point(a,v,plate),point(b,v,plate),point(b,v,z),point(a,v,z)]
        panel(edge if v == profile[0][0] else edge[::-1], 'paint', TRIM)


NAME = "cloud_na312_307"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-307": -0.05}
IDS = ["na312-307"]
ANGLE = 5.8
SHIFT = (0.037, 1.839, 0)
WALL, TRIM, SIDING = '#524943', '#342e2a', 'board_batten'


def draw(m,lod):
    pitch(m,-16,15.45,[(-4.9,4.02),(-3.7,4.56),(2.02,8.36),(8.8,4.01)],3.76,'#525459')
    # The south return has two changes of pitch before the ridge.
    pitch(m,-15.45,2.03,[(3.05,3.16),(3.99,3.79),(5.57,6.07),(9.09,8.59),
                          (12.49,6.06),(14.07,3.81),(15.25,3.15)],2.94,'#595859',True)
    pitch(m,5.35,12.6,[(8.74,3.58),(11.5,2.91)],2.74,'#434344')
    pitch(m,3.45,14.95,[(-18.3,2.89),(-15.39,3.51)],2.7,'#4d5254')
    for y,left,right in [(11.22,5.63,11.31),(-18.09,3.72,14.68)]:
        for x in (left,right) if y>0 else (left,9.19,right):
            m.box(x-.11,x+.11,y-.11,y+.11,0,2.78,'wood','#97755b')
            m.box(x-.16,x+.16,y-.16,y+.16,-.92,.29,'stone','#92897c')
            if not lod:
                direction=1 if x==left else -1
                m.tube((x,y,2.07),(x+direction*.72,y,2.77),.095,n=4,slot='wood',color='#745642')
        m.box(left-.22,right+.22,y-.13,y+.13,2.57,2.77,'wood','#96745b')
    m.box(5.35,11.8,8.74,11.49,-.32,.19,'stone','#9c9285')
    # Tile courses and separate flared metal cap.
    x,y=13.7,10.55
    count=18 if lod else 36
    m.tube((x,y,-1.2),(x,y,9.89),2.29,n=count,slot='brick',color='#694336')
    if not lod:
        for j in range(1,13):
            z=j*.77
            m.tube((x,y,z),(x,y,z+.04),2.31,n=count,slot='metal',color='#887366',caps=False)
    m.lathe([(2.29,9.78),(2.42,9.91),(2.42,10.07),(1.57,11.26),(.47,11.94),(0,12.03)],
            count,(x,y),'roof_slate','#73777e',False)
    def elevation(f,L):
        openings=[]
        for x,w in lights:
            openings.append(W(x,w,.81,2.34,bars=(2,2),frame='#918475',head=None))
        for x,w in doors:
            z = {6.68:.2, 24:.13, 6.75:.28, 5.78:.18, 13.77:.2, 5.14:.12, 6.15:.18, 7.24:-.18, 6.71:.04}[x]
            openings.append(W(x,w,z,z+2.18,door=True,leaf='#593f30',depth=.22))
            if not lod:
                lamp(f,x-w/2-.26,z+1.95)
                bx(f,x-w/2-.07,x+w/2+.07,0,.22,z-.31,z+.01,'#9d9280','stone')
        wall(f,L,-1.22,h,shade(WALL,1-.022*i),openings,lod,SIDING)
        bx(f,.05,L-.05,0,.11,h-.16,h+.05,TRIM,'wood')
        if not lod:
            for j in range(1,int(L/3.22)+1):
                x=j*3.22
                if x<L-.12 and all(abs(x-a)>w/2+.17 for a,w in lights+doors):
                    bx(f,x-.08,x+.08,0,.108,.04,h-.2,'#58473c','wood')
            if i in (0,2,5):
                downpipe(f,L-.3,h-.24)
            if i in (1,4):
                louvre(f,L*.5,1.49,5,6.26)
            if i==6:
                # Braced loft hatch above the east service doors.
                bx(f,4.82,8.68,0,.13,3.94,5.83,'#463b36','wood')
                for x in (4.89,6.74):
                    for a,b in [(4,5.77),(5.77,4)]:
                        f.tube((x,-.16,a),(x+1.83,-.16,b),.056,n=4,slot='wood',color='#68594e')
    for i,(a,b,h,lights,doors) in enumerate([
        ((15.45,8.8),(-16,8.8),3.76,[(10,1.2),(14,1.18),(20,1.18),(27,1.18)],[(6.68,2.4),(24,1.06)]),
        ((-16,8.8),(-16,-4.9),3.76,[(2.37,1.33),(11.4,1.33)],[(6.75,2.12)]),
        ((-16,-4.9),(3.05,-4.9),3.76,[(2,1.3),(10,1.58),(17.2,1.55)],[(5.78,2.78),(13.77,2.73)]),
        ((3.05,-4.9),(3.05,-15.45),2.94,[(2,1.42),(8.6,1.42)],[(5.14,2.1)]),
        ((3.05,-15.45),(15.25,-15.45),2.94,[(2.33,1.41),(9.91,1.41)],[(6.15,2.06)]),
        ((15.25,-15.45),(15.25,-4.9),2.94,[(2.14,1.16)],[(7.24,1.04)]),
        ((15.45,-4.9),(15.45,8.8),3.76,[],[(6.71,3.33)]),
        ((3.05,-4.9),(15.45,-4.9),3.76,[],[])]):
        face(m,a,b,elevation)
