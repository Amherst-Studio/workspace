"""Sunderland cross-wing house. MEASURED tall core, shallow skirts, cross ridge.
FOUND dark roof, south roof lights and drive east in Esri Wayback 22252.
INFERRED garage entry and south front. MADE UP sash, trim, steps and siding.
"""
import math
import os
import sys
from shapely.geometry import Polygon, box
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_035 import (Mesh, uv, face, wall, W, bx, q, lamp, downpipe, louvre,
                             FRAME, DARK, METAL, cap, entry, slider)

NAME = 'sunderland_cross_wing'
IDS = ['na312-038']


def build(b,lod,m,pieces):
    f = Mesh()
    corners = uv(b['ring'],9.2398)
    plan = Polygon(corners)
    pitches = []

    def patch(x0,y0,x1,y1,z):
        pitches.append((plan.intersection(box(x0,y0,x1,y1)),z))

    # The main ridge rises above three much shallower perimeter roofs.
    patch(-8.93,-8.94,1.08,-3.49,lambda x,y:12.739+.737*y)
    patch(-8.93,-3.49,1.08,1.97,lambda x,y:7.563-.746*y)
    patch(-12,-8.94,-8.93,1.97,lambda x,y:6.713+.266*x)
    patch(-12,-13,1.08,-8.94,lambda x,y:7.26+.308*y)
    patch(-12,1.97,1.08,13,lambda x,y:4.967-.234*y)

    # East cross-gable returns to the taller north garage wing.
    patch(1.08,-13,12,-8.48,lambda x,y:7.26+.308*y)
    patch(1.08,-8.48,12,-3.79,lambda x,y:11.224+.908*y)
    patch(1.08,-3.79,12,-1.1,lambda x,y:4.512-.863*y)
    patch(1.08,-1.1,4.32,3.55,lambda x,y:3.567+.907*x)
    patch(4.32,-1.1,8.6,1.32,lambda x,y:11.33-.89*x)
    patch(8.6,-1.1,12,1.32,lambda x,y:4.18-.06*x)
    patch(4.32,1.32,4.98,3.55,lambda x,y:3.567+.907*x)
    patch(1.08,3.55,4.98,13,lambda x,y:6.713+.266*x)
    patch(4.98,1.32,10.02,13,lambda x,y:12.617-.909*x)
    patch(10.02,1.32,12,13,lambda x,y:4.11-.06*x)
    cap(f,pitches,'clapboard','#bab5a6','roof_asphalt','#494642',3.22)
    windows = {0:[1.5],1:[1.51,3.88],3:[.86],5:[1.6,4.3,7.84],
               6:[2.2,4.1],7:[1.5,3.25,8.6,10.4],8:[2.09,6.5,9.6,14.48],
               9:[1.42,4.05,9.12,11.47,13.43]}
    doors = {9:(6.59,.12),7:(5.67,.13),2:(2.13,.11)}
    for i,a in enumerate(corners):
        def side(t,L):
            ops = [W(x,1.06,1.02,2.59,bars=(1,2),head=None) for x in windows.get(i,[])]
            if i in doors:
                x,h = doors[i]
                ops.append(W(x,1.08,h,h+2.1,door=True,leaf='#304749'))
            wall(t,L,-1.2,3.22,'#beb8a8',ops,lod,'clapboard')
            if i==4:
                for x in (2.66,7.57):
                    bx(t,x-1.97,x+1.97,0,.064,.12,2.69,'#766f62','wood')
                    if not lod:
                        for j in range(5):
                            bx(t,x-1.89,x+1.89,.06,.095,.17+.5*j,.62+.5*j,FRAME,'wood')
                        for u in (-1.2,0,1.2):
                            q(t,x+u-.47,x+u+.47,2.21,2.57,.105,'#334550','glass')
                if not lod:
                    lamp(t,5.13,2.46)
            if lod:
                return
            if i in doors:
                entry(t,*doors[i])
            if i in (5,7,8,9):
                downpipe(t,.32,3.4)
            if i==9:
                bx(t,5.14,8,0,1.18,2.77,2.93,'#575952','roof_asphalt')
                for u in (5.31,7.83):
                    bx(t,u-.07,u+.07,.96,1.1,-.22,2.77,FRAME,'wood','')
                    bx(t,u-.14,u+.14,.89,1.17,-.28,.32,'#938e83','stone','')
            bx(t,.02,.15,0,.06,.06,3.2,FRAME,'wood')
        face(f,a,corners[(i+1)%10],side)
    # Small lights visible in the south slope, above the porch roof.
    for x in (-7.45,-4.45,-1.45):
        for w,y0,y1,d,col,mat in ((.58,-8.31,-7.09,.048,FRAME,'metal'),
                                  (.46,-8.21,-7.19,.072,'#4b5b60','glass')):
            f.poly([(u,y,12.739+.737*y+d) for u,y in
                    [(x-w,y0),(x+w,y0),(x+w,y1),(x-w,y1)]],mat,col)
    # Two short ridges over the garage slope, around y=4.6 and 8.3.
    for center in (4.62,8.29):
        for y0,y1,h0,h1 in ((center-1,center,6.17,6.82),(center,center+1,6.82,6.17)):
            f.poly([(6.28,y0,h0),(9.04,y0,h0),(9.04,y1,h1),(6.28,y1,h1)],
                   'roof_asphalt','#484640')
            f.poly([(9.04,y0,4.37),(9.04,y1,4.37),(9.04,y1,h1),(9.04,y0,h0)],
                   'clapboard','#b6ad99')
        for sign in (-1,1):
            y = center+sign
            side = [(6.28,y,5.95),(9.04,y,4.37),(9.04,y,6.17),(6.28,y,6.17)]
            f.poly(side if sign<0 else side[::-1],'clapboard','#b6ad99')
        f.box(9.04,9.11,center-.58,center+.58,4.81,6.12,'wood',FRAME,'l')
        f.box(9.11,9.13,center-.47,center+.47,4.92,6.01,'glass','#364552','l')
        if not lod:
            f.box(9.13,9.16,center-.48,center+.48,5.44,5.5,'wood',FRAME,'l')
    f.box(-8.88,-8.16,-2.52,-1.72,8.22,10.98,'brick','#785144','d')
    f.box(-8.95,-8.09,-2.59,-1.65,10.98,11.12,'stone','#918a7a','d')
    m.add(f,yaw=math.radians(9.2398))
