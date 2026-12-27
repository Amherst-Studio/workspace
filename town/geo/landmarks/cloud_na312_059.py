"""Leverett connected farmstead. MEASURED opposed end ridges and low link.
FOUND red roofs with grey connector in Esri Wayback 22252.
INFERRED mixed agricultural use. MADE UP bays, sliders, lamps and sash.
"""
import math
import os
import sys
from shapely.geometry import Polygon, box
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_035 import (Mesh, uv, face, wall, W, bx, q, lamp, downpipe, louvre,
                             FRAME, DARK, METAL, cap, entry, slider)

NAME = 'leverett_court'
IDS = ['na312-059']


def build(b,lod,m,pieces):
    f = Mesh()
    corners = uv(b['ring'],-26.714)
    plan = Polygon(corners)
    pitches = []

    def section(region,z):
        pitches.append((plan.intersection(region),z))

    # West range, and the lower transverse link up to the change in colour.
    section(box(-21,-15,-14.89,10),lambda x,y:17.836+.654*x)
    section(box(-14.89,-15,-9.4,10),lambda x,y:-1.574-.649*x)
    section(box(-9.4,-15,-.65,1.72),lambda x,y:-1.574-.649*x)
    section(box(-9.4,1.72,-.65,4.23),lambda x,y:2.965+.674*y)
    section(box(-9.4,4.23,-.65,10),lambda x,y:8.493-.633*y)
    # The two valleys meet the street gable just below its ridge.
    south = Polygon([(-.65,-4),(7,-4),(13.99,3.59),(-.65,3.59)])
    north = Polygon([(-.65,3.59),(13.99,3.59),(7.35,10),(-.65,10)])
    section(south,lambda x,y:6.594+.578*y)
    section(north,lambda x,y:10.97-.641*y)
    section(Polygon([(7,-4),(15.42,-4),(15.42,10),(7.35,10),(13.99,3.59)]),
            lambda x,y:.026+.617*x)
    section(box(15.42,-4,23,10),lambda x,y:18.993-.612*x)
    cap(f,pitches,'clapboard','#c3b8a1','roof_seam','#a3604a',2.73)
    # The link reads silver from above.
    for cell,z in pitches[3:5]:
        f.poly([(x,y,z(x,y)+.028) for x,y in list(cell.exterior.coords)[-2::-1]],
               'roof_seam','#797e7b')

    lights = {0:[2.6,7.4,12.2],2:[3.2,10.2],3:[1.4,3.26,5.12,10.55,12.55],
              5:[1.2,5.8],7:[1.85,7.43],8:[1.8,4.24,7.43,9.85],
              9:[2.04,4.62,7.2,12.5,15.35,18.2,23.6,26.4,29.2]}
    for i,a in enumerate(corners):
        def elevation(t,L):
            windows = [W(x,1.04,1.2,2.52,head=None,bars=(1,1)) for x in lights.get(i,[])]
            if i==7:
                windows.append(W(4.65,1.08,.19,2.29,door=True,leaf='#3d4d44'))
            if i==3:
                windows.append(W(7.8,1.08,.49,2.59,door=True,leaf='#623d32'))
            wall(t,L,-1.2,2.73,'#8b5240' if i in (0,1,2,11) else '#c5bca8',
                 windows,lod,'board_batten' if i in (0,1,2,11) else 'clapboard')
            if i==1:
                slider(t,4.71,5.32,.17,4.14,'#623d32',lod)
            if lod:
                return
            if i==1:
                louvre(t,4.45,1.38,5.05,6.23)
                lamp(t,8.16,2.63)
            if i in (3,7):
                x,h = (7.8,.49) if i==3 else (4.65,.19)
                entry(t,x,h)
                bx(t,x-.91,x+.91,0,.78,h+2.37,h+2.53,'#63544a','metal')
                if i==3:
                    bx(t,x-.76,x+.76,.52,.88,-.04,.28,'#908877','stone','')
            if i in (3,5,7,8,9):
                for x in lights[i]:
                    if (i==9 and x>20) or (i==3 and x<9):
                        continue
                    bx(t,x-.59,x+.59,0,.058,3.73,5.19,FRAME,'wood')
                    q(t,x-.49,x+.49,3.83,5.09,.066,'#394649','glass')
                    bx(t,x-.51,x+.51,.06,.088,4.44,4.5,FRAME,'wood')
            if i in (0,2,3,8,9):
                downpipe(t,.35,3.64)
            bx(t,0,.14,0,.045,.04,2.72,FRAME,'wood')
        face(f,a,corners[(i+1)%len(corners)],elevation)
    m.add(f,yaw=math.radians(-26.714))
