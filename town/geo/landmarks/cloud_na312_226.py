"""Yankee Candle Factory, Whately.
MEASURED  Spring USGS 18TXN694701 and 18TXN696701, low west wing,
north plant pads, sloping eastern roofs, duct paths and angled southeast spur.
FOUND  Map label and 2023/25 MassGIS imagery. White membrane, trailer banks
on east, west pedestrian walk and repeated roof lights.
INFERRED  Glazed entry on west walk, raised dock thresholds and plant functions.
MADE UP  Opening details, panels, colours, internal layout of plant clusters.
"""
import sys
from pathlib import Path

import shapely as sh
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_na312_265 import plan, planes, gable, edge, opening

NAME = 'whately_candle_factory'
IDS = ['na312-226']


def build(b,lod,m,pieces):
    land,t = plan(b,5.2)
    p = list(land.exterior.coords)
    q = Mesh()
    white = ('roof_membrane','#dddcd3')
    wall = ('metal_panel','#c5beb0')
    trim = '#776f66'
    blue = '#414f53'
    concrete = ('block','#b3a591')
    # Roof sheet changes follow the actual jogs, including the oblique spur.
    hall = sh.Polygon([p[i] for i in (2,3,4,7,8,12,13,16,17,18,21,22)])
    planes(q,hall,lambda x,y:8.51+.0006*y,white,wall,trim,.25)
    for indices,height in [((13,14,15,16),5.01),((4,5,6,7),5.49),
                           ((8,9,10,11,12),5.42),((18,19,20,21),8.73)]:
        planes(q,sh.Polygon([p[i] for i in indices]),lambda x,y:height,
               white,concrete,trim,.23)
    annex = sh.Polygon([p[i] for i in (22,23,24,0,1,2)])
    for low,high,h,g in [(-25,4,5.39,0),(4,10.3,6.7,.044),(10.3,25,8.53,.04)]:
        planes(q,annex & sh.box(50,low,76,high),lambda x,y:h-(x-52)*g,
               white,wall,trim)

    # East apron. The long loading banks stop at the central plant wing.
    for i,centers in [(2,[3+4.22*k for k in range(13)]),(21,[4,8.3,12.6,17,23,27.3,31.6,36])]:
        bank = Mesh()
        for x in centers:
            opening(bank,lod,x,3.1,.15,3.4,'overhead',blue,'#969b9b')
            if not lod:
                for a in (x-1.7,x+1.7):
                    bank.box(a-.14,a+.14,-.41,-.04,-.77,.08,'metal','#292c2b')
                    bank.box(a-.105,a+.105,-.36,-.04,.24,3.75,'metal','#373e40')
                bank.box(x-1.9,x+1.9,-.68,0,3.82,4.08,'metal',blue)
        edge(q,land,i,bank)

    office = Mesh()
    for x in [3,6,9,12,16,19,22,25,36,39,42,45,49,52,55,58]:
        opening(office,lod,x,2.54,1.88,1.91,'light',blue,'#425e68')
    for x in (29.9,31.34):
        opening(office,lod,x,1.08,1.32,2.1,'entry',blue,'#425966')
    for x in (28.1,33.14):
        opening(office,lod,x,1.86,1.39,2.11,'light',blue,'#425e68')
    office.box(26.8,34.48,-2.95,.05,4.32,4.62,'metal',blue)
    for x in (27.1,34.15):
        office.box(x-.12,x+.12,-2.78,-2.54,-.22,4.32,'metal',blue)
    if not lod:
        # The west walk climbs almost a metre from the canopy to the lobby.
        office.box(26.6,34.7,-.77,.03,.41,1.15,'concrete','#aba69c')
        for k in range(6):
            depth = .78 + k*.37
            office.box(29.01,32.27,-depth-.36,-depth,-.12,1.055-.142*k,'concrete','#aaa699')
        for x in (1,14,23.5,37.5,47,60.5):
            office.box(x-.12,x+.12,-.25,.02,.06,4.7,'block','#998870')
        for x in (27.7,33.6):
            office.box(x-.32,x+.32,-2.25,-1.9,4.22,4.32,'lit_glass','#ecd8b1')
    edge(q,land,14,office)

    # The other west walk enters the full-height production building.
    # Individual service walks lie above and below the loading yard.
    thresholds = {12:[.24,.33,.36], 17:[.20,.22,.22], 7:[.08,.17],
                  5:[.05], 20:[-.47,-.91], 23:[-1.03,-.97], 0:[-1.06], 19:[-.24]}
    for i,doors,vents in [(12,[18,72,74],[6,29,38,47,56,65,81]),
                          (17,[9,56,103],[20,34,48,63,78,92]),
                          (7,[11,47],[5,20,32,54]),(5,[7],[15,21]),
                          (20,[9,30],[16,22]),(23,[6,20],[12,24]),
                          (0,[7],[3,12]),(19,[5],[])]:
        side = Mesh()
        for x,sill in zip(doors,thresholds[i]):
            opening(side,lod,x,1.25,sill,2.1,'entry',blue,'#566461')
        if i==12:
            side.box(70,76,-2.8,.05,3.33,3.62,'metal',blue)
        if not lod:
            for x in vents:
                opening(side,lod,x,2.6,3 if i in (5,23) else 5.2,1.27,'vent',trim,'#494e50')
            for x in range(2,int(sh.LineString(p[i:i+2]).length),12):
                h = 5 if i in (5,23) else 7.35 if i==0 else 8.1
                side.box(x,x+.19,-.16,.01,-1.63,h,'metal','#9d9990')
        edge(q,land,i,side)

    # The large air handlers have raised fan housings above dark kerbs.
    def unit(x,y,w,d,z,h):
        q.box(x-w/2,x+w/2,y-d/2,y+d/2,z,h,'metal_panel','#989994')
        if not lod:
            q.box(x-w/2+.1,x+w/2-.1,y-d/2+.1,y+d/2-.1,h,h+.09,'metal','#ccc9b7')
            for u in (-.24,.24):
                q.tube((x+w*u,y,h+.09),(x+w*u,y,h+.19),min(.2*w,.39*d),
                       n=12,slot='metal',color='#484f52')
    for x,y,w,d,h in [(-28,29.5,11.4,5,11.5),(3.5,42,10,4.8,11.8),
                      (-31,-21,4.6,4,10.7),(-15,-21,5,4,10.7),(2,-21,4,4,10.7),
                      (41,-11,9,6,10.3),(35,17,4,9,10.7),(-57,59,3.4,3,10.2),
                      (-57,-61,4,5,10.2),(9,-75,4,4,10.2),(9,-61,4,3.5,10.2)]:
        unit(x,y,w,d,8.24,h)
    for x in (-59,-52):
        unit(x,82.6,3.4,5.7,5.35,10.9)
    unit(57,-82,3.3,3.1,8.5,10.32)
    for x,y,w,d,z,h in [(54,19.6,35,1.65,10,10.91),(51,12,33,1.9,10,10.9),
                        (62,-5.6,16,1.7,7.1,8.02),(64,4.8,13,1.6,7.25,8.12),
                        (-2,51,56,1.46,9.5,10.82)]:
        q.box(x-w/2,x+w/2,y-d/2,y+d/2,z,h,'metal','#a8adae')
        for u in (-.45,0,.45):
            q.box(x+u*w-.32,x+u*w+.32,y-.4,y+.4,5.2 if x>50 else 8.4,z,'metal',trim)
    if not lod:
        for y in (-74,-59,-44,-29,-14,1,16,31,46,61,75):
            for x in (-51,-35,-19,-3,13,29,45):
                if (y in (-14,16,31) and x>=29) or (y==31 and x==-35):
                    continue
                h=8.51+.0006*y
                q.box(x-1,x+1,y-.87,y+.87,h-.06,h+.21,'metal','#a7a599')
                q.box(x-.9,x+.9,y-.77,y+.77,h+.21,h+.31,'glass','#718085')
        for y in (-51,-18,54):
            q.box(-48,32,y-.24,y+.24,8.39,8.9,'metal','#aaa99f')
        q.box(-49,-48.46,-51,54,8.38,9.04,'metal','#aaa99f')
    m.add(q,yaw=t)
