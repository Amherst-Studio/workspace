"""Computer Science, UMass Amherst.
MEASURED H plan, deck, central equipment cluster.
FOUND silver grid, narrow strip glazing, blue core and doors
https://commons.wikimedia.org/wiki/File:Computer_Science_building.jpg
https://commons.wikimedia.org/wiki/File:CICS_building.jpg
INFERRED panel pitch and courtyard orientation.
MADE UP service fittings, hidden end walls and junction behind the new labs.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import Mesh, W, bikes, bx, face, flat_roof, lamp, plant, q, turned, uv, wall

NAME = 'codex_computer_science'
IDS = ['toa-3556']
SILVER = '#d3d8df'
BLUE = '#5094ae'
FRAME = '#88b3c3'


def court_entry(f, x, lod):
    """Pair of aluminum leaves between fixed lights. Depth measured from panel face."""
    if lod:
        return
    bx(f,x-2.63,x+2.63,0,.76,-.4,.055,'#aaa8a2','concrete')
    bx(f,x-1.08,x+1.08,-.16,.12,.06,.09,'#8c9495','metal')
    for a in (-2.53,-1.16,-1.02,-.055,.915,1.10,2.46):
        bx(f,x+a,x+a+.085,-.15,-.018,.098,2.865,FRAME,'metal_panel')
    for lo,hi in ((.09,.205),(2.09,2.19),(2.79,2.89)):
        bx(f,x-2.54,x+2.54,-.16,-.012,lo,hi,FRAME,'metal_panel')
    for s in (-1,1):
        c = x+s*.52
        bx(f,c-.435,c+.435,-.155,-.05,.21,.31,FRAME,'metal_panel')
        h = x+s*.126
        for z in (.94,1.29):
            bx(f,h-.022,h+.022,-.149,.058,z,z+.035,'#919da2','metal')
        f.tube((h,-.058,.944),(h,-.058,1.32),.021,n=8,slot='metal',color='#dde0df')
        bx(f,c-.24,c+.24,-.04,.032,2.015,2.11,'#59676c','metal')
        f.tube((c,-.038,2.07),(c+s*.31,-.079,2.178),.019,n=6,slot='metal',color=FRAME)
        a = x+s*1.81
        bx(f,a-.62,a+.62,-.15,-.042,1,1.05,FRAME,'metal_panel')
        a = x+s*.7
        bx(f,a-.187,a+.187,0,.111,3.4,3.73,'#827c70','metal')
        bx(f,a-.126,a+.126,.11,.156,3.47,3.66,'#e5d9bb','lit_glass')
        bx(f,a-.16,a+.16,.11,.22,3.66,3.7,'#665e55','metal')
    bx(f,x+1.18,x+1.3,-.135,.018,1.09,1.36,'#303537','metal')
    q(f,x+1.2,x+1.28,1.29,1.315,.022,'#72ab97','lit_glass')


def panel_joints(f,L,ops):
    for o in ops:
        if o['z0'] != 1:
            continue
        a,b = o['x0'],o['x1']
        bx(f,a,b,-.16,.058,.928,.99,FRAME,'metal_panel')
        bx(f,a,b,-.151,-.05,2.27,2.33,FRAME,'metal_panel')
        for j in range(1,o['bars'][0]+1):
            x = a+(b-a)*j/(o['bars'][0]+1)
            bx(f,x-.031,x+.031,-.145,-.04,1.012,2.85,FRAME,'metal_panel')
    for z in (2.975,4.38):
        q(f,0,L,z,z+.019,.009,'#78858d','metal_panel')
    for i in range(1,round(L/1.43)):
        x = L*i/round(L/1.43)
        q(f,x,x+.018,2.9,5.03,.015,'#7a858d','metal_panel')


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], 24)
    upper = list(ring)
    for i in (1, 2, 11, 12):
        x, y = upper[i]
        upper[i] = x, math.copysign(11.78, y)
    for i, p in enumerate(ring):
        def facade(f, L):
            core = i in (1, 11)
            cap = i in (5, 6, 7, 14)
            ops = []

            def ribbon(a, b, z, h, n):
                ops.append(W((a+b)/2, b-a, z, z+h, depth=.16, head=None,
                             sill=False, bars=(n-1, 0), frame=FRAME, glass='#273e50'))

            def entry(x, width):
                ops.append(W(x, width, .06, 2.16, door=True, leaf=FRAME, frame=FRAME))
                if not lod:
                    lamp(f, x+width/2+.22, 2.45)
                    bx(f, x-width/2-.1, x+width/2+.1, 0, .65, -.16, .06, '#a6a5a1')

            if core:
                x = L/2
                ops.append(W(x,5.1,.06,2.89,depth=.17,head=None,sill=False,
                             bars=(0,0),frame=FRAME,glass='#23323b'))
                court_entry(f,x,lod)
                if i == 11 and not lod:
                    bikes(f,x-7.85,6,1.25,.02)
                for z in (5.65, 9.85):
                    for a in (0, x+3.15):
                        ribbon(a+.08, a+x-3.23, z, 1.28, 16)
                    for a in (-1.45, 1.45):
                        ribbon(x+a-.57, x+a+.57, z, 1.32, 1)
                for a in (0, x+3.45):
                    if i == 11 and a:
                        ribbon(a, a+10.36, 1, 1.86, 7)
                        entry(x+15, 2.12)
                        ribbon(x+16.3, L-.12, 1, 1.86, 6)
                    else:
                        ribbon(a+.12, a+x-3.62, 1, 1.86, 14)
            elif not cap:
                for z in (5.65, 9.85):
                    ribbon(.08, L-.08, z, 1.36, round(L/1.4))
                if L > 10:
                    ribbon(.15, L-3.4, 1, 1.86, 8)
                    if i == 9:
                        entry(L-1.6, 2)
            elif i == 6:
                entry(L/2, 2.2)
            elif i == 14:
                for z in (1, 5.65, 9.85):
                    ribbon(4, L-4, z, 1.5, 22)
            color = BLUE if cap and i != 14 else SILVER
            wall(f, L, -1.2, 5.16, color, [o for o in ops if o['z0'] < 5], lod, 'metal_panel')
            if not lod:
                panel_joints(f,L,ops)
            top = Mesh()
            wall(top, L, 5.16, 13.97, color, [o for o in ops if o['z0'] > 5], lod, 'metal_panel')
            if core:
                f.box(0, L, 0, 2.68, 5.04, 5.16, 'metal_panel', SILVER, 'flrbd')
                bx(f, 0, L, 0, .05, 5.04, 5.21, FRAME, 'metal')
            f_low, f = f, top
            if core:
                for a, c in ((5.16, 5.63), (7.03, 9.83), (11.23, 13.96)):
                    bx(f, x-3.14, x+3.14, 0, .22, a, c, BLUE, 'metal_panel')
                for a in (-3.13, -.85, 2.05):
                    q(f, x+a, x+a+1.08, 5.64, 11.22, .01, BLUE, 'metal_panel')
            if not lod:
                for z in (8.42, 12.58):
                    q(f, 0, L, z, z+.025, .012, '#747d87', 'metal')
                for j in range(1, round(L/1.43)):
                    u = L*j/round(L/1.43)
                    for lo, hi in ((5.16, 5.64), (7.02, 9.84), (11.22, 13.95)):
                        q(f, u, u+.024, lo, hi, .014, '#838e98', 'metal')
            f_low.add(top, at=(0, 2.61 if core else 0, 0))
        face(m, p, ring[(i+1) % len(ring)], facade)
    for i in (1, 2, 11, 12):
        a, b = (upper[i], ring[i]) if i in (2, 12) else (ring[i], upper[i])
        face(m, a, b, lambda f, L: wall(f, L, 5.16, 13.97, SILVER,
             [W(L/2, L-.16, z, z+1.36, head=None, sill=False, bars=(1, 0), frame=FRAME)
              for z in (5.65, 9.85)], lod, 'metal_panel'))
    flat_roof(m, upper, 13.6, 13.97, '#d5d5cf', lod, SILVER)
    # Current array leaves two clear paths and a well around the fans.
    for x0, cols, rows in ((-38, 6, 9), (26, 6, 9), (-23, 24, 5)):
        for y0 in (-rows*2, 1.5):
            for j in range(cols):
                x = x0+j*2
                for k in range(rows-1):
                    y = y0+k*2
                    if -6 < x < 8 and -5 < y < 4 or 11 < x < 22 and -5 < y < 0:
                        continue
                    if not lod:
                        m.box(x, x+1.92, y, y+1.91, 13.59, 13.76, 'metal_panel', '#76896e', 'd')
                    else:
                        m.poly([(x,y,13.86), (x+1.92,y,13.86), (x+1.92,y+1.91,13.86),
                                (x,y+1.91,13.86)], 'metal_panel', '#76896e')
    for u in (2, 4.3, 6.6):
        for v in (-1.55, 1.55):
            plant(m, u, v, 13.58, 1.8, 2.3, 1.26, lod)
    for u in (-4, 13, 20):
        plant(m, u, -2, 13.57, 1.3, 1.3, .85, lod)


draw.angle = 24
build = turned(draw)
