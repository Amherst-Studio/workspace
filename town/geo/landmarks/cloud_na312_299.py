"""Whately Town Hall, west pediment, shuttered sash and lower east link.
FOUND Commons Whately Town Hall and MassGIS aerials.
INFERRED East stair access from the projecting low roof.
MADE UP Rear openings, trim sections, rails and hardware.
MEASURED MassGIS 106663_910624 checked against USGS MA_Western_1_B24.
Sources and side notes in out/research/na312-299.md.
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


NAME = "cloud_na312_299"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-299": -0.11}
IDS = ["na312-299"]
ANGLE = 9
SHIFT = (-3.29, -1.196, 0)
WALL, TRIM, SIDING = '#deded6', '#eeeae1', 'clapboard'


def draw(m, lod):
    pitch(m,-8.65,10.85,[(-6.65,8.84),(-.21,12.82),(6.25,8.84)],8.59,'#958f84',slot='roof_seam')
    pitch(m,10.83,16,[(-1.9,6.46),(2.18,9.12),(6.15,6.51)],6.22,'#555758')
    pitch(m,6.14,8.2,[(11.15,3.21),(12.7,4.14),(14.15,3.21)],3.02,'#50545a',True)
    for x in (-5.05,7.8):
        m.box(x-.32,x+.32,-.77,-.05,12.18,13.85,'brick','#834738')
        m.box(x-.38,x+.38,-.83,.01,13.75,13.93,'brick','#713e35')

    def elevation(f,L):
        front = edge == 0
        ops = []
        if front:
            ops = [W(L/2,1.98,.55,3.06,door=True,leaf='#bcbaad'),
                   W(L/2,1.36,4.77,7.71,arch=True,stonearch=True,bars=(2,4))]
            for x in (3.08,L-3.08):
                for z,h in ((1.18,2.29),(4.75,2.91)):
                    ops.append(W(x,1.32,z,z+h,bars=(3,5),head=None))
                    for j in (-1,1):
                        bx(f,x+j*.99-.3,x+j*.99+.3,0,.084,z,z+h,'#3b7379','wood')
                        if not lod:
                            for dz in (.14,h/2,h-.14):
                                bx(f,x+j*.99-.3,x+j*.99+.3,.084,.11,z+dz-.045,z+dz+.045,'#335b5e','wood')
        elif edge in (1,2):
            for x in (3.4,7.66,11.91,16.16):
                ops.extend([W(x,1.12,z,z+h,bars=(3,5),head=None) for z,h in ((1.1,2.12),(4.79,2.78))])
        elif edge == 3:
            ops = [W(2,1,1.1,3.1),W(2,1,4.8,7.4)]
        elif edge in (4,5):
            for x in (1.58,L-1.48):
                ops.extend([W(x,1,z,z+1.65) for z in (1.12,3.91)])
        elif edge == 6:
            ops = [W(L/2,1.16,.67,2.77,door=True)]
        wall(f,L,-1.2,plate,shade(WALL,1 if edge%2 else .98),ops,lod,SIDING)
        bx(f,.045,L-.045,0,.17,plate-.31,plate+.06,TRIM,'wood')
        if not lod:
            for x in (.16,L-.16):
                bx(f,x-.15,x+.15,0,.084,.08,plate-.32,TRIM,'wood')
            if edge in (1,2,4):
                downpipe(f,L-.52,plate-.28)
        if front:
            for x in (.67,1.28,L-.67,L-1.28):
                bx(f,x-.22,x+.22,0,.14,.12,8.24,TRIM,'wood')
                bx(f,x-.28,x+.28,.01,.19,7.95,8.25,TRIM,'wood')
            bx(f,.04,L-.04,.16,.26,8.47,8.73,TRIM,'wood')
            c=L/2
            for x in (c-1.51,c+1.51):
                column(f,x,1.72,.55,3.34,.146,10,TRIM)
            bx(f,c-1.94,c+1.94,-.02,2.06,3.3,3.49,TRIM,'wood','')
            pitch(f,-2.06,.01,[(c-1.95,3.68),(c,4.65),(c+1.95,3.68)],3.48,'#383c41',True)
            bx(f,c-1.91,c+1.91,0,2,-.45,.55,'#99978f','stone')
            steps(f,c-1.22,c+1.22,.55,2)
            if not lod:
                for x in (c-1.22,c+1.22):
                    lamp(f,x,2.35)
        if edge==6:
            rear = Mesh()
            steps(rear,.46,2.54,.41)
            f.add(rear,at=(0,0,.26))
    for edge,(a,b,plate) in enumerate([
        ((-8.65,6.25),(-8.65,-6.65),8.59),((-8.65,-6.65),(10.85,-6.65),8.59),
        ((10.85,6.25),(-8.65,6.25),8.59),((10.85,-6.65),(10.85,6.25),8.59),
        ((10.85,-1.9),(16,-1.9),6.22),((16,-1.9),(16,6.15),6.22),
        ((14.15,8.2),(11.15,8.2),3.02),((16,6.15),(10.85,6.15),6.22),
        ((14.15,6.15),(14.15,8.2),3.02),((11.15,8.2),(11.15,6.15),3.02)]):
        face(m,a,b,elevation)
