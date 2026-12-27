"""Leverett brown roof house. MEASURED crossing gables and oblique low ell.
FOUND brown roof and light front fascia on Esri Wayback 22252.
INFERRED approach at south projection. MADE UP timber trim, windows and steps.
"""
import math
import os
import sys
from shapely.geometry import Polygon, box
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_035 import (Mesh, uv, face, wall, W, bx, q, lamp, downpipe, louvre,
                             FRAME, DARK, METAL, cap, entry, slider)
from shapely.ops import split
from shapely.geometry import LineString

NAME = 'leverett_brown_roof'
IDS = ['na312-049']


def build(b,lod,m,pieces):
    f = Mesh()
    corners = uv(b['ring'],35.3386)
    plan = Polygon(corners)
    pitches = []

    # Intersections in the frame of the northeast wing. The low ell
    # keeps its own bearing, 33 degrees off this axis.
    def region(points,z):
        pitches.append((plan.intersection(Polygon(points)),z))

    ell = plan.intersection(box(-16,3.02,16,15))
    for part in split(ell,LineString([(-20,15.505),(1,.158)])).geoms:
        p = part.representative_point()
        if .657*p.x+.899*p.y<.799:
            pitches.append((part,lambda x,y:.342*x+.457*y+4.991))
        else:
            for wing in split(part,LineString([(-20,19.66),(1,4.69)])).geoms:
                pt = wing.representative_point()
                if pt.y+.713*pt.x>5.4:
                    pitches.append((wing,lambda x,y:3.4))
                else:
                    pitches.append((wing,lambda x,y:5.79-.315*x-.442*y))

    # Valley intersections with the central, north-running ridge.
    region([(-16,3.02),(-16,-4.28),(-3.25,-4.28),(-.4,-6.9),(-.4,3.02)],
           lambda x,y:7.307+.564*x)
    region([(-.4,3.02),(-.4,-6.9),(3.92,-2.59),(.56,-.78),(4.28,3.02)],
           lambda x,y:6.839-.593*x)
    region([(.56,-.78),(15.5,-.78),(15.5,3.02),(4.28,3.02)],
           lambda x,y:6.068-.579*y)
    region([(.56,-.78),(3.92,-2.59),(4.68,-5.34),(15.5,-5.34),(15.5,-.78)],
           lambda x,y:6.971+.573*y)
    region([(-16,-4.28),(-16,-7.02),(4.68,-7.02),(4.68,-5.34),(3.92,-2.59),
            (-.4,-6.9),(-3.25,-4.28)],lambda x,y:3.219-.593*y)
    pitches.append((plan.intersection(box(-16,-10.1,4.68,-7.02)),lambda x,y:11.477+.58*y))
    pitches.append((plan.intersection(box(-16,-13,4.68,-10.1)),lambda x,y:4.92+.18*y))
    pitches.append((plan.intersection(box(4.68,-13,16,-5.34)),lambda x,y:3.46+.04*y))
    cap(f,pitches,'clapboard','#c8bfa9','roof_asphalt','#78574a',2.63)
    windows = {0:[2.3,4.63,6.98],1:[2.1,4.53,8.79,10.52,14.8],3:[1.6,4.43],
               8:[1.52,4.76],9:[1.47,3.46,5.45,7.5],10:[2.12],
               12:[2.09,5.46,7.67],13:[1.39,3.06,7.89],15:[1.97,6.67]}
    for i,a in enumerate(corners):
        def side(t,L):
            ops = [W(x,1.09,.91,2.29,head=None,bars=(1,1)) for x in windows.get(i,[])]
            if i in (13,15,1):
                x,h = {13:(5.48,.42),15:(4.27,.12),1:(12.65,.26)}[i]
                ops.append(W(x,1.08,h,h+2.1,door=True,leaf='#5e4436'))
            wall(t,L,-1.2,2.63,'#c9c0ac',ops,lod,'clapboard')
            if lod:
                return
            if i in (13,15,1):
                entry(t,x,h)
            if i==13:
                bx(t,4.52,6.43,.5,.94,-.3,.22,'#87837b','stone','')
                for u in (4.42,6.52):
                    bx(t,u-.07,u+.07,.18,.32,-.25,2.84,FRAME,'wood','')
            if i in (0,8):
                louvre(t,L/2,1.12,3.41,4.18)
            if i in (1,9,12,15):
                downpipe(t,.3,2.87)
            bx(t,.02,.12,0,.06,.05,2.62,FRAME,'wood')
        face(f,a,corners[(i+1)%len(corners)],side)
    m.add(f,yaw=math.radians(35.3386))
