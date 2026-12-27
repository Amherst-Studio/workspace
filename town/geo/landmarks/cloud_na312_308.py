"""Quonquont Farm stock barn, twin silos and four ventilators.
FOUND Farm history photographs, west hay door and red south elevation.
INFERRED North service openings and east silo connections.
MADE UP Hardware, joint spacing and unseen trim.
MEASURED MassGIS 106462_911198 checked against USGS MA_Western_1_B24.
Sources and side notes in out/research/na312-308.md.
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


NAME = "cloud_na312_308"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-308": 0.14}
IDS = ["na312-308"]
ANGLE = 10.35
SHIFT = (-0.489, 1.176, 0)
SIDING, WALL, TRIM = 'board_batten', '#9e432e', '#783524'


def draw(m,lod):
    pitch(m,-22.65,19.1,[(-7.45,4.42),(-6.96,4.73),(-3.9,8.33),
                           (-1.05,9.81),(1.84,8.29),(4.97,4.52),(5.33,4.29)],
          4.09,'#aaa89d',slot='roof_seam')
    for x in (-16.52,-6.81,2.84,12.54):
        count=8 if lod else 16
        m.lathe([(.8,9.18),(.8,10.02),(.52,10.08),(.52,10.86),
                 (.76,10.87),(.72,11.21),(.28,11.54),(0,11.56)],
                count,(x,-1.05),'metal','#aaa9a1',False)
        if not lod:
            for h in (10.23,10.39,10.55,10.71):
                m.tube((x,-1.05,h),(x,-1.05,h+.072),.55,n=count,slot='metal',color='#494441',caps=False)
            m.tube((x,-1.05,11.5),(x,-1.05,11.96),.037,n=6,slot='metal',color='#55514c')
    # Separate the two near-touching rims at the valley.
    for y,peak,radius in [(-4.1,11.83,3.03),(2.23,12.02,3.04)]:
        n=16 if lod else 36
        x=20.68
        m.tube((x,y,-1.36),(x,y,9.05),radius,n=n,slot='brick',color='#864730')
        m.lathe([(radius,8.93),(3.14,9.08),(3.14,9.28),(2.07,peak-.84),
                 (.42,peak),(0,peak+.03)],n,(x,y),'roof_seam','#a7a197',False)
        if not lod:
            for h in (1.22,2.46,3.7,4.94,6.18,7.42,8.66):
                m.tube((x,y,h),(x,y,h+.052),radius+.03,n=n,slot='metal',color='#544439',caps=False)
    def slider(f,c,w,bottom,top):
        bx(f,c-w/2,c+w/2,.018,.126,bottom,top,'#8c3826','board_batten','')
        for x in (c-w/2,c,c+w/2):
            bx(f,x-.061,x+.061,.126,.2,bottom,top,'#b65a3c','wood')
        for z in (bottom+.08,top-.08):
            bx(f,c-w/2,c+w/2,.202,.23,z-.065,z+.065,'#b6583b','wood')
        if not lod:
            for a,b in [(c-w/2,c),(c,c+w/2)]:
                f.tube((a,-.17,bottom+.18),(b,-.17,top-.18),.068,n=4,slot='wood',color='#ae5036')
            bx(f,c-w*.69,c+w*.69,.21,.29,top+.04,top+.14,'#503f34','metal','')
            for x in (c-.16,c+.16):
                bx(f,x-.03,x+.03,.12,.24,bottom+.94,bottom+1.25,'#372f29','metal','')
    def end(f,L):
        wall(f,L,-1.4,4.09,WALL,[],lod,SIDING)
        if west:
            # Level foundation at the downhill jamb of the west hay entrance.
            bx(f,3.93,8.87,0,.32,-.31,.5,'#958c7f','stone')
            slider(f,6.4,4.83,.50,3.89)
            slider(f,6.4,3.78,5.27,7.95)
            if not lod:
                lamp(f,9.31,2.77)
                for x in (2.41,10.36):
                    louvre(f,x,.69,2.98,3.61)
    for west,a,b in [(True,(-22.65,5.33),(-22.65,-7.45)),(False,(19.1,-7.45),(19.1,5.33))]:
        face(m,a,b,end)
    def flank(f,L):
        sills = {5.91:-.46, 34.13:-1.23, 11.02:1.02, 36.21:1.10}
        ops=[W(x,1.1,sills[x],sills[x]+2.1,door=True,leaf='#843828') for x in personnel]
        for x in lights:
            ops.append(W(x,1.06,1.47 if south else 1.94,2.36 if south else 2.83,bars=(2,1),head=None,frame='#af8165'))
        wall(f,L,-2.05,4.09,shade(WALL,1 if south else .94),ops,lod,SIDING)
        for x,w in doors:
            slider(f,x,w,{11.13:-.63, 23.84:-1.14, 21.3:1.06}[x],3.46)
        for a,b in base:
            bx(f,a,b,.001,.072,-1.43,1.03,'#b5a78d','concrete')
        bx(f,.07,L-.07,0,.15,3.92,4.1,TRIM,'wood')
        if not lod:
            for x in personnel:
                lamp(f,x+.81,sills[x]+2.34)
                bx(f,x-.71,x+.71,0,.45,sills[x]-.42,sills[x],'#958c7f','stone')
            for j in range(1,34):
                x=j*1.21
                bx(f,x-.036,x+.036,.1,.31,3.81,3.95,'#5e3a2b','wood','')
            for x in (.38,L-.42):
                downpipe(f,x,3.72)
    for south,a,b,personnel,lights,doors,base in [
        (True,(-22.65,-7.45),(19.1,-7.45),[5.91,34.13],[15.4,18.73,29.77],
         [(11.13,3.86),(23.84,4.63)],[(0,5.28),(6.56,9.08),(13.23,21.39),(26.33,33.45),(34.81,41.75)]),
        (False,(19.1,5.33),(-22.65,5.33),[11.02,36.21],[5.6,8.3,14,17,26.3,29.3,32.3],
         [(21.3,4.3)],[(0,10.33),(11.7,19.01),(23.62,35.58),(36.88,41.75)])]:
        face(m,a,b,flank)
