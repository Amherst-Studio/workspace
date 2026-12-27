"""Leverett lane shed. MEASURED asymmetric eaves with ridge 1.02 m south.
FOUND pale green-grey long roof and east yard in Esri Wayback 22252.
INFERRED storage. MADE UP service entry, apron, windows, lights and vents.
"""
import math
import os
import sys
from shapely.geometry import Polygon, box
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_035 import (Mesh, uv, face, wall, W, bx, q, lamp, downpipe, louvre,
                             FRAME, DARK, METAL, cap, entry, slider)

NAME = 'leverett_lane_shed'
IDS = ['na312-061']


def build(b,lod,m,pieces):
    f = Mesh()
    corners = uv(b['ring'],-30.8264)
    plan = Polygon(corners)
    pitches = [(plan.intersection(box(-18,-6,18,-1.024)),lambda x,y:7.381+.641*y),
               (plan.intersection(box(-18,-1.024,18,6)),lambda x,y:6.077-.633*y)]
    cap(f,pitches,'board_batten','#777367','roof_seam','#99a89f',3.26)
    for i,a in enumerate(corners):
        def side(t,L):
            ops = []
            if i==2:
                ops = [W(25.1,1.08,.09,2.19,door=True,leaf='#415047')]
                ops += [W(x,1.6,1.55,2.89,bars=(2,0),head=None) for x in (3.4,8.3,13.2,18.1)]
            if i==0:
                ops = [W(x,1.26,1.36,2.67,bars=(1,0),head=None) for x in (5.5,27.6)]
            wall(t,L,-1.2,3.26,'#787465',ops,lod,'board_batten')
            if i==3:
                slider(t,3.35,4.56,.24,3.95,'#585445',lod)
            if lod:
                return
            if i==2:
                entry(t,25.1,.09)
                louvre(t,30,1.26,3.14,4.21)
                bx(t,26.6,27,.01,.23,.91,1.56,METAL,'metal')
            if i==3:
                lamp(t,6.3,2.84)
                louvre(t,3.1,1.1,4.9,5.52)
            if i==1:
                louvre(t,4.97,1.8,3.34,4.52)
            if i in (0,2):
                h = 3.46 if i==0 else 4.72
                bx(t,0,L,0,.19,h-.13,h,'#555851','metal')
                for x in (.4,L-.4):
                    downpipe(t,x,h-.29)
            bx(t,.02,.15,0,.05,0,3.24,'#b3ae99','wood')
        face(f,a,corners[(i+1)%4],side)
    m.add(f,yaw=math.radians(-30.8264))
