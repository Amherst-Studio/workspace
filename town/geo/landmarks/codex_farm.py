"""Hadley Farm cross barn.
MEASURED footprint, paired roof slopes and central projections.
FOUND https://www.umass.edu/veterinary-animal-sciences/equine-rehabilitation-program
Equine facilities here. Esri aerial shows paired vents and a dark cross roof.
INFERRED stable use and east approach. MADE UP elevations, stall rhythm and paint.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import Mesh, face, wall, W, bx, lamp, downpipe, louvre, turned

NAME = 'codex_farm'
IDS = ['toa-9954']
PAINT = '#8b483c'
TRIM = '#ded9c8'
ROOF = '#757553'
EAVE = 3.49
RIDGE = 8.12
CROSS = 5.83
DETAIL = True


def elevation(f, length, kind, lod):
    center = length/2
    doors = []
    if kind == 'short':
        windows = []
    elif kind == 'stall':
        windows = [(i+.5)*length/6 for i in range(6)]
    elif kind == 'end':
        windows = [3.2, 7, length-7, length-3.2]
        doors = [center]
    else:
        windows = [2.1, length-2.1]
        doors = [center]
    openings = [W(x,1.38,1.1,2.44,bars=(1,1),frame=TRIM,head=None,sill=False)
                for x in windows]
    for x in doors:
        openings.append(W(x,3.48,.08,3.12,frame=TRIM,head=None,sill=False,bars=(1,0)))
    if kind == 'east':
        openings.append(W(4.08,1.09,.08,2.18,door=True,depth=.22,leaf='#533a31'))
    wall(f,length,-.8,EAVE,PAINT,openings,lod,'board_batten')
    for x in doors:
        for a in (x-1.68,x+.02):
            bx(f,a,a+1.66,-.2,-.14,.1,3.07,'#723c34','wood')
    if kind not in ('stall','short'):
        f.poly([(0,0,EAVE),(length,0,EAVE),(center,0,RIDGE if kind=='end' else CROSS)],
               'board_batten',PAINT)
    bx(f,0,length,0,.1,EAVE-.16,EAVE,TRIM,'wood')
    if lod or not DETAIL:
        return
    for x in windows:
        for a in (x-.72,x+.63):
            bx(f,a,a+.09,-.045,.065,1.06,2.47,TRIM,'wood')
        bx(f,x-.8,x+.8,-.04,.16,1.02,1.1,'#bcb6a2','wood')
        bx(f,x-.79,x+.79,0,.09,2.46,2.57,TRIM,'wood')
    for x in doors:
        bx(f,x-3.4,x+3.4,.06,.19,3.13,3.22,'#454540','metal')
        bx(f,x-1.84,x+1.84,-.2,.42,-.07,.085,'#aca79c','concrete')
        for k in (-1,1):
            mid = x+k*.85
            for z in (.24,1.5,2.91):
                bx(f,mid-.81,mid+.81,-.15,-.07,z,z+.11,TRIM,'wood')
            for a in (mid-.78,mid+.78):
                bx(f,a-.05,a+.05,-.13,-.05,.15,3.06,TRIM,'wood')
            for h in (.35,1.61):
                f.tube((mid+k*.73,.09,h),(mid-k*.73,.09,h+1.15),.061,n=4,slot='wood',color=TRIM)
            bx(f,x+k*.21-.025,x+k*.21+.025,-.15,.015,.95,1.32,'#242322','metal')
            lamp(f,x+k*2,2.68)
    if kind == 'east':
        bx(f,3.45,4.71,-.15,.23,-.18,.085,'#bcb8a9','concrete')
        bx(f,3.41,4.75,.01,.14,2.2,2.33,TRIM,'wood')
        bx(f,3.71,4.06,-.18,-.09,1.98,2.07,'#666664','metal')
        for a in (3.47,4.62):
            bx(f,a,a+.08,-.08,.09,.09,2.2,TRIM,'wood')
    if kind in ('west','end'):
        louvre(f,center,1.72,3.85,4.76)
    if kind == 'stall':
        bx(f,0,length,.08,.27,3.22,3.37,'#c3beb1','metal')
        downpipe(f,.32,3.04)
        for x in (0,length-.14):
            bx(f,x,x+.14,0,.055,-.4,3.18,TRIM,'wood')


def draw(m,b,lod,pieces):
    # Two intersecting pitched volumes. The lower roof dies into the main slope.
    # Central monitor, small roof lights and paired roof penetrations.
    m.box(-1.4,2.4,-1.9,1.9,8.47,10.98,'board_batten',PAINT)
    for i in range(4):
        a,b = [(-1,-1),(1,-1),(1,1),(-1,1)][i],[(1,-1),(1,1),(-1,1),(-1,-1)][i]
        def corner(p,r):
            return .5+r*p[0], r*p[1]
        m.poly([(*corner(a,2.16),10.98),(*corner(b,2.16),10.98),(.5,0,11.9)],
               'roof_asphalt',ROOF)
        if not lod:
            face(m,corner(a,1.9),corner(b,1.9),lambda f,L:louvre(f,L/2,2.95,9.57,10.84))
    if not lod:
        for k in (-1,1):
            for y in (-16,16):
                x = .5+k*6.1
                z = RIDGE-(RIDGE-EAVE)*6.1/13.25
                m.tube((x,y,z-.22),(x,y,z+.56),.24,slot='metal',color='#bababa')
                m.tube((x,y,z+.55),(x,y,z+.72),.39,.1,slot='metal',color='#efeddf')
            for j in (3.5,5,6.5):
                x = .5+k*j
                for y in (-1.52,1.52):
                    m.poly([(a,y+d,10.02-abs(a-.5)*4.12/11.55-abs(y+d)*1.83/5.3)
                            for a,d in [(x-.54,0),(x,-.56),(x+.54,0),(x,.56)]],
                           'glass','#828883')
    for side in (-1,1):
        def point(x,y,z):
            return (.5+side*x,side*y,z)
        def panel(points):
            m.poly([point(*p) for p in points],'roof_asphalt',ROOF)
        end = 20.65 if side>0 else 23.85
        for k in (-1,1):
            def patch(points):
                panel(points if k>0 else points[::-1])
            # Both ridges rise together through the crossing.
            patch([(0,0,9.95),(11.55,0,CROSS),(11.55,k*5.3,4.08),(0,k*5.3,RIDGE)])
            patch([(11.55,0,CROSS),(end+.28,0,CROSS),
                   (end+.28,k*7.3,3.37),(13.6,k*7.3,3.38),(11.55,k*5.3,4.08)])
            patch([(0,k*5.3,RIDGE),(11.55,k*5.3,4.08),(13.6,k*7.3,3.38),
                   (13.6,k*32.7,3.38),(0,k*32.7,RIDGE)])

        def edge(a,b,kind):
            face(m,point(*a,0)[:2],point(*b,0)[:2],lambda f,L:elevation(f,L,kind,lod))
        edge((-13.25,-32.35),(13.25,-32.35),'end')
        edge((end,-7),(end,7),'east' if side>0 else 'west')
        for y0,y1 in [(-32.35,-7),(7,32.35)]:
            edge((13.25,y0),(13.25,y1),'stall')
        for k in (-1,1):
            a,c = (end,13.25) if k>0 else (13.25,end)
            edge((a,k*7),(c,k*7),'short')


draw.angle = -5.62
build = turned(draw)
