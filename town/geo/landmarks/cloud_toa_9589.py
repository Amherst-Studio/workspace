"""Amity Cape. Survey 40521 and card 967 south, B24 twin ridges and link.
Unphotographed rear openings and east garage access inferred from the court.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_toa_9589'
IDS = ['toa-9589']


def build(b, lod, m, pieces):
    a = Mesh()
    white, siding, green = '#eeeae1', '#efeee7', '#243b32'
    roof, glass = '#82786b', '#354345'
    box = a.box

    def gable(x, X, y, Y, e, h, base):
        mid = (y+Y)/2
        box(x,X,y,Y,base,.29,'stone','#807970')
        a.extrude([(y,.29),(Y,.29),(Y,e),(mid,h),(y,e)],x,X,'clapboard',siding)
        for edge,d in [(y,-1),(Y,1)]:
            z = e-.23*(h-e)/(mid-y)
            u = edge+d*.23
            a.extrude([(u,z),(mid,h),(mid,h+.13),(u,z+.13)],x-.17,X+.17,'roof_asphalt',roof)
            box(x-.19,X+.19,u-.05,u+.05,z-.14,z+.02,'wood',white)
            for end in (x,X):
                box(end-.055,end+.055,edge-.06,edge+.06,.26,e,'wood',white)
                if not lod:
                    t = end+(-.17 if end==x else .17)
                    a.extrude([(u,z-.14),(mid,h-.14),(mid,h),(u,z)],t-.03,t+.03,'wood',white)
        if not lod:
            for end in (x+.11,X-.11):
                a.tube((end,y-.09,base),(end,y-.09,e),.047,slot='metal',color=white)

    gable(-5.42,6.29,-10,-.54,4.42,6.76,-.75)
    gable(-6.1,6.12,3.04,10.59,6.42,7.39,-1.09)
    # The link flares east above the recessed passage.
    box(-5.42,-2.2,-.55,3.31,-.72,5.79,'clapboard',siding)
    box(-2.21,-.39,.89,3.05,-.22,5.79,'clapboard',siding)
    box(-2.21,-.39,-.55,.9,2.94,5.79,'clapboard',siding)
    link = Mesh()
    link.extrude([(-2.65,5.77),(2.65,5.77),(0,6.8)],-4.7,3.35,'clapboard',siding)
    for s in (-2.87,2.87):
        link.extrude([(s,5.68),(0,6.8),(0,6.92),(s,5.8)],-4.7,3.36,'roof_asphalt',roof)
    a.add(link,(-2.94,0,0),pi/2)
    box(.12,1.25,-5.78,-4.86,6.2,8.16,'brick','#945f4c')
    box(.05,1.32,-5.85,-4.79,8.08,8.26,'brick','#785142')

    def sash(x,y,z,w,h,angle=0,shutters=False):
        f = Mesh()
        r = w/2
        f.box(-r,r,-.041,.015,0,h,'glass',glass)
        for j in (-1,1):
            if shutters:
                q = j*(r+.29)
                f.box(q-.21,q+.21,-.093,0,0,h,'wood',green)
                if not lod:
                    for k in range(17):
                        f.box(q-.18,q+.18,-.11,-.09,.08+k*.079,.103+k*.079,'wood','#344b40')
            if not lod:
                f.box(j*r-.05,j*r+.05,-.125,.01,.022,h-.022,'wood',white)
        if not lod:
            for t in (0,h/2,h):
                f.box(-r-.09,r+.09,-.16 if not t else -.1,0,t-.033,t+.033,'paint',white)
            for i in (-1,1):
                u = i*w/6
                f.box(u-.014,u+.014,-.069,-.036,.022,h-.022,'wood',white)
            if h>1:
                for t in (.25*h,.75*h):
                    f.box(-r,r,-.063,-.04,t-.013,t+.013,'wood',white)
        a.add(f,(x,y,z),angle)

    for x in (-4.24,-2.39,3.11,4.96):
        sash(x,-10,1.02,.87,1.54,shutters=True)
    for x in (-3.01,3.86):
        sash(x,-10,3.21,.88,.42)
    for side,angle in [(-5.42,-pi/2),(6.29,pi/2)]:
        for y in (-8.21,-5.39,-2.43):
            sash(side,y,1.04,.91,1.49,angle)
        sash(side,-5.27,4.43,.8,1.22,angle)
    for x in (-4.65,-1.52,1.58,4.57):
        sash(x,10.59,4.04,1.26,1.32,pi)
        if x<0:
            sash(x,10.59,1.03,1.26,1.32,pi)
    for x,angle in [(-6.1,-pi/2),(6.12,pi/2)]:
        for y in (4.59,6.92,9.08):
            sash(x,y,4.05,1.04,1.29,angle)
            if x<0:
                sash(x,y,.96,1.04,1.32,angle)
    for y in (5.06,8.6):
        box(6.11,6.17,y-1.38,y+1.38,.15,2.62,'wood','#c7c6bf')
        for t in (y-1.4,y+1.4):
            box(6.1,6.24,t-.08,t+.08,-.03,2.74,'wood',white)
        if not lod:
            for j in range(1,6):
                box(6.17,6.19,y-1.37,y+1.37,.15+j*.405,.18+j*.405,'metal','#96958f')
    # Thin apron taper, uphill end along edge 13.
    for y,Y,z,Z in [(3.47,6.81,-.058,-.05),(6.81,8.6,-.05,-.069),(8.6,10.23,-.069,-.062)]:
        v=[(6.12,y,.16),(7.62,y,z),(7.62,Y,Z),(6.12,Y,.16)]
        for t in (v[:3],[v[0],v[2],v[3]]):
            a.poly(t,'concrete','#98948d')

    # Glazed entry, with individually framed lights and pierced corner trim.
    box(-1.42,2.14,-11.6,-9.98,-.3,.30,'stone','#807970')
    box(-1.39,2.11,-11.56,-10,.30,2.85,'glass',glass)
    for x in (-1.42,2.14):
        box(x-.05,x+.05,-11.6,-10.14,.30,2.86,'wood',white)
        if not lod:
            for y in (-11.16,-10.44):
                sash(x,y,.55,.61,2.12,pi/2 if x>0 else -pi/2)
    box(-1.39,2.11,-11.61,-11.55,.36,2.83,'glass','#465554')
    for j in range(6):
        x = -1.4+j*.704
        box(x-.055,x+.055,-11.69,-11.57,.30,2.87,'wood',white)
        if not lod:
            for d in (-1,1):
                if 0<=j+d<=5:
                    a.tube((x,-11.73,2.51),(x+d*.26,-11.73,2.83),.037,n=6,color=white)
                    a.tube((x+d*.11,-11.73,2.57),(x+d*.11,-11.73,2.8),.044,n=6,color=white)
    for z in (.36,.99,1.59,2.21,2.83):
        box(-1.42,2.14,-11.66,-11.6,z-.028,z+.028,'wood',white)
    port = Mesh()
    port.extrude([(-1.8,2.83),(1.8,2.83),(0,4.02)],9.94,11.68,'clapboard',siding)
    for y in (-2,2):
        port.extrude([(y,2.7),(0,4.02),(0,4.16),(y,2.84)],9.87,11.88,'roof_asphalt',roof)
        port.extrude([(y,2.56),(0,3.88),(0,4.03),(y,2.71)],11.78,11.89,'wood',white)
    a.add(port,(.36,0,0),-pi/2)
    for j in range(3):
        box(-.39,1.11,-11.92-.31*j,(-11.60 if j==0 else -11.61-.31*j),-.31,.30-j*.175,'stone','#99948a')
    if not lod:
        box(.065,.655,-11.74,-11.62,.33,.59,'wood',white)
        for u in (.03,.69):
            box(u-.025,u+.025,-11.749,-11.61,.39,2.22,'wood',white)
        for u in (-1.04,-.34,.36,1.06,1.76):
            box(u-.014,u+.014,-11.65,-11.604,.38,2.83,'wood',white)
        a.tube((.63,-11.76,1.26),(.63,-11.76,1.52),.022,slot='metal',color='#766047')
        for x in (-.32,1.04):
            for y,z in [(-11.82,.30),(-12.48,-.05)]:
                a.tube((x,y,z),(x,y,z+.88),.025,slot='metal',color=green)
            a.tube((x,-11.82,1.18),(x,-12.48,.83),.027,slot='metal',color=green)
    m.add(a,yaw=.064)
