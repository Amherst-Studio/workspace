"""Connected residence, transverse west gable and long offset east range.
FOUND MassGIS aerials reveal the low link and drive.
INFERRED Domestic use. MADE UP Wall finishes, doors and sash.
MEASURED MassGIS 106665_910791 checked against USGS MA_Western_1_B24.
Sources and side notes in out/research/na312-303.md.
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


NAME = "cloud_na312_303"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-303": -0.33}
IDS = ["na312-303"]
ANGLE = 4.45
SHIFT = (-.474, 1.295, 0)
SIDING, WALL, TRIM = 'clapboard', '#d9d5c9', '#e4e2d7'


def draw(m,lod):
    pitch(m,-13.93,-1.12,[(-19.4,6.31),(-15.89,8.28),(-12.78,6.31)],6.09,'#6e706b',True)
    pitch(m,-12.85,-3.29,[(-13.95,3.61),(-11.94,3.81)],3.35,'#747572')
    # Very shallow hip behind the gable.
    a,b,c,d=(-12.84,-11.94,6.18),(-3.24,-11.94,6.18),(-3.24,-2.62,6.18),(-12.84,-2.62,6.18)
    e,f=(-9.8,-7.68,6.93),(-8.05,-7.68,6.93)
    for plane in ([a,b,f,e],[b,c,f],[c,d,e,f],[d,a,e]):
        m.poly(plane,'roof_asphalt','#434341')
    pitch(m,-3.28,6.2,[(-7.55,3.3),(-4.72,4.86),(-2.58,3.32)],3.09,'#767269')
    pitch(m,4.44,20.06,[(-2.61,3.4),(1.95,6.26),(5.89,3.87),(11.28,2.97)],2.78,'#97948c',slot='roof_seam')
    m.box(-9.7,-8.97,-7.95,-7.28,6.68,7.55,'brick','#8e5946')
    def exterior(f,L):
        windows=[]
        for x in bays:
            windows.append(W(x,1,.97,2.45))
            if h>5:
                windows.append(W(x,.98,3.82,5.33))
        if door and h > 5:
            windows.append(W(door,.98,3.82,5.33))
        if door:
            base = {6.36:.13, 8:.45, 7.7:.29, 5:.13}[door]
            windows.append(W(door,1.08,base+.35,base+2.45,door=True))
            flight = Mesh()
            steps(flight,door-.87,door+.87,.35)
            f.add(flight,at=(0,0,base))
            lamp(f,door+.76,base+2.18)
        wall(f,L,-1.2,h,WALL,windows,lod,SIDING)
        bx(f,.05,L-.05,0,.09,h-.12,h+.02,TRIM,'paint')
        if not lod:
            downpipe(f,.3,h-.23)
    for a,b,h,bays,door in [
        ((-19.4,-1.12),(-19.4,-13.93),6.09,[1.4,3.83,8.93,11.41],6.36),
        ((-19.4,-13.93),(-12.78,-13.93),6.09,[1.72,4.84],None),
        ((-12.78,-1.12),(-19.4,-1.12),6.09,[1.4,4.8],None),
        ((-12.78,-13.93),(-12.78,-1.12),6.09,[],None),
        ((-12.84,-11.94),(-3.24,-11.94),6.18,[2,4.8,7.9],None),
        ((-3.24,-11.94),(-3.24,-2.62),6.18,[1.8,4.14],None),
        ((-3.24,-2.62),(-12.84,-2.62),6.18,[1.7,7.92],None),
        ((-12.85,-13.95),(-3.29,-13.95),3.35,[2,4,6],8),
        ((-3.29,-13.95),(-3.29,-11.94),3.35,[],None),
        ((-3.28,-7.55),(6.2,-7.55),3.09,[2,5],7.7),
        ((6.2,-7.55),(6.2,-2.58),3.09,[],None),
        ((6.2,-2.58),(-3.28,-2.62),3.09,[2,5,8],None),
        ((4.44,-2.61),(20.06,-2.61),2.78,[2,8,12],5),
        ((20.06,-2.61),(20.06,11.28),2.78,[2,6],None),
        ((20.06,11.28),(4.44,11.28),2.78,[6,12],None),
        ((4.44,11.28),(4.44,-2.61),2.78,[3],None)]:
        face(m,a,b,exterior)
