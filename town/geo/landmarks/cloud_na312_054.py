"""Leverett long range. MEASURED west cross ridge, shallow middle, skew east wing.
FOUND dark roofing and south hardstand in Esri Wayback 22252.
INFERRED linked residential and work spaces. MADE UP doors, trim, sash and vents.
"""
import math
import os
import sys
from shapely.geometry import Polygon, box
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_035 import (Mesh, uv, face, wall, W, bx, q, lamp, downpipe, louvre,
                             FRAME, DARK, METAL, cap, entry, slider)

NAME = 'leverett_long_range'
IDS = ['na312-054']


def build(b,lod,m,pieces):
    f = Mesh()
    corners = uv(b['ring'],-15.4139)
    plan = Polygon(corners)
    pitches = []

    def region(points,z):
        pitches.append((plan.intersection(Polygon(points)),z))

    # West return and both valleys of the cross roof.
    region([(-32,-8),(-27.09,-8),(-27.09,10),(-32,10)],lambda x,y:25.841+.639*x)
    region([(-27.09,-8),(-22,-8),(-26.9,-1.25),(-21,10),(-27.09,10)],
           lambda x,y:-8.757-.638*x)
    region([(-26.9,-1.25),(-22,-8),(-17,-8),(-17,-1.25)],lambda x,y:9.19+.585*y)
    region([(-26.9,-1.25),(-17,-1.25),(-17,-.56),(-10.2,-.56),(-10.2,10),(-21,10)],
           lambda x,y:7.721-.547*y)
    region([(-17,-8),(-10.2,-8),(-10.2,-.56),(-17,-.56)],lambda x,y:8.026+.57*y)

    # Lower long roof and the shallow porch-facing break.
    region([(-10.2,-8),(7,-8),(7,-2.4),(-10.2,-2.4)],lambda x,y:5.485+.376*y)
    region([(-10.2,-2.4),(7,-2.4),(7,-.19),(-10.2,-.19)],lambda x,y:6.023+.599*y)
    region([(7,-8),(11.56,-8),(11.56,-.19),(7,-.19)],lambda x,y:6.03+.329*y)
    region([(-10.2,-.19),(11.56,-.19),(11.56,11),(-10.2,11)],lambda x,y:5.97-.299*y)

    # The eastern ridge gains 2.5 m northing over the length of the wing.
    region([(11.56,-9),(34,-9),(34,-1.21),(11.56,-3.8)],lambda x,y:10.994-.075*x+.655*y)
    region([(11.56,-3.8),(34,-1.21),(34,6.06),(11.56,3.45)],lambda x,y:4.413+.073*x-.629*y)
    region([(11.56,3.45),(34,6.06),(34,11),(11.56,11)],lambda x,y:3.41-.05*y)
    cap(f,pitches,'clapboard','#bfb39d','roof_asphalt','#423e39',2.74)

    bays = {1:[1.75,4.58,7.41,10.24,13],2:[1.5,4.28,7.18,10],
            3:[1.34,3.17,7.06],5:[1.68,4.15,7.85,10.68,16.28,20.7,23.32,26.02],
            7:[1.54,4.38],9:[1.97,4.92,15.87],10:[2.16,6.83],
            11:[2.17,6.44,10.66],13:[2.41],15:[1.88,5.61,9.38,15.45,18.96],17:[1.78,4.84]}
    doors = {3:(5.19,.37),5:(13.48,.18),9:(7.29,.09),15:(12.35,.31)}
    for i,a in enumerate(corners):
        def side(t,L):
            ops = [W(x,1.12,1.07,2.45,bars=(1,2),head=None) for x in bays.get(i,[])]
            if i in doors:
                x,h = doors[i]
                ops.append(W(x,1.08,h,h+2.1,door=True,leaf='#424a3d'))
            wall(t,L,-1.2,2.74,'#aa9277' if i in (8,9,10,11) else '#bdb29d',ops,lod,'clapboard')
            if i==9:
                slider(t,11.63,4.4,.07,3.57,'#624938',lod)
            if lod:
                return
            if i in doors:
                entry(t,*doors[i])
            if i==5:
                bx(t,11.91,15.05,0,1.37,2.73,2.92,'#494139','roof_asphalt')
                for x in (12.09,14.87):
                    bx(t,x-.086,x+.086,1.15,1.32,-.22,2.73,FRAME,'wood','')
                    bx(t,x-.16,x+.16,1.08,1.39,-.24,.29,'#887965','stone','')
            if i in (2,3):
                for x in bays[i]:
                    bx(t,x-.55,x+.55,0,.077,3.94,5.41,FRAME,'wood')
                    q(t,x-.45,x+.45,4.04,5.31,.088,'#37444c','glass')
                    bx(t,x-.46,x+.46,.08,.11,4.65,4.71,FRAME,'wood')
            if i==10:
                louvre(t,4.83,1.37,4.19,5.42)
            if i in (1,3,5,9,11,15):
                downpipe(t,.33,3.12)
            bx(t,.02,.15,0,.055,.01,2.74,FRAME,'wood')
        face(f,a,corners[(i+1)%len(corners)],side)
    m.add(f,yaw=math.radians(-15.4139))
