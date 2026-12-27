"""Pound Lane block. MEASURED shallow central crown from 2024 roof returns.
FOUND white roof and side parking on Esri World Imagery.
INFERRED commercial use. MADE UP all bays, door locations and finishes.
"""
import os
import sys
import math
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (uv, turned, face, wall, W, bays, bx, q, shade, flat_roof, plant)

NAME = 'street_boxes_08_ma_107214_896675'
IDS = ['ma-107214_896675']


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], draw.angle)
    blue = '#285052'
    # Almost flat membrane draining to all four sides.
    corners = [(*p,4.92) for p in ring]
    east,west = (5,0,5.14),(-6,0,5.14)
    for i, ridge in enumerate([[east],[west,east],[west],[east,west]]):
        a,c = corners[i],corners[(i+1)%4]
        m.poly([a,c]+ridge,'roof_membrane','#d9d9ce')
        def facade(f,L):
            n = [7,8,5,9][i]
            ops = []
            for j,x in enumerate(bays(L,n,.42)):
                entry = (i,j) in [(0,3),(3,7),(2,3)]
                if entry:
                    w = 1.06 if i==2 else 2.08
                    ops.append(W(x,w,.09,2.78,door=True,leaf=blue,frame=blue))
                    bx(f,x-w*.7,x+w*.7,0,.78,-.24,.09,'#aea79a','concrete','')
                    if i!=2:
                        if not lod:
                            for t in (-1,1):
                                u = x+t*1.26
                                bx(f,u-.09,u+.09,0,.11,1.75,2.2,blue,"metal")
                                bx(f,u-.062,u+.062,.11,.14,1.82,2.12,"#e4d7af","lit_glass")
                                bx(f,x+t*.54-.16,x+t*.54+.16,-.34,-.24,2.14,2.21,"#999993","metal")
                            bx(f,x-.035,x+.035,-.35,-.23,.11,2.77,blue,"metal")
                        bx(f,x-2.06,x+2.06,0,1.54,2.86,3.13,blue,'metal_panel','')
                        bx(f,x-2,x+2,.01,1.5,2.8,2.86,'#d8ceab','paint','')
                        for t in (-1,1):
                            bx(f,x+t*.97-.05,x+t*.97+.05,-.34,-.24,.09,2.78,blue,'metal')
                elif i == 2 and j==1:
                    ops.append(W(x,3.64,.08,3.55,glass='#8e9186',bars=(0,10),sill=False))
                elif i==0 or i==3 and j>=4:
                    ops.append(W(x,2.78,.55,2.79,bars=(2,0),frame=blue,head=None))
                elif i==1 and j%3!=0:
                    ops.append(W(x,2.18,1.35,2.84,bars=(1,0),frame='#536064',head=None))
                elif not lod and i in (2,3):
                    q(f,x-.58,x+.58,2.23,2.96,.012,'#353939','metal')
                    for k in range(6):
                        z = 2.26+.114*k
                        bx(f,x-.56,x+.56,.02,.065,z,z+.04,'#77776c','metal')
            wall(f,L,-1.2,3.86,shade('#ae784e',1-i*.023),ops,lod,'block')
            q(f,0,L,3.86,4.76,0,blue,'metal_panel')
            q(f,0,L,4.76,4.92,0,'#c5bdab','metal')
            if i==0:
                bx(f,L/2-3,L/2+3,0,.06,3.36,4.45,'#d6cfbd','metal_panel')
            if not lod:
                for x in (.28,L-.28):
                    bx(f,x-.065,x+.065,0,.1,.21,4.77,'#776e62','metal')
        face(m,ring[i],ring[(i+1)%4],facade)
    for x in (-10,-8.3):
        m.tube((x,4,4.93),(x,4,5.41),.13,n=8,slot='metal',color='#848683')


draw.angle = 18.93
build = turned(draw)
