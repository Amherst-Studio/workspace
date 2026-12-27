"""Whately connected house and high south wing.
MEASURED  2024 USGS 18TXN696701. Steep southern roof, low link, crossed north ridges.
FOUND  2023 and 2025 MassGIS imagery, drive east, two dormers and solar grid.
INFERRED  Residential use and garage, clapboard.
MADE UP  Window spacing, entry, trim, pane divisions and wall colours.
"""
import sys
from pathlib import Path

import shapely as sh
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_na312_265 import plan, planes, gable, edge, opening

NAME = 'whately_crossed_gables'
IDS = ['na312-217']


def build(b,lod,m,pieces):
    land,t = plan(b,4.7)
    q = Mesh()
    roof = ('roof_asphalt','#747679')
    wall = ('clapboard','#d5c8ad')
    trim = '#eee7d7'
    # Isolate the end wings before drawing the crossing central valleys.
    south = land & sh.box(-12,-18,12,-4.45)
    gable(q,south,1,-10.1,8.98,1,.996,roof,('board_batten','#93645a'),trim)
    west = sh.box(-14,5,-8,11)
    gable(q,land & west,1,7.24,5.03,.84,.75,roof,wall,trim)
    link = land & sh.box(-12,-4.45,12,.36)
    gable(q,link & sh.box(-12,-5,5.27,1),1,-.53,4.28,.85,.72,roof,wall,trim)
    gable(q,link & sh.box(5.27,-5,12,1),0,7.62,3.96,.54,.48,roof,wall,trim)
    cross = sh.Polygon([(-3.6,.36),(4.8,.36),(4.8,5.1),(-.31,7.08),(-3.6,5.95)])
    house = (land & sh.box(-8,.36,12,16)) - sh.box(4.8,.3,12,1.2)
    gable(q,house & cross,0,-.31,7.18,.30,.295,roof,wall,trim)
    gable(q,house-cross,1,7.81,7.75,.74,.81,roof,wall,trim)
    gable(q,land & sh.box(4.8,.36,12,1.2),1,-.5,4.23,.8,.75,roof,wall,trim)
    q.box(-3.81,-3.16,9,9.73,5.7,8.51,'brick','#8e6251')
    q.box(-3.88,-3.09,8.93,9.80,8.51,8.63,'stone','#bbb4a2')
    for x in (-6.1,.55):
        d = Mesh()
        d.box(-.81,.81,-.04,1.83,4.19,5.42,*wall)
        cap = Mesh()
        cap.extrude([(-.93,5.4),(.93,5.4),(0,6.05)],-.12,1.9,*roof)
        d.add(cap,yaw=1.57079633)
        opening(d,lod,0,.97,4.4,.89,'light',trim,'#4d626e')
        q.add(d,(x,11.98,0),yaw=3.14159265)
    # The steep array continues over the southern eave.
    def slope(x,y,h):
        return (x,y,8.98+y+10.1+h)
    def strip(l,r,a,b,h,slot,c):
        q.poly([slope(l,a,h),slope(r,a,h),slope(r,b,h),slope(l,b,h)],slot,c)
    q.extrude([(-15.69,3.29),(-14.39,4.59),(-14.39,4.705),(-15.69,3.405)],2.18,10.8,*roof)
    if not lod:
        for i in range(8):
            for j in range(4):
                x,y = 2.33+i*1.04,-15.42+j*1.17
                strip(x,x+1,y,y+1.1,.09,'glass','#334653')
    else:
        strip(2.33,10.61,-15.42,-10.8,.09,'glass','#334653')
    for i,lights in [(0,[2,5,8]),(1,[1.6,4.3,7]),(2,[2,8.4,12.6]),
                     (4,[1.36,6,9,11.3]),(5,[1.6,4.4,7.6,10.8]),
                     (6,[2]),(8,[1.7]),(9,[1.45,5.7]),(10,[1.6,4.35]),(13,[1.4,4.5])]:
        p = Mesh()
        for x in lights:
            opening(p,lod,x,1.02,1.32 if i in (5,6,8,9,10) else .94,1.32,'light',trim,'#405968')
        if i==2:
            opening(p,lod,4.4,3.35,-.79,2.57,'overhead',trim,'#b4a793')
            opening(p,lod,4.4,1.27,5.25,1.5,'light',trim,'#405968')
        if i==4:
            opening(p,lod,3.64,1.02,.23,2.1,'entry',trim,'#52665c')
            if not lod:
                for k in range(3):
                    p.box(2.76,4.51,-1.38+k*.31,-1.08+k*.31,-.78,-.29+k*.15,'stone','#a69986')
                p.box(2.5,4.77,-1.32,.05,3.1,3.26,'metal','#616260')
                for u in (2.65,4.62):
                    p.box(u-.07,u+.07,-1.24,-1.1,-.85,3.1,'wood',trim)
        if i==10:
            opening(p,lod,3,1,.35,2.1,'entry',trim,'#5c685a')
        edge(q,land,i,p)
    m.add(q,yaw=t)
