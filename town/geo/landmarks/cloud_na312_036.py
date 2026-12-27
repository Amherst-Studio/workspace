"""East curing barn. MEASURED 2024 lidar, 0.696 slopes.
FOUND light ridge roof and red edges on Esri Wayback 22252.
INFERRED agricultural drying use. MADE UP vent boards, end doors and hardware.
"""
import math
import os
import sys
from shapely.geometry import Polygon, box
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_035 import (Mesh, uv, face, wall, W, bx, q, lamp, downpipe, louvre,
                             FRAME, DARK, METAL, cap, entry, slider)

NAME = 'east_curing_barn'
IDS = ['na312-036']


def build(b,lod,m,pieces):
    f = Mesh()
    corners = uv(b['ring'],11.6937)
    plan = Polygon(corners)
    red = '#814638'
    cap(f,[(plan.intersection(box(-26,-8,26,.099)),lambda x,y:10.407+.698*y),
           (plan.intersection(box(-26,.099,26,8)),lambda x,y:10.545-.696*y)],
        'board_batten',red,'roof_seam','#b2b0a1',5.64)
    for i,a in enumerate(corners):
        def siding(t,L):
            wall(t,L,-1.2,5.64,red,(),lod,'board_batten')
            if i in (0,2):
                slider(t,6.6,4.9,.23 if i==0 else .14,4.85,'#62392d',lod)
                if not lod:
                    lamp(t,9.6,3.12)
                    louvre(t,6.6,1.28,7.15,8.37)
                    bx(t,.14,L-.14,0,.11,5.53,5.68,'#a78161','wood')
                    for x in (2.1,11.1):
                        bx(t,x-.09,x+.09,0,.08,.18,5.52,'#573830','wood')
            else:
                # Narrow hinged curing boards between the heavy bent posts.
                for j in range(12):
                    u,v = j*L/12,(j+1)*L/12
                    bx(t,u+.04,u+.18,0,.105,.16,5.65,'#613b32','wood')
                    if lod:
                        continue
                    for off in (.53,1.33,2.13,2.93):
                        x = u+off
                        q(t,x,x+.42,.5,5.34,.013,'#352822','wood')
                        bx(t,x,x+.37,0,.069,.49,5.36,'#915140' if j%3 else '#884436','wood')
                        for h in (1.1,4.85):
                            bx(t,x,x+.18,.069,.089,h,h+.05,DARK,'metal')
                bx(t,0,L,0,.19,5.67,5.8,'#c0b4a2','wood')
            bx(t,0,L,0,.085,-1,.13,'#76716a','block')
        face(f,a,corners[(i+1)%4],siding)
    m.add(f,yaw=math.radians(11.6937))
