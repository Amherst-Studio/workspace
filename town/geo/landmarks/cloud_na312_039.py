"""West curing barn. MEASURED 2024 gable, ridge north of centre.
FOUND pale long roof and dark red end in Esri Wayback 22252.
INFERRED drying barn. MADE UP shutters, sliding doors, loft and ironwork.
"""
import math
import os
import sys
from shapely.geometry import Polygon, box
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_035 import (Mesh, uv, face, wall, W, bx, q, lamp, downpipe, louvre,
                             FRAME, DARK, METAL, cap, entry, slider)

NAME = 'west_curing_barn'
IDS = ['na312-039']


def build(b,lod,m,pieces):
    f = Mesh()
    corners = uv(b['ring'],13.7972)
    plan = Polygon(corners)
    cap(f,[(plan.intersection(box(-26,-8,26,.093)),lambda x,y:10.489+.696*y),
           (plan.intersection(box(-26,.093,26,8)),lambda x,y:10.61827-.694*y)],
        'board_batten','#7f4236','roof_seam','#afa999',5.75)
    for i,a in enumerate(corners):
        def elevation(t,L):
            wall(t,L,-1.2,5.75,'#763e34',(),lod,'board_batten')
            bx(t,0,L,0,.068,-1,.19,'#77706a','stone')
            if i%2:
                for h in (.27,2.89,5.59):
                    bx(t,0,L,0,.12,h,h+.14,'#583731','wood')
                for j in range(14):
                    x = (j+.5)*L/14
                    bx(t,x-1.74,x-1.61,0,.15,.15,5.8,'#684035','wood')
                    if not lod:
                        for u in (x-1.09,x-.33,x+.43,x+1.19):
                            for h in (.45,3.07):
                                q(t,u-.24,u+.24,h,h+2.43,.012,'#382723','wood')
                                bx(t,u-.23,u+.16,.012,.073,h,h+2.43,'#894e3d','wood')
                                bx(t,u-.23,u+.08,.07,.1,h+.23,h+.29,DARK,'metal')
                bx(t,0,L,0,.18,5.79,5.95,'#a69179','wood')
            else:
                slider(t,6.55,5.3,.31 if i==0 else .21,5.15,'#603c31',lod)
                if not lod:
                    for x in (2.08,11.06):
                        louvre(t,x,1.07,3.7,4.8)
                        bx(t,x-.63,x+.63,0,.17,4.8,4.92,'#b19a80','wood')
                    bx(t,5.58,7.52,0,.085,6.13,7.91,'#50332c','board_batten')
                    for x in (5.55,6.55,7.55):
                        bx(t,x-.055,x+.055,.08,.13,6.1,7.96,'#a47d5e','wood')
                    lamp(t,3.31,2.62)
        face(f,a,corners[(i+1)%4],elevation)
    m.add(f,yaw=math.radians(13.7972))
