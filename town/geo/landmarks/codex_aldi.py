"""ALDI, Hadley.
MEASURED record outline, USGS Western MA 2024 cloud.
FOUND https://www.openstreetmap.org/way/213385036 and MassGIS aerials (see research).
INFERRED south storefront, loading at north.
MADE UP wall finishes, openings, cart enclosure, lighting and lettering placement.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import *
from letters import sign

NAME = 'codex_aldi'
IDS = ['ma-113206_901557']
BRICK, TAN, CAP = '#924e39', '#cdb596', '#645c51'
DECK, HIP = '#deddd7', '#d0cbc4'


def pane(x, width, sill, head, n):
    return W(x, width, sill, head, bars=(n-1, 1), depth=.18, frame=DARK,
             glass='#344751', sill=False, head=None)


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], draw.angle)
    # The low return at the parking lot is a canopy, not the exterior wall.
    ring[2:7] = [(2.9,-22.46), (3,-22.46), (18.76,-22.46), (18.76,-7.56), (18.76,-7)]
    m.poly([(x,y,5.13+.021*x) for x,y in (ring[j] for j in (0,1,4,8,9,10))], 'roof_membrane', DECK)
    for a,c in zip(ring, ring[1:]+ring[:1]):
        face(m,a,c,lambda f,L: bx(f,0,L,-.18,.08,5.48,5.67,CAP,'metal','lr'))
    m.box(2.9,21.65,-26.1,-22.46,3.4,3.69,'metal_panel',DECK,'b')
    m.box(18.76,21.65,-22.46,-7.56,3.4,3.69,'metal_panel',DECK,'f')
    for x,y in [(3.3,-25.65),(9,-25.65),(20.9,-25.65),(20.9,-17),(20.9,-8)]:
        m.box(x-.21,x+.21,y-.21,y+.21,-.5,3.4,'brick',BRICK,'ud')
    for x, y, w, d in [(-7, -16, 3.4, 3), (-6, -6, 4, 3.3), (-6, 10, 4, 3.3),
                       (-14, 4, 2, 3), (12, 22, 1.3, 1.3), (15, 22, 1.3, 1.3)]:
        plant(m, x, y, 5.08+.021*x, w, d, 1.22 if w > 3 else .8, lod)
    m.box(11.2, 18.68, -22.42, -15, 5.25, 7.15, 'stucco', TAN, 'du')
    corners = [(10.95,-22.7),(18.95,-22.7),(18.95,-14.7),(10.95,-14.7)]
    for a, c in zip(corners, corners[1:]+corners[:1]):
        m.poly([(*a,7.15), (*c,7.15), (14.95,-18.7,8.12)], 'metal_panel', HIP)
    cornice(m, corners, 6.94, 7.15, .06, CAP, 'metal')
    m.poly([(*p,7.14) for p in reversed(corners)], 'metal', CAP)
    for i, a in enumerate(ring):
        def side(f, L):
            openings = []
            if i == 1:
                openings = [pane(x, 4.7, .58, 3.44, 4) for x in (4, 10, 16)]
            if i == 3:
                openings = [pane(5, 8.6, .45, 3.29, 7), pane(11.75, 2.7, .21, 3.29, 2),
                            pane(14.39, 2.32, .44, 3.29, 3)]
            if i == 4:
                openings = [pane(3.8, 5.6, .58, 3.29, 5)]
            if i in (0,7,8):
                openings = [pane(6, 1.1, .26, 2.36, 1)]
            wall(f, L, -1.2, 5.57, BRICK if i%3 else '#894c39', openings, lod)
            bx(f, 0, L, 0, .065, 3.86, 5.46, TAN, 'stucco','blr')
            if i == 3:
                bx(f, 9.2, 14.4, .07, .24, 4.08, 5.39, '#253c58', 'metal_panel','')
                sign(f, 'ALDI', 11.8, -.24, 4.28, .86, lod=lod)

            if lod:
                return
            if i == 10:
                bx(f, 2, 5.7, 0, .08, .24, 3.75, METAL, 'metal_panel')
                for j in range(10):
                    q(f, 2, 5.7, .4+j*.33, .43+j*.33, .1, DARK, 'metal')
            if not lod:
                finish(f, i, L, openings)
        face(m, a, ring[(i+1)%len(ring)], side)


draw.angle = 8.69
build = turned(draw)


def joinery(f, o, door=False):
    a,b,z,t = (o[k] for k in ('x0','x1','z0','z1'))
    n = o['bars'][0]+1
    frame = '#54595b'
    for j in range(n+1):
        x = a+.04 if j==0 else b-.04 if j==n else a+(b-a)*j/n
        bx(f,x-.038,x+.038,-.138,-.035,z,t,frame,'metal','du')
    for h in (z+.05,(z+t)/2,t-.05):
        bx(f,a+.02,b-.02,-.13,-.023,h-.045,h+.045,frame,'metal','')
    bx(f,a-.06,b+.06,0,.09,t,t+.09,'#beb4a5','concrete')
    if not door:
        bx(f,a-.07,b+.07,-.14,.14,z-.09,z,'#b5afa4','concrete','u')
        return
    bx(f,a,b,-.14,.23,z-.09,z+.014,METAL,'metal','')
    for j in range(n):
        l,r = a+(b-a)*j/n+.06,a+(b-a)*(j+1)/n-.06
        for lo,hi in ((.03,.24),(1,1.1),(2.01,2.1)):
            bx(f,l,r,-.115,-.01,z+lo,z+hi,frame,'metal','')
        x = l+.13 if j%2 else r-.13
        for h in (.85,1.37):
            bx(f,x-.025,x+.025,-.125,.062,z+h,z+h+.04,METAL,'metal','')
        f.tube((x,-.06,z+.83),(x,-.06,z+1.44),.024,n=8,slot='metal',color=FRAME)
        bx(f,l+.08,l+.36,-.01,.07,z+1.99,z+2.07,METAL,'metal','')


def finish(f, i, L, openings):
    for o in openings:
        joinery(f,o,o['z0']<.4)
    if i in (0,7,8):
        lamp(f,7,2.53)
        steps(f,5.2,6.8,.25,0,.55)
        downpipe(f,L-.4,5.24)
        louvre(f,2.7,1.6,2.46,3.3)
        if i == 8:
            for j in range(3):
                x = 10+j*.52
                bx(f,x-.18,x+.18,0,.17,.9,1.65,METAL,'metal')
                f.tube((x,-.16,1.38),(x,-.27,1.38),.13,slot='metal',color=DARK)
                f.tube((x,-.11,-.2),(x,-.11,.9),.032,slot='metal',color=METAL)
    if i == 10:
        for x in (1.79,5.91):
            bx(f,x-.18,x+.18,0,.33,-.3,3.8,DARK,'metal')
            bx(f,x-.19,x+.19,.33,.48,.05,.58,IRON,'metal')
            f.tube((x,-.91,-.5),(x,-.91,1.05),.11,slot='metal',color='#daa335')
        lamp(f,6.58,3)
    if i == 3:
        bx(f,10.28,13.21,0,.16,2.44,2.65,DARK,'metal')
        bx(f,11.6,11.9,.16,.25,2.48,2.58,IRON,'metal')
        for x in (1,3,5,7,9):
            f.tube((x,-1,-.26),(x,-1,1),.045,slot='metal',color=METAL)
        for z in (.51,1):
            f.tube((1,-1,z),(9,-1,z),.046,slot='metal',color=METAL)
        for x in (9.77,13.9):
            f.tube((x,-2.88,-.2),(x,-2.88,.96),.095,slot='metal',color=METAL)
            bx(f,x-.36,x+.36,1.16,1.44,3.32,3.4,FRAME,'lit_glass','')
    if i == 1:
        for x in (1,7,13,19):
            lamp(f,x,2.87)
            bx(f,x-.24,x+.24,0,.15,-.45,3.8,'#804536','brick')
