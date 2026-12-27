"""Williams Street house. MEASURED tall ridge, lower asymmetric link and hip.
FOUND dark roof group on MassGIS 2023 and https://www.openstreetmap.org/way/150082740
INFERRED two floors plus single-storey wings. MADE UP siding, bays and chimney.
"""
import os
import sys
import math
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (uv, turned, face, wall, W, bays, bx, q, shade, flat_roof, plant)

NAME = 'street_boxes_08_osm_150082740'
IDS = ['osm-150082740']

def draw(m,b,lod,pieces):
    r = uv(b['ring'],draw.angle)
    siding,trim = '#537675','#ede1ca'
    slate = '#48494b'

    def panel(points,roof=slate):
        m.poly(points,'roof_asphalt',roof)
        m.poly([(x,y,z-.14) for x,y,z in reversed(points)],'wood',trim)
        for a,c in zip(points,points[1:]+points[:1]):
            m.poly([(*a[:2],a[2]-.14),(*c[:2],c[2]-.14),c,a],'wood',trim)

    def gable(left,right,south,north,ridge,eave,peak):
        for y0,y1,h0,h1 in [(south,ridge,eave,peak),(ridge,north,peak,eave)]:
            panel([(left,y0,h0),(right,y0,h0),(right,y1,h1),(left,y1,h1)])

    gable(-9.94,.83,-10.11,-2.1,-6.66,5.93,8.56)
    gable(-1.14,7.29,-4.97,.93,-3.55,3.36,4.53)
    # The rear hip runs north, with a short ridge.
    a,c,d,e = [(x,y,3.24) for x,y in [(2.57,.21),(9.87,.21),(9.87,10.1),(2.57,10.1)]]
    s,t = (6.22,3.9,4.62),(6.22,6.35,4.62)
    for pts in [[a,c,s],[c,d,t,s],[d,e,t],[e,a,s,t]]:
        panel(pts,'#606465')
    for i,p in enumerate(r):
        end = r[(i+1)%len(r)]
        main = i in (0,1,2,11)
        high = (5.88 if i in (0,2) else 6.08) if main else (3.59 if i==3 else 3.28)
        def side(f,L):
            ops = []
            count = [3,4,2,2,1,1,3,2,2,1,1,3][i]
            for j,x in enumerate(bays(L,count,.15)):
                door = (i,j) in [(0,0),(9,0),(6,1)]
                if door:
                    ops.append(W(x,1.04,.12,2.22,door=True,leaf='#8e3f2b',depth=.24))
                    bx(f,x-.93,x+.93,0,.91,-.32,.12,'#948b7a','stone','')
                    if i==0:
                        if not lod:
                            q(f,3.1,3.72,6.62,7.23,.012,'#2c3e3e','metal')
                            for z in (6.64,6.75,6.86,6.97,7.08,7.19):
                                bx(f,3.1,3.72,.02,.065,z,z+.04,trim,'wood')
                            bx(f,x+.8,x+.98,0,.15,1.72,2.03,'#323839','metal')
                            bx(f,x+.83,x+.95,.15,.17,1.76,1.99,'#edd9b5','lit_glass')
                            bx(f,x-.36,x+.36,-.21,-.17,.32,.71,'#743328','wood')
                        f.extrude([(-1.18,2.52),(-1.18,2.66),(0,2.95),(0,2.81)],
                                  x-1.09,x+1.09,'roof_seam','#3f4949')
                        for u in (x-.62,x+.62):
                            bx(f,u-.07,u+.07,0,.07,.12,2.36,trim,'wood')
                        bx(f,x-.71,x+.71,0,.09,2.26,2.4,trim,'wood')
                else:
                    ops.append(W(x,1.02,.84,2.27,frame=trim,head=None,bars=(1,1)))
                if main:
                    ops.append(W(x,.98,3.83,5.29,frame=trim,head=None,bars=(1,1)))
            wall(f,L,-1.2,high,shade(siding,1 if main else .93),ops,lod,'clapboard')
            for u in (0,L-.115):
                q(f,u,u+.115,.08,high-.17,.014,trim,'wood')
            q(f,0,L,high-.17,high,.016,trim,'wood')
        face(m,p,end,side)
    # Fill the two high returns above the lower link.
    for p,end in [(r[3],(.44,-2.48)),((.44,-2.48),r[11])]:
        face(m,p,end,lambda f,L:q(f,0,L,3.16,5.88,0,siding,'clapboard'))
    for x in (-9.55,.44):
        points = [(x,-9.735,5.88),(x,-2.477,5.88),(x,-2.477,6.07),
                  (x,-6.66,8.48),(x,-9.735,6.09)]
        m.poly(points if x>0 else points[::-1],'clapboard',siding)
    for x in (-.787,6.92):
        pts = [(x,-4.6,3.16),(x,.56,3.16),(x,.56,3.33),(x,-3.55,4.46),(x,-4.6,3.57)]
        if x<0:
            pts = [(x,-2.48,3.16),(x,.56,3.16),(x,.56,3.33),(x,-2.48,4.13)]
        m.poly(pts if x>0 else pts[::-1],'clapboard',siding)
    m.box(-3.7,-3.02,-6.5,-5.86,7.72,9.14,'brick','#875544')
    m.box(-3.77,-2.95,-6.57,-5.79,9.14,9.26,'stone','#a39687')


draw.angle = 1.2
build = turned(draw)
