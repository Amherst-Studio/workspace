"""Three staggered gables off a loop drive.
FOUND MassGIS 2023 and 2025 show the western lean-to and light resurfacing.
INFERRED Access from the east gravel apron.
MADE UP Fenestration, board siding, fixtures and door types.
MEASURED MassGIS 106347_910558 checked against USGS MA_Western_1_B24.
Sources and side notes in out/research/na312-306.md.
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


NAME = "cloud_na312_306"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-306": 0.09}
IDS = ["na312-306"]
ANGLE = 4.6
SHIFT = (0.167, 0.248, 0)
WALL, TRIM, SIDING = '#978878', '#d5cdbb', 'board_batten'


def draw(m,lod):
    # North roof breaks steeper to the east. The shallower west pitch
    # meets an even lower strip which continues past the middle gable.
    pitch(m,1.4,15,[(-2,4.24),(2.68,6.07),(7.7,3.02)],2.79,'#888783',True,'roof_seam')
    pitch(m,1.4,9.7,[(-6.25,2.64),(-1.99,3.35)],2.43,'#b1afa9',True,'roof_seam')
    pitch(m,-4.7,1.4,[(-6.25,2.64),(-.51,3.61),(1.44,4.68),(4.8,2.68)],2.43,'#797974',True)
    pitch(m,-7.3,-4.69,[(-1.23,3.09),(1.44,4.68),(4.8,2.68)],2.43,'#797974',True)
    pitch(m,-15.45,-4.7,[(-8.3,2.77),(-4.49,4.53),(-1.22,2.98),(.55,2.68)],2.42,'#5f6365',True)
    def side(f,L):
        windows=[W(x,w,z,z+1.24,bars=(1,1),head=None) for x,w,z in lights]
        if entry:
            z = {6.06:.29, 4.13:.17, 8.07:-.30}[entry]
            windows.append(W(entry,1.08,z,z+2.10,door=True,leaf='#4b524b',depth=.17))
            bx(f,entry-.76,entry+.76,0,.55,z-.40,z,'#97958c','stone')
        wall(f,L,-1.24,h,shade(WALL,1-.02*(i%3)),windows,lod,SIDING)
        bx(f,.03,L-.03,0,.11,h-.11,h+.03,TRIM,'paint')
        if not lod:
            if entry:
                lamp(f,entry+.8,z+1.80)
            if i in (1,3,5,9):
                downpipe(f,.22,h-.25)
            if i==6:
                louvre(f,5.03,1.23,3.77,4.48)
            if i==0:
                louvre(f,3.85,1.1,2.82,3.45)
            if i==9:
                bx(f,6.4,6.91,0,.2,1.1,1.72,'#777770','metal')
                f.tube((6.66,-.09,-.36),(6.66,-.09,1.23),.04,slot='metal',color='#676664')
    perimeter=[(-8.3,-15.45),(.55,-15.45),(.55,-7.3),(4.8,-7.3),(4.8,1.4),
               (7.7,1.4),(7.7,15),(-2,15),(-2,9.7),(-6.25,9.7),(-6.25,-4.7),(-8.3,-4.7)]
    for i,(h,lights,entry) in enumerate([
        (2.42,[(1.55,1,.9),(6.83,1,.9)],None),(2.42,[(2.1,1.3,.93)],6.06),
        (2.43,[(2.56,1.44,.87)],None),(2.43,[(1.75,1,.88),(6.57,1.35,.84)],4.13),
        (2.79,[],None),(2.79,[(2.5,1.18,1),(5.1,1.18,1),(10.96,1.18,1)],8.07),
        (2.79,[(2.22,1.57,.82),(7.3,1.57,.82)],None),(2.79,[(2.68,1.17,.89)],None),
        (2.43,[],None),(2.43,[(1.56,1.37,.89),(4.53,1.37,.89),(11.25,1.09,.82)],None),
        (2.42,[],None),(2.42,[(3.28,1.35,.92),(7.35,1.35,.92)],None)]):
        face(m,perimeter[i],perimeter[(i+1)%12],side)
