"""Ford Hall, Smith College.
MEASURED 2024 ring, decks, folded metal roof profiles and stack line.
FOUND Brick, divided lights, glass pavilion and capped vents. See Smith
https://www.smith.edu/academics/departments-programs-courses/computer-science
INFERRED Three lab floors and extension of the curtain wall grid.
MADE UP West and service elevations, door hardware and exact bay spacing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bays, bx, face, q, shade, turned, uv, wall


NAME = 'ford_hall'
IDS = ['ma-106196_896789']
BRICK = '#cca581'
STEEL = '#a8b1b8'
SASH = '#414246'
ZINC = '#9d9a8b'


def entrance(f, c, w, frame, leaf, double=True):
    """Framed leaves in a deep reveal with pulls and overhead closers."""
    a, b = c-w/2, c+w/2
    bx(f, a-.12, b+.12, 0, .44, -.22, .08, '#aaa79e', 'concrete')
    for x in (a+.045, b-.045):
        bx(f, x-.045, x+.045, -.36, -.07, .08, 2.26, frame, 'metal')
    bx(f, a+.09, b-.09, -.36, -.07, 2.18, 2.26, frame, 'metal')
    for side in ((-1, 1) if double else (1,)):
        x = c+side*(w*.25-.045) if double else c
        h = (w-.18)/(4 if double else 2)
        for off in (-h+.04, h-.04):
            bx(f, x+off-.04, x+off+.04, -.32, -.245, .08, 2.18, leaf, 'metal')
        bx(f, x-h+.08, x+h-.08, -.32, -.245, .08, .36, leaf, 'metal')
        bx(f, x-h+.08, x+h-.08, -.32, -.245, 2.03, 2.18, leaf, 'metal')
        bx(f, x-.13, x+.13, -.245, -.18, 2.06, 2.14, '#656769', 'metal')
        u = x-side*(h-.05)
        bx(f, u-.02, u+.02, -.17, -.13, .88, 1.34, '#c3b592', 'metal', '')
        for z in (.92, 1.3):
            bx(f, u-.02, u+.02, -.245, -.17, z-.02, z+.02, '#948d7c', 'metal')


def elevation(f, L, i, lod, top):
    ops = []
    curtain = i in (0, 1, 5, 11, 12, 17, 22, 23, 24, 27)
    entry = i in (0, 5, 10, 12, 23, 24)
    rows = [(.65, 3.95), (5.75, 8.76), (10.55, 13.54)]
    if top < 14:
        rows.pop()
    for j, (a, b) in enumerate(rows):
        ribbon = curtain or (i == 9 and j > 0)
        if i in (2, 3, 25):
            count = 2 if i == 2 else (10 if i == 3 else 8)
            grid = [L*(k+.5+(.12 if k%2==0 else -.12))/count for k in range(count)]
        else:
            count = max(1, round(L/(4.4 if ribbon else 3.45)))
            grid = bays(L, count)
        if L < 2.5 or i in (4, 8, 14, 16, 18, 19, 20, 26):
            continue
        for k, x in enumerate(grid):
            w = L/count - .22 if ribbon else min(1.45, L/count-.5)
            if entry and not j and k == count//2:
                c = x
                ops.append(W(c, 2.24, .08, 3.85, frame=STEEL, depth=.36,
                             bars=(1, 0), head=None, sill=False, glass='#283a44'))
            else:
                lo, hi = (j*4.91+.22, (j+1)*4.91-.15) if ribbon else (a, b)
                ops.append(W(x, w, lo, hi, frame=STEEL if ribbon else SASH,
                             glass=['#415b72','#607d90','#4a667b'][(j+k)%3],
                             bars=(max(1, round(w)-1), 3), depth=.16, head=None, sill=not ribbon))
    color = shade(BRICK, 1-.024*(i%3))
    wall(f, L, -1.2, top, STEEL if curtain else color, ops, lod,
         'metal_panel' if curtain else 'brick')
    bx(f, 0, L, -.2, .31, top-.26, top+.04, STEEL, 'metal', '')
    if not lod and curtain and L >= 2.5:
        for o in ops:
            x = o['x0']+.075
            bx(f,x-.06,x+.06,-.16,-.018,o['z0'],o['z1'],'#c1c6c8','metal')
    if i == 10 and not lod:
        for k in range(8):
            q(f,1.32,2.32,.86+.28*k,1.04+.28*k,-.08, '#5b605f', 'metal')
    if entry:
        if i in (23, 24, 5):
            bx(f, c-2.5, c+2.5, 0, 1.8, 4.03, 4.25, STEEL, 'metal')
        if not lod:
            entrance(f, c, 2.24, STEEL, '#4a5360')
            for x in (c-.92,c+.92):
                bx(f,x-.034,x+.034,-.33,-.11,2.36,3.77,STEEL,'metal')
            if i == 23:
                for x in (c-1.95,c+1.95):
                    bx(f,x-.07,x+.07,1.31,1.45,-.2,4.03,STEEL,'metal','')
                    bx(f,x-.13,x+.13,1.25,1.51,-.25,.3,'#676d73','concrete','')
                bx(f,c-2.55,c+2.55,1.8,1.88,4,4.27,'#dee0dc','metal')
                for x in (c-.84,c+.84):
                    bx(f,x-.26,x+.26,.74,.94,3.96,4.03,'#f3e3c0','lit_glass','')
            bx(f, c-1.12, c+1.12, -.36, -.22, 2.26, 2.33, SASH, 'metal')
            for u in (c-.74, c+.74):
                bx(f, u-.16, u+.16, -.22, -.13, 2.34, 2.44, '#ece4c7', 'lit_glass')


def section(m, y0, y1, profile, lod):
    """Close a longitudinal mechanical enclosure under its inclined skins."""
    for (a, z), (b, h) in zip(profile, profile[1:]):
        m.poly([(a,y0,z),(b,y0,h),(b,y1,h),(a,y1,z)], 'roof_seam', ZINC)
        if not lod and abs(h-z) > 1 and b-a > 1:
            for k in range(int((y1-y0)/.45)):
                v = y0+.2+k*.45
                m.poly([(a,v,z+.035),(b,v,h+.035),(b,v+.05,h+.035),(a,v+.05,z+.035)],
                       'metal', '#8a929b')
    for y in (y0, y1):
        end = [(profile[0][0],y,15.3),(profile[-1][0],y,15.3)]
        end.extend((x,y,z) for x,z in reversed(profile))
        m.poly(end if y == y0 else end[::-1], 'metal_panel', '#646b6e')
    for x,z in (profile[0],profile[-1]):
        side = [(x,y0,15.3),(x,y1,15.3),(x,y1,z),(x,y0,z)]
        m.poly(side if x > 0 else side[::-1], 'metal_panel', '#606c71')


def draw(m, b, lod, pieces):
    R = uv(b['ring'], draw.angle)
    for i, p in enumerate(R):
        top = 10.75 if i in (5,6,7) else 15.49
        face(m, p, R[(i+1)%len(R)], lambda f,L: elevation(f,L,i,lod,top))
    # Recessed link on the west and the shallow butterfly over the lobby.
    a = (-6.98, R[5][1])
    d = (-6.98, R[8][1])
    m.poly([(*p,15.49) for p in R[:5]+[a,d]+R[8:]], 'roof_membrane', '#93928c')
    m.poly([(*p,10.75) for p in R[5:9]+[d,a]], 'roof_membrane', '#aaaaa7')
    for p, r in [(a,d),(R[5],a),(d,R[8])]:
        face(m,p,r,lambda f,L:q(f,0,L,10.75,15.49,0,STEEL,'metal_panel'))
    for y,h,v,k in [(7.73,17,14,15.92),(14,15.92,20.34,17.12)]:
        u = 24.36
        m.poly([(10,y,h),(u,y,h),(u,v,k),(10,v,k)], 'roof_membrane', '#dad9d1')
        m.poly([(u,y,15.47),(u,v,15.47),(u,v,k),(u,y,h)], 'metal_panel', STEEL)
        m.poly([(10,v,15.47),(10,y,15.47),(10,y,h),(10,v,k)], 'metal_panel', STEEL)
    for y,z in ((7.73,17),(20.34,17.12)):
        end = [(10,y,15.47),(24.36,y,15.47),(24.36,y,z),(10,y,z)]
        m.poly(end if y < 14 else end[::-1], 'metal_panel', STEEL)
    for y0,y1,profile in [
        (-42.4,7.6,[(-5.3,17.52),(1.42,24.24),(1.62,22.6),(5.15,22.6),(5.35,24.25),(12.27,17.73)]),
        (7.6,19.5,[(-6.95,16.5),(-5.2,16.55),(1.5,23.25),(1.6,22.6),(5.4,22.6),(5.5,23.3),(10.2,18.6)]),
        (19.5,26,[(-4.2,18.4),(.2,22.8),(4,22.8),(8.85,17.95)]),
        (26,42.45,[(-4.2,17.9),(.55,22.65),(4.2,22.65),(8.85,18)]),
        (42.45,51.45,[(-1.65,17.05),(2.4,21.1),(5.3,18.2),(7.8,18.2)]),
        (-49.5,-42.4,[(-4.9,18.2),(-2.8,18.2),(.35,21.35),(.6,20.7),(6.6,20.7),(6.8,21.3),(11,17.1)]),
        (-53.4,-49.5,[(-4.5,18.36),(7.95,18.36)])]:
        section(m,y0,y1,profile,lod)
    section(m, 51.45, 54.6, [(-1.9,17.06),(7.6,17.06)], lod)
    for y in [-40.6,-33.5,-30.6,-26.5,-23,-20,-16.6,-13.5,-10.4,-7.2,-4.1,-1,5.7,11,16,22.5]:
        m.tube((3.35,y,22.5),(3.35,y,25.6),.42,n=6 if lod else 12,slot='metal',color='#bdbfc2')
        if not lod:
            m.tube((3.35,y,25.25),(3.35,y,25.98),.62,.49,n=12,slot='metal',color='#d6d8da')


draw.angle = 17.26
build = turned(draw)
