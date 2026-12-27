"""Small postal building north of the hall, west porch under the main pitch.
FOUND Commons Whately Town Hall photos show south gable and west porch.
INFERRED Rear enclosure from return depths.
MADE UP Rear sash, postal door trim, ramp details and fixtures.
MEASURED MassGIS 106656_910639 checked against USGS MA_Western_1_B24.
Sources and side notes in out/research/na312-300.md.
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


NAME = "cloud_na312_300"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-300": -0.09}
IDS = ["na312-300"]
ANGLE = 6
SHIFT = (0.544, 0.763, 0)
WALL, TRIM, SIDING = '#dfdfd6', '#eceae0', 'clapboard'


def draw(m,lod):
    pitch(m,-4.15,2.9,[(-4.6,2.94),(-1.32,4.94),(1.9,3.04)],2.75,'#94938c',True,'roof_seam')
    pitch(m,-2.95,1.8,[(1.89,3.03),(3.5,2.32)],2.15,'#777970',True,'roof_seam')
    m.box(-1.58,-1.05,2.28,2.86,4.42,5.81,'brick','#865444')
    m.box(-1.64,-.99,2.22,2.92,5.69,5.85,'brick','#714b40')
    def side(f,L):
        ops = {
            0:[W(1.32,1.08,.42,2.52,door=True,leaf='#434f52'), W(3.6,1.53,1,2.31,bars=(2,2)),W(5.68,.91,1,2.31)],
            1:[W(1.28,1.03,.45,2.55,door=True,leaf='#777e7c'), W(3.5,.87,.98,2.26)],
            2:[W(2.19,1.1,1,2.25)],
            4:[W(2.4,.78,.85,1.89,head=None)]
        }.get(i,[])
        wall(f,L,-1.2,h,WALL,ops,lod,SIDING)
        for x in (.08,L-.08):
            bx(f,x-.07,x+.07,0,.06,.03,h-.12,TRIM,'wood')
        bx(f,.025,L-.025,0,.09,h-.12,h+.015,TRIM,'wood')
        if i==0:
            bx(f,0,L,0,1.36,-.45,.414,'#999993','concrete')
            for x in (.15,2.48,4.8,L-.15):
                bx(f,x-.082,x+.082,1.13,1.29,.61,2.78,TRIM,'wood','')
                bx(f,x-.12,x+.12,1.09,1.33,.4,.64,'#a19d91','stone','')
            if not lod:
                lamp(f,2.11,2.08)
                for z in (.58,1.3):
                    bx(f,2.5,L-.1,1.26,1.34,z,z+.07,'#323b3c','metal','')
                for j in range(27):
                    x=2.55+j*.16
                    bx(f,x,x+.035,1.28,1.32,.65,1.3,'#303938','metal','')
            front = Mesh()
            steps(front,.29,2.35,.50,1.36)
            f.add(front,at=(0,0,-.08))
        if i==1:
            side_steps = Mesh()
            steps(side_steps,.31,2.23,.35)
            f.add(side_steps,at=(0,0,.10))
            if not lod:
                lamp(f,2.1,2.08)
                louvre(f,2.32,.52,3.26,3.69)
        if i in (2,4) and not lod:
            downpipe(f,.27,h-.22)
    for i,(a,b,h) in enumerate([
        ((-3.24,2.9),(-3.24,-4.15),2.75),((-3.24,-4.15),(1.9,-4.15),2.75),
        ((1.9,2.9),(-3.24,2.9),2.75),((1.9,-4.15),(1.9,2.9),2.75),
        ((3.5,-2.95),(3.5,1.8),2.15),((1.9,-2.95),(3.5,-2.95),2.15),
        ((3.5,1.8),(1.9,1.8),2.15)]):
        face(m,a,b,side)
    m.box(-4.6,-3.21,-4.14,2.89,2.68,2.745,'wood',TRIM)
