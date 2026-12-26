"""UMass Physical Plant.
MEASURED stepped decks, tower and sloping atrium cap, rooftop housings.
FOUND south brickwork, windows, glazed entries and west overhang
https://commons.wikimedia.org/wiki/File:Physical_Plant,_University_of_Massachusetts_Amherst.jpg
https://www.flickr.com/search/?text=UMass%20Physical%20Plant
INFERRED mullions and piers, canopy dimensions.
MADE UP loading doors, east and rear openings, plant fittings.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (W, bikes, bx, face, lamp, louvre, plant, q, shade,
                               turned, wall)

NAME = 'codex_physical_plant'
IDS = ['toa-10782']
BRICK = '#ab5d49'
DARK = '#354446'
GLASS = '#344c55'
CAP = '#a35743'
ALLOY = '#b4bcbd'
BASE = '#a49d8f'


def light(x, w, z, h, bars=(1,1), **kw):
    return W(x,w,z,z+h,head=None,sill=False,frame=DARK,glass=GLASS,bars=bars,**kw)


def atrium(m, lod):
    # Short flat run, then a single shed down to the right.
    def high(x):
        return 11.26-max(0,x-11.24)*.69

    for a,b in ((8.9,11.24),(11.24,16.5)):
        za,zb = high(a),high(b)
        m.poly([(a,-39.9,za),(b,-39.9,zb),(b,-35.1,zb),(a,-35.1,za)],'roof_seam',DARK)
        for y,lo,hi,slot,color in ((-39.63,2.76,0,'glass',GLASS),(-39.9,None,0,'metal',DARK)):
            m.poly([(a,y,lo or za-.27),(b,y,lo or zb-.27),(b,y,zb-hi),(a,y,za-hi)],slot,color)
    for j in range(7):
        x = 8.9+7.6*j/6
        m.box(x-.055,x+.055,-39.77,-39.62,2.75,high(x)-.12,'metal',DARK,'bd')
    for j in range(10):
        z = 3.35+j*.79
        end = min(16.5,11.24+(11-z)/.69)
        m.box(8.9,end,-39.73,-39.61,z,z+.07,'metal',DARK,'b')
    m.box(8.9,16.5,-40.04,-39.58,2.49,2.77,'metal',DARK,'b')
    m.box(16.45,16.51,-39.6,-35.1,-1.12,high(16.5),'glass',GLASS,'ld')
    for z in range(1,8):
        m.box(16.51,16.59,-39.64,-35.1,z,z+.08,'metal',DARK,'l')
    m.box(8.9,16.5,-39.6,-35.1,-1.18,.38,'concrete',BASE,'db')
    def doors(f,L):
        wall(f,L,.39,2.49,DARK,[light(1.23,2.12,.39,2.1,door=True,leaf=DARK),
                                light(4.97,4.94,.5,1.94,(3,0))],lod,'metal')
    face(m,(8.9,-39.55),(16.5,-39.55),doors)


def lobby(f,L,lod):
    ops = [light(x,1.68,1.94,1.88,(0,0)) for x in
           (2,4.2,6.4,8.6,10.8,13,15.2,17.4,19.6,21.8,25,27.2,29.4)]
    ops += [light(34.9,2.14,.84,2.1,door=True,leaf=ALLOY),
            light(38.4,4.56,.89,2.1,(2,0)),light(37.17,6.94,3.08,1.18,(3,0))]
    wall(f,L,-1.2,4.81,BRICK,ops,lod)
    if not lod:
        for o in ops[:13]:
            q(f,o['x0'],o['x1'],3.19,3.27,-.13,DARK,'metal')
    bx(f,0,L,0,.1,4.73,4.87,CAP,'metal')
    bx(f,0,L,0,.11,.55,.96,BASE,'concrete')
    for x in (33.55,36.07,38.8,40.77):
        bx(f,x-.074,x+.074,0,.18,.86,4.41,ALLOY,'metal')
    bx(f,33.5,40.9,0,.25,2.98,3.09,ALLOY,'metal')
    bx(f,32.85,36.97,0,2.57,4.39,4.81,ALLOY,'metal_panel')
    bx(f,32.75,41,0,1.61,-1.1,.84,BASE,'concrete')
    for x in (33.48,36.33):
        f.tube((x,-1.34,.84),(x,-1.34,4.39),.17,n=12,slot='metal',color=ALLOY)
    for j in range(5):
        bx(f,33.16,36.58,1.61+j*.32,1.93+j*.32,-.6,.7-j*.14,BASE,'concrete')
    for x in (33.1,36.64):
        bx(f,x-.12,x+.12,1.6,3.24,-.65,.93,BASE,'concrete')
        if not lod:
            f.tube((x,-1.52,1.74),(x,-3.17,1.1),.032,slot='metal',color=ALLOY)
            for d,z in ((1.52,1.74),(3.17,1.1)):
                f.tube((x,-d,.8),(x,-d,z),.026,slot='metal',color=ALLOY)
    if not lod:
        for x in (33.44,34.93,36.42):
            bx(f,x-.09,x+.09,2.56,2.7,4.46,4.56,DARK,'metal')


def draw(m,b,lod,pieces):
    def deck(a,b,c,d,z):
        m.poly([(a,c,z),(b,c,z),(b,d,z),(a,d,z)],'roof_membrane','#d2d1ca')

    def edge(p,r,top,base=-1.2,kind=''):
        def draw_wall(f,L):
            ops = []
            if kind == 'office':
                n = round(L/6.6)
                span = L/n
                for j in range(n):
                    x = (j+.5)*span
                    for dx in (-1.39,1.39):
                        ops.append(light(x+dx,1.85,6.58,1.88))
                    if j in (0,n-1) and p[0] > 49:
                        ops.append(light(x,2.16,4.89,2.1,door=True,leaf=DARK))
                    elif p[0] <= 49:
                        ops.append(light(x,3.52,1.87,2.19,(3,2)))
                    if j:
                        for dx in (-.19,.19):
                            a = j*span+dx
                            bx(f,a-.09,a+.09,0,.17,max(.74,base),10.94,BRICK,'brick')
                if not lod and p[0] < 49:
                    bikes(f, 1.2, 7, 1.46, .45)
                    for x in (2,12.5,L-2):
                        lamp(f,x,4.7)
            elif kind == 'service':
                for j in range(int(L/6)):
                    x = (j+.5)*6
                    if j%3 == 0:
                        ops.append(light(x,1.14,.26,2.1,door=True,leaf=DARK))
                        if not lod:
                            lamp(f,x+1,2.53)
                    else:
                        bx(f,x-2,x+2,0,.11,.14,3.85,'#777a73','metal_panel')
                        if not lod:
                            for k in range(12):
                                q(f,x-2,x+2,.35+k*.28,.4+k*.28,.12,DARK,'metal')
                    ops.append(light(x,2.58,6.88,1.86,(2,1)))
            elif kind == 'upper':
                for j in range(12):
                    ops.append(light((j+.5)*L/12,1.98,6.89,2.35))
            elif kind == 'yard':
                if not lod:
                    for j in range(int(L/5)):
                        louvre(f,2.5+5*j,2,.26,.96)
            elif kind == 'tower':
                if not lod:
                    louvre(f,2.23,3.9,13.27,15.28)
                    bx(f,2.1,2.21,0,.12,13.23,15.36,BRICK,'brick')
            wall(f,L,base,top,shade(BRICK,.96 if kind == 'yard' else 1),ops,lod)
            bx(f,0,L,0,.07,top-.08,top+.09,CAP,'metal')
        face(m,p,r,draw_wall)

    # High shop and projecting north stair.
    deck(1.6,49.55,-35.1,15.2,11.38)
    edge((16.5,-35.1),(49.55,-35.1),11.58,kind='office')
    edge((49.55,-35.1),(49.55,15.2),11.58,kind='office')
    edge((49.55,15.2),(21.6,15.2),11.58,kind='service')
    edge((21.6,15.2),(15.2,15.2),11.58,9.48)
    edge((15.2,15.2),(1.6,15.2),11.58,kind='service')
    edge((1.6,15.2),(1.6,-35.1),11.58,4.65,'upper')
    edge((8.9,-35.1),(16.5,-35.1),11.58,7.5)
    deck(15.2,21.6,15.2,18.7,9.48)
    for p,r in zip([(21.6,15.2),(21.6,18.7),(15.2,18.7)],
                   [(21.6,18.7),(15.2,18.7),(15.2,15.2)]):
        edge(p,r,9.6)
    # Tall vent tower and glazed stair.
    deck(1.6,8.9,-39.7,-35.1,15.6)
    edge((1.6,-39.7),(8.9,-39.7),15.7,kind='tower')
    edge((8.9,-39.7),(8.9,-35.1),15.7)
    edge((8.9,-35.1),(1.6,-35.1),15.7,11.38)
    edge((1.6,-35.1),(1.6,-39.7),15.7)
    atrium(m,lod)
    # The parapet on the office block is cast concrete below the window line.
    m.box(-41.76,-.2,-40.17,-39.92,.46,.62,'concrete',BASE,'b')
    m.box(-41.77,-41.58,-40,-23.41,.46,.62,'concrete',BASE,'r')
    # Low office and link to shops.
    deck(-41.6,0,-40,-23.4,4.66)
    face(m,(-41.6,-40),(0,-40),lambda f,L: lobby(f,L,lod))
    edge((0,-40),(0,-35.1),4.81)
    edge((0,-35.1),(1.6,-35.1),4.81)
    edge((-13.5,-23.4),(-41.6,-23.4),4.81,1.28)
    edge((-41.6,-23.4),(-41.6,-40),4.81)
    deck(0,1.6,-35.1,-23.4,4.66)
    deck(-13.5,1.6,-23.4,3,4.66)
    deck(-13.5,1.6,3,15.2,5.26)
    edge((-13.5,3),(1.6,3),5.26,4.66)
    edge((1.6,15.2),(-13.5,15.2),5.26,1.28)
    edge((-13.5,15.2),(-13.5,3),5.26,1.28)
    edge((-13.5,3),(-13.5,-23.4),4.66,1.28)
    # Lower yard and long north finger.
    deck(-38.2,-13.5,-23.4,3.2,1.29)
    deck(-35.7,-13.5,3.2,10.5,1.29)
    deck(-38.2,-13.5,10.5,15.2,1.29)
    deck(-38.2,-7.8,15.2,43.1,1.29)
    deck(-7.8,2.1,15.2,32.7,1.29)
    deck(-7.8,5,32.7,71.6,2.03)
    edge((1.6,15.2),(2.1,15.2),1.29)
    edge((2.1,15.2),(2.1,32.7),1.29,kind='yard')
    edge((-7.8,32.7),(2.1,32.7),2.03,1.29)
    edge((2.1,32.7),(5,32.7),2.03)
    edge((5,32.7),(5,71.6),2.03,kind='yard')
    edge((5,71.6),(-7.8,71.6),2.03,kind='yard')
    edge((-7.8,71.6),(-7.8,43.1),2.03,kind='yard')
    edge((-7.8,43.1),(-7.8,32.7),2.03,1.29)
    edge((-7.8,43.1),(-38.2,43.1),1.29,kind='yard')
    edge((-38.2,43.1),(-38.2,10.5),1.29,kind='yard')
    edge((-38.2,10.5),(-35.7,10.5),1.29)
    edge((-35.7,10.5),(-35.7,3.2),1.29)
    edge((-35.7,3.2),(-38.2,3.2),1.29)
    edge((-38.2,3.2),(-38.2,-23.4),1.29,kind='yard')
    for x,y,w,d,h in ((33,5.5,5.4,11,2.72),(9,-25,6,3,2.16),(22,-18,2,2,1.4)):
        plant(m,x,y,11.37,w,d,h,lod)
    for x,y in ((-28,12),(-21,25),(-32,29)):
        plant(m,x,y,1.28,2,2,1.15,lod)
    if not lod:
        m.tube((2.5,-37,15.59),(2.5,-37,18.43),.047,slot='metal',color=DARK)


draw.angle = 18.36
build = turned(draw)
