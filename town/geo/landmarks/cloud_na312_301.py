"""Whately library, open classical portico and a semicircular apse.
FOUND Commons Whately Massachusetts 121408 472 and MassGIS aerials.
INFERRED Opposite reading wing mirrors the south.
MADE UP Unseen openings, rail and masonry details.
MEASURED MassGIS 106662_910714 checked against USGS MA_Western_1_B24.
Sources and side notes in out/research/na312-301.md.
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


NAME = "cloud_na312_301"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-301": -0.06}
IDS = ["na312-301"]
ANGLE = 7
SHIFT = (-0.01, 0.693, 0)
WALL, TRIM, SIDING = '#bb603a', '#e7e4da', 'brick'


def draw(m,lod):
    # Pediment and reading room share one pitch. Leave the west three metres open.
    pitch(m,-7.89,4.31,[(-5.51,6.04),(-1.02,8.27),(3.4,6.04)],5.78,'#525356',slot='roof_slate')
    m.box(-7.91,-4.46,-5.54,3.44,5.26,5.81,'wood',TRIM)
    m.poly([(-7.91,3.39,5.91),(-7.91,-5.5,5.91),(-7.91,-1.02,8.25)],'wood',TRIM)
    m.box(-7.87,-4.44,-5.43,3.33,-1.2,.94,'stone','#958d83')
    for y in (-5.06,-2.39,.33,2.97):
        column(m,-7.42,-y,.94,5.27,.25,16,TRIM)
    # Radial fanlight.
    for j in range(12):
        a,b=j*math.pi/12,(j+1)*math.pi/12
        m.poly([(-7.94,-1.02,6.51),(-7.94,-1.02+.73*math.cos(b),6.51+.73*math.sin(b)),
                (-7.94,-1.02+.73*math.cos(a),6.51+.73*math.sin(a))],'glass','#30383c')
        if j%2==0:
            m.tube((-7.97,-1.02,6.51),(-7.97,-1.02+.75*math.cos(a),6.51+.75*math.sin(a)),.025,n=6,color=TRIM)
    m.box(-7.98,-7.92,-1.83,-.21,6.42,6.52,'wood',TRIM)
    for y in (-4.8,3.1):
        m.box(3.55,4.32,y-.38,y+.38,5.76,8.54,'brick',WALL)
        m.box(3.5,4.37,y-.43,y+.43,8.49,8.67,'brick','#804032')

    def frontage(f,L):
        wall(f,L,-1.2,5.78,WALL,[W(L/2,1.65,.94,4.17,door=True,leaf='#d4d0c4'),
             W(1.43,.98,1.69,3.92),W(L-1.43,.98,1.69,3.92)],lod)
        flight = Mesh()
        steps(flight,.35,L-.35,.52,3.42)
        f.add(flight,at=(0,0,.42))
        for x in (L/2-1.14,L/2+1.14):
            bx(f,x-.14,x+.14,0,.16,.94,4.3,TRIM,'wood')
        bx(f,L/2-1.42,L/2+1.42,0,.21,4.26,4.49,TRIM,'wood')
    face(m,(-4.49,3.4),(-4.49,-5.51),frontage)
    for a,b in [((-4.49,-5.51),(4.31,-5.51)),((4.31,3.4),(-4.49,3.4)),
                ((4.31,-5.51),(4.31,3.4))]:
        def high(f,L):
            wall(f,L,-1.2,5.78,WALL,[],lod)
            bx(f,.02,L-.02,0,.11,5.37,5.8,TRIM,'wood')
        face(m,a,b,high)
    for sign,end,inner in [(-1,-11.18,-5.5),(1,9.66,3.39)]:
        x0,x1=-3.01,4.22
        ridge=end-sign*3.6
        A,B,C,D=(x0,inner,4.18),(x1,inner,4.18),(x1,end,4.18),(x0,end,4.18)
        E,F=(.61,inner,5.04),(.61,ridge,5.04)
        for plane in ([A,E,F,D],[B,C,F,E],[C,D,F]):
            m.poly(plane if sign>0 else plane[::-1],'roof_seam','#647873')
        def wing(f,L):
            xs=[1.24,L/2,L-1.24] if L>7 else [1.55,L-1.52]
            ops=[W(x,.97,1.43,3.52,bars=(2,3),head='flat') for x in xs]
            if idx==2 and sign>0:
                ops[0]=W(xs[0],1.05,.23,2.33,door=True)
            wall(f,L,-1.2,4.18,shade(WALL,1-.025*idx),ops,lod)
            bx(f,.02,L-.02,0,.105,3.91,4.19,TRIM,'wood')
            if not lod:
                downpipe(f,.32,3.75)
        pts=[A,D,C,B] if sign<0 else [B,C,D,A]
        for idx,(a,b) in enumerate(zip(pts,pts[1:])):
            face(m,a[:2],b[:2],wing)
    # Rounded reading bay cut back into the east wall.
    arc=[(4.27+4.15*math.cos(t*math.pi/32),-1+4.15*math.sin(t*math.pi/32)) for t in range(-16,17)]
    for a,b in zip(arc,arc[1:]):
        m.poly([(*a,-1.2),(*b,-1.2),(*b,5.39),(*a,5.39)],'brick',WALL)
        m.poly([(*a,5.39),(*b,5.39),(*b,5.57),(*a,5.57)],'paint',TRIM)
        m.poly([(4.27,-1,5.57),(*a,5.57),(*b,5.57)],'roof_membrane','#545552')
    if not lod:
        for y in (-5.85,-7.14):
            m.tube((-7.66,y,1.84),(-3.03,y,1.15),.044,n=8,slot='metal',color='#302d2d')
            for j in range(5):
                m.tube((-7.66+j*1.15,y,.89-j*.17),(-7.66+j*1.15,y,1.84-j*.17),.045,n=8,slot='metal',color='#302d2d')
        ramp=Mesh()
        ramp.extrude([(-7.66,.94),(-3.03,.25),(-3.03,-.32),(-7.66,-.32)],5.73,7.24,'concrete','#958d83')
        m.add(ramp,yaw=-math.pi/2)
