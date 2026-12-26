"""Machmer Hall.
MEASURED courtyard, raised crossbar, roof fans, landings.
FOUND brick, alternating ribbon and paired lights, stone entrance and stairs
https://www.flickr.com/search/?text=Machmer%20Hall
INFERRED wing symmetry, floor spacing, air conditioner distribution.
MADE UP obscured bays, service details and reverse stair.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (W, bx, face, lamp, louvre, plant, q, shade,
                               turned, uv, wall)

NAME = 'codex_machmer'
IDS = ['toa-10767']
BRICK = '#814637'
STONE = '#c1b9aa'
ALUMINUM = '#b5b7b2'


def vestibule(f, x, lod):
    for a in (x-2.13, x+1.94):
        bx(f, a, a+.19, 0, .19, 3.14, 8.26, STONE)
    bx(f, x-2.13, x+2.13, 0, .19, 8.26, 8.5, STONE)
    bx(f, x-2, x+2, 0, 1.3, -.65, 3.18, STONE)
    for j in range(9):
        bx(f, x-2, x+2, 1.3+j*.34, 1.64+j*.34, -.6, 3.05-j*.14, STONE)
    for s in (-1, 1):
        a = x+s*2.17
        bx(f, a-.17, a+.17, 0, 4.36, -.62, 3.55, BRICK, 'brick')
        bx(f, a-.21, a+.21, 0, 4.4, 3.55, 3.68, STONE)
        if not lod:
            a = x+s*1.86
            f.tube((a,-1,4.07), (a,-4.35,2.83), .038, slot='metal', color=ALUMINUM)
            for d, z in ((1, 4.07), (4.25, 2.88)):
                f.tube((a,-d,z-1), (a,-d,z), .032, slot='metal', color=ALUMINUM)



def portal(f, x):
    """Three glazed leaves behind a stone surround, with an opaque transom stripe."""
    z = 3.18
    bx(f,x-1.84,x+1.84,-.18,.1,z,z+.035,'#868888','metal')
    bx(f,x-1.82,x+1.82,-.16,-.04,5.22,5.5,ALUMINUM,'metal_panel')
    bx(f,x-1.81,x+1.81,-.145,-.12,5.69,5.98,'#98a5aa','metal_panel')
    for j in range(3):
        c = x+(j-1)*3.67/3
        for a in (c-.59,c+.49):
            bx(f,a,a+.1,-.18,-.077,z+.035,z+2.05,ALUMINUM,'metal_panel')
        for lo,hi in ((.04,.19),(.84,.93),(1.94,2.05)):
            bx(f,c-.49,c+.49,-.18,-.08,z+lo,z+hi,ALUMINUM,'metal_panel')
        h = c+(.39 if j != 1 else -.39)
        bx(f,h-.044,h+.044,-.16,-.06,z+.89,z+1.23,'#777c7e','metal')
        bx(f,h-.022,h+.022,-.06,.025,z+.95,z+1.19,'#d3d1c8','metal')
        bx(f,c-.23,c+.23,-.08,.015,5.14,5.23,'#697176','metal')
        bx(f,c-.14,c+.14,-.11,.015,7.96,8.06,'#ffe2a0','lit_glass')
    for s in (-1,1):
        bx(f,x+s*1.75-.055,x+s*1.75+.055,-.09,-.035,5.45,8.2,ALUMINUM,'metal_panel')
    for j in range(9):
        d = 1.61+j*.34
        bx(f,x-1.94,x+1.94,d,d+.035,3.019-j*.14,3.052-j*.14,'#918981','metal')


def ground_frames(f, ops):
    for o in ops:
        a,b,z,t = (o[k] for k in ('x0','x1','z0','z1'))
        if z >= 4 or o.get('door') or z == 3.18:
            continue
        for u in (a,b-.075):
            bx(f,u,u+.075,-.17,-.064,z+.014,t-.014,ALUMINUM,'metal_panel')
        bx(f,a+.075,b-.075,-.17,-.06,t-.085,t,ALUMINUM,'metal_panel')
        n = o['bars'][0]+1
        for j in range(1,n):
            u = a+(b-a)*j/n
            bx(f,u-.025,u+.025,-.15,-.08,z+.017,t-.09,ALUMINUM,'metal_panel')
        if b-a < 2:
            bx(f,a-.05,b+.05,0,.12,t,t+.085,STONE)


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], 17.1)
    # The higher transverse block continues over the inner edges of both wings.
    cross = [ring[9], ring[10], (20.25,-12.42), (-20.2,-12.42)]
    west = ring[:9]+[cross[3]]+ring[22:]
    east = [cross[2]]+ring[11:21]+[ring[21]]
    for poly, z in ((west,10.16), (east,10.16), (cross,11.8)):
        m.poly([(*p,z) for p in poly], 'roof_membrane', '#c9c9c2')
    for a, b1 in ((ring[8],cross[3]), (cross[2],ring[11]),
                  (cross[3],ring[22]), (ring[21],cross[2])):
        face(m, b1, a, lambda f,L: q(f,0,L,10.16,11.8,0,BRICK))

    for i, p in enumerate(ring):
        def facade(f, L):
            top = 11.8 if i in (8,9,10,21) else 10.16
            ops = []

            def light(x, w, z, h, bars, **kw):
                ops.append(W(x,w,z,z+h,head=None,frame=ALUMINUM,bars=bars,
                             glass='#34414a',depth=.19,**kw))

            if i in (0,18,20,22):
                reverse = i in (18,22)
                start = L-1.8 if reverse else 1.8
                sign = -1 if reverse else 1
                for floor in range(3):
                    z = .89+3.25*floor
                    for j in range(5):
                        x = start+sign*(j+.5)*6.84
                        light(x,6.77,z,2.12,(4,3),sill=False)
                        if not lod:
                            bx(f,x-3.42,x+3.42,0,.09,z-.095,z,STONE)
                            if (j+floor+i)%3 and floor < 2:
                                a = x+1.65
                                bx(f,a-.39,a+.39,-.16,.38,z+.028,z+.48,ALUMINUM,'metal_panel')
                                for k in range(5):
                                    q(f,a-.29,a+.29,z+.07+k*.08,z+.1+k*.08,.39,'#41464a','metal')
                            elif floor or j%2:
                                q(f,x-3.29,x+3.29,z+.71,z+2.01,-.176,'#939997','paint')
                    for j in range(2):
                        x = start+sign*(36+j*3.65)
                        if i in (0,18) and j == 1 and floor < 2:
                            if floor:
                                base = 2.94 if i == 0 else .32
                                light(x,1.2,base,2.1,(0,0),door=True,leaf=ALUMINUM)
                                if not lod:
                                    lamp(f,x+.79,base+2)
                                    bx(f,x-.95,x+.95,0,.95,-.8,base,STONE)
                            continue
                        if i == 0 and floor == 0:
                            continue
                        light(x,.91,z+.25,1.45,(0,1))
                if not lod:
                    for j in (4,17,30):
                        louvre(f,j,1.15,.23,.57)
            elif i in (19,23):
                for z in (4,7.3):
                    light(L/2,.95,z,1.62,(0,1))
                    for a in (L/2-.61,L/2+.49):
                        bx(f,a,a+.12,0,.28,z-.1,z+1.72,'#503831','metal')
                light(L/2,1.07,.14,2.1,(0,0),door=True,leaf=ALUMINUM)
                bx(f,L/2-.86,L/2+.86,0,.8,-.6,.14,STONE)
                if not lod:
                    lamp(f,L/2-.86,2)
            elif i in (9,21):
                n = 10 if i == 9 else 7
                for j in range(n):
                    x = (j+.5)*L/n
                    for k in range(3):
                        z = 2.82+3.25*k if i == 9 else 1.1+3.75*k
                        light(x,1.74,z,1.54,(1,1))
                        if not lod:
                            for a in (x-.95,x+.87):
                                bx(f,a,a+.08,0,.1,z-.12,z+1.59,STONE)
                            if (j+k)%4 == 1:
                                bx(f,x+.12,x+.84,-.15,.29,z+.028,z+.51,'#b2afa5','metal_panel')
                                q(f,x+.19,x+.75,z+.07,z+.44,.3,'#555451','metal')
            elif i in (5,13):
                light(L/2,3.67,3.18,2.1,(2,0),sill=False)
                light(L/2,3.67,5.44,2.82,(2,1),sill=False)
                vestibule(f,L/2,lod)
                if not lod:
                    portal(f,L/2)
            if not lod:
                ground_frames(f,ops)
            wall(f,L,-1.1,top,shade(BRICK,1-.017*(i%3)),ops,lod)
            bx(f,0,L,0,.07,top-.16,top+.035,'#c1c1bb','metal')
        face(m,p,ring[(i+1)%len(ring)],facade)
    for x in (-21.5,21.5):
        for y in (-6,6.5,18.7):
            plant(m,x,y,10.14,1.38,1.35,.79,lod)
        if not lod:
            m.box(x-.14,x+.14,-6,19,10.15,10.32,'metal','#939793','d')


draw.angle = 17.1
build = turned(draw)
