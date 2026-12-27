"""Center Street corner at Center Court.
MEASURED 2024 two front dormers, low rear roof, mansard and two raised returns.
FOUND https://www.openstreetmap.org/way/55661014 and World Imagery.
INFERRED front south, two floors and attic. MADE UP ochre siding, doors and windows.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_street_boxes_05_ma_106410_897109 import (
    Mesh, roof, slope, flat, wall, np, math, CREAM, INK, sign, width)

NAME = 'cloud_street_boxes_05_ma_106606_897199'
IDS = ['ma-106606_897199']

from cloud_street_boxes_05_ma_106410_897109 import capped_roof

CLAP = '#bf905a'
TRIM = '#e6dabe'
SASH = '#444942'
TILE = '#514f4b'


def build(b,lod,m,pieces):
    r=np.array(b['ring'])
    for j,n in enumerate([1,2,3,6,5,4]):
        wall(m,lod,r[j],r[(j+1)%6],7.04,n,[(.76,2.83),(4.03,6.05)],
             'clapboard',CLAP if j in (4,5,0) else '#b88857',TRIM,SASH,
             {4:2,1:0}.get(j,-1),entry='#5a2c32',panes=2,span=.43)
    roof(m,r,[flat(7.32)],7.04,TRIM,'#4f4d46','roof_membrane')
    a=math.radians(-13.64)
    coords=r@[[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]
    f=Mesh()
    # South pitch and the shallow fall to the internal court.
    capped_roof(f,[coords[4],coords[5],[7.77,-2.86],[-6,-2.86]],
                [np.array([0,.827,15.95]),np.array([0,-.13,9.38]),flat(10.21)],
                7.32,TILE,TILE,over=.33)
    # Short returns flank the exposed portion of the back deck.
    for x,X,plane in [(-5.97,-.57,[.77,0,11.65]),(4.58,7.76,[-.837,0,14.68])]:
        capped_roof(f,[(x,-4.7),(X,-4.7),(X,1.91),(x,1.91)],
                    [np.array(plane),flat(9.86)],6.96,TILE,TILE,over=.32)
    for x in (-2.63,4.49):
        # Paired attic projections, with shallow shed tops.
        f.box(x-1.19,x+1.19,-9.54,-7.04,7.41,9.62,'wall_shingle',TRIM,skip='f')
        w=Mesh()
        wall(w,lod,(x-1.19,-9.54),(x+1.19,-9.54),9.62,1,[(8.09,9.43)],
             'wall_shingle',TRIM,TRIM,SASH,span=.51)
        w.f=[face for face in w.f if max(w.v[k][2] for k in face[0])>.1]
        w.v=[(u,v,max(z,7.41)) for u,v,z in w.v]
        f.add(w)
        capped_roof(f,[(x-1.19,-9.54),(x+1.19,-9.54),(x+1.19,-7),(x-1.19,-7)],
                    [np.array([0,.18,11.57])],9.62,TRIM,TILE,over=.16)
    f.box(-5.45,-4.67,-6.9,-5.33,8.8,10.95,'brick','#844637',skip='d')
    f.box(-5.51,-4.61,-6.96,-5.27,10.95,11.08,'stone','#bba995',skip='d')
    # Painted entrance hood with brackets integral to its ends.
    f.extrude([(-10.59,2.62),(-10.59,2.82),(-9.58,3.17),(-9.58,2.62)],-.57,2.28,'wood',TRIM)
    if not lod:
        for x in (-.46,2.03):
            f.box(x,x+.13,-10.56,-9.62,2.55,2.63,'wood',SASH)
    m.add(f,yaw=a)
