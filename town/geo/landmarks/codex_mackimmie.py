"""MacKimmie, Crampton and Prince, southwest low rises.
MEASURED Seven bars turned 3.5 degrees, two deck heights, six raised links.
FOUND Paired slots and broad lights, concrete cores, open undercrofts
https://www.umass.edu/living/housing-options/residence-directory/traditional-housing/southwest-area
INFERRED Floor exposure and arcade heights from adjacent ground returns.
MADE UP Unseen elevations, hardware, roof vents and precise ramp lengths.
"""
import math
import os
import sys
from mesh import Mesh

sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import face, q, bx, lamp, louvre, plant

NAME = 'codex_mackimmie'
IDS = ['toa-10470']
STONE = '#c5c3ba'
FRAME = '#382f2b'
GLASS = ('#293239', '#39434a', '#30383e', '#42494b')


def lobby_door(f, x, floor):
    """Bronze double doors with inset lights, push bars and surface closers."""
    def metal(a, b, z, h, depth, color=FRAME):
        bx(f, x+a, x+b, .018, depth, floor+z, floor+z+h, color, 'metal')

    silver = '#aaa596'
    metal(-1.19, 1.19, .006, .036, .46, silver)
    metal(-1.23, 1.23, 2.16, .12, .34)
    metal(-1.22, 1.22, 2.88, .07, .24)
    q(f, x-1.12, x+1.12, floor+2.24, floor+2.9, .09, GLASS[1], 'glass')
    metal(-.036, .036, 2.28, .6, .19)
    for side in (-1, 1):
        u = side*1.13
        metal(u-.06, u+.06, .045, 2.11, .29)
        metal(u-.05, u+.05, 2.28, .6, .22)
        a = -.999 if side < 0 else .009
        q(f, x+a, x+a+.99, floor+.045, floor+2.15, .12, '#243137', 'glass')
        for edge in (a, a+.906):
            metal(edge, edge+.084, .046, 2.10, .232)
        metal(a+.084, a+.906, .046, .218, .227)
        metal(a+.084, a+.906, 2.015, .131, .227)
        metal(a+.09, a+.90, .068, .145, .235, '#796f5f')
        for edge in (a+.065, a+.865):
            metal(edge, edge+.06, .953, .092, .332)
        bx(f, x+a+.064, x+a+.93, .312, .38, floor+.979, floor+1.032, silver, 'metal')
        c = side*.76
        metal(c-.134, c+.134, 2.037, .087, .32, '#766d60')
        f.tube((x+c,-.31,floor+2.1), (x+c*1.29,-.33,floor+2.21),
               .019, n=6, slot='metal', color=silver)
    # A slim access reader and indicator sit on the latch side of the portal.
    metal(1.26, 1.39, 1.08, .235, .097, '#272829')
    q(f, x+1.28, x+1.37, floor+1.245, floor+1.27, .109, '#93b58e', 'lit_glass')


def elevation(f, length, top, base, brick, lod, entrance, passage):
    # A pair of narrow slots between each pair of wide windows.
    count = 2 * round(length / 5.65)
    pitch = length / count
    start = 6.1 if passage and not lod else 0
    if start:
        bx(f, 0, start, -6.8, 0, base-.22, base, STONE, 'concrete', 'lru')
        bx(f, start, start+.2, -6.8, 0, -1.3, base-.24, STONE, 'concrete', 'rf')
    q(f, start, length, -1.3, base, 0, '#c7c2ba', 'block')
    for row in range(round((top - base) / 2.92)):
        z = top - 2.92 * (row + 1)
        sill, head = z + .81, z + 2.21
        if lod:
            q(f, 0, length, z, z+2.92, 0, brick)
        else:
            q(f, 0, length, z, sill, 0, brick)
            q(f, 0, length, head, z+2.92, 0, brick)
        prev = 0
        for j in range(count):
            wide = j % 4 in (1, 2)
            x = (j+.5) * pitch + (-.24 if j%4 == 0 else .24 if j%4 == 3 else 0)
            r = .96 if wide else .32
            a, b = x-r, x+r
            glass = GLASS[(j*7 + row*3 + j//3) % 4]
            if lod:
                q(f, a, b, sill, head, .025, glass, 'glass')
                continue
            q(f, prev, a, sill, head, 0, brick)
            prev = b
            f.poly([(a,0,sill),(a,.2,sill),(a,.2,head),(a,0,head)], 'brick', '#67483d')
            f.poly([(b,0,sill),(b,0,head),(b,.2,head),(b,.2,sill)], 'brick', '#67483d')
            f.poly([(a,0,sill),(b,0,sill),(b,.2,sill),(a,.2,sill)], 'stone', '#ae917d')
            f.poly([(a,0,head),(a,.2,head),(b,.2,head),(b,0,head)], 'brick', '#67483d')
            q(f, a, b, sill, head, -.2, glass, 'glass')
            q(f, a, b, head-.065, head, -.16, FRAME, 'metal')
            q(f, a, b, sill, sill+.06, -.16, FRAME, 'metal')
            q(f, a-.03, b+.03, sill-.085, sill, .045, '#af8c71', 'stone')
            if wide:
                q(f, x+.16, x+.22, sill, head, -.18, FRAME, 'metal')
                if (j+row*5)%7 < 4:
                    q(f, a, x+.15, head-.69, head, -.19, '#adaea3', 'paint')
        if not lod:
            q(f, prev, length, sill, head, 0, brick)
    bx(f, -.04, length+.04, -.1, .065, top-.11, top+.045, '#81786a', 'metal', 'b' if not lod else 'blrdu')
    if lod:
        return
    if entrance:
        # Deep sheltered lobby, continuous transfer beam and square pilotis.
        bx(f, 0, length, 0, 1.48, base-.28, base+.06, STONE, 'concrete')
        floor = base-3.32
        for j in range(count//2+1):
            x = .22 + (length-.44)*j/(count//2)
            bx(f, x-.18, x+.18, .98, 1.37, -1.32, base-.28, STONE, 'concrete')
            bx(f, x-.21, x+.21, .95, 1.4, floor-.16, floor+.112, '#958f81', 'concrete', '')
        for j in range(count):
            x = pitch*(j+.5)
            if pitch*j < start or j in (count//2-1, count//2) or (count > 14 and j in (3,4,5)):
                continue
            # Separate bronze frames cast a shadow on the inset glazing.
            q(f, x-1.19, x+1.19, floor+.34, base-.35, .026, GLASS[j%4], 'glass')
            for u in (x-1.18, x, x+1.18):
                bx(f, u-.04, u+.04, .01, .133, floor+.33, base-.32, FRAME, 'metal', 'bdu')
            bx(f, x-1.26, x+1.26, -.01, .21, floor+.225, floor+.33, STONE, 'concrete', 'b')
            for z in (floor+.33, floor+2.1, base-.395):
                bx(f, x-1.22, x+1.22, 0, .146, z, z+.071, FRAME, 'metal', 'blr')
        x = length/2-pitch/2
        lobby_door(f, x, floor)
        lamp(f, x+1.49, floor+2.33)
        bx(f, x-1.6, x+1.6, 0, 2.3, -1.38, floor, '#a49b8a', 'concrete')
        for d in (.5, 2.16):
            for k in range(5):
                u = x+1.6+k*1.6
                h = floor-k*.12
                bx(f, u-.024, u+.024, d-.024, d+.024, h-.05, h+.91, FRAME, 'metal')
            f.tube((x+1.6,-d,floor+.91),(x+8,-d,floor+.43),.033,n=6,slot='metal',color=FRAME)
            f.tube((x+1.6,-d,floor+.53),(x+8,-d,floor+.05),.024,n=6,slot='metal',color=FRAME)
        ramp = Mesh()
        ramp.extrude([(1.6,-1.36),(8,-1.36),(8,floor-.48),(1.6,floor)],.36,2.29,'concrete','#a49b8a')
        f.add(ramp, at=(x,0,0), yaw=-math.pi/2)
    else:
        louvre(f, 1.8, 1.6, base-.89, base-.21)
        bx(f, length-3, length-1.8, 0,.1,base-2.23,base-.13, '#60554f','metal')


def build(b, lod, m, pieces):
    g = Mesh()
    # Each entry gives plan bounds, deck, number of brick storeys on
    # the two long faces and which face overlooks a sheltered approach.
    bars = [
        (-20.7,8.1,102,115.5,13.68,3,4,0),
        (-5.5,8.1,51.7,94.4,13.67,3,4,0),
        (-24.5,11.9,30.5,44.1,13.69,3,4,0),
        (-24.55,-10.96,-47.1,23,11.04,2,3,0),
        (-3.35,24.8,-16.62,-3.1,11.06,3,2,1),
        (11.2,24.72,-78.3,-24.3,13.7,2,3,0),
        (-15.6,28.45,-99.5,-86.1,11.08,3,2,1)]
    for i,(a,east,c,d,h,n1,n2,entry) in enumerate(bars):
        ring = [(a,c),(east,c),(east,d),(a,d)]
        g.poly([(*p,h) for p in ring], 'roof_membrane', '#817e76')
        vertical = d-c > east-a
        for j,p in enumerate(ring):
            end = ring[(j+1)%4]
            if j%2 == vertical:
                k = j//2
                n = (n1,n2)[k]
                color = ('#6d5550','#775950','#745d5e')[(i+k)%3]
                face(g,p,end,lambda f,L:elevation(f,L,h,h-2.92*n,color,lod,k==entry,i==4 and k==1))
            else:
                def end_wall(f,L):
                    opening = i==4 and j==1
                    q(f,0,L/2 if opening else L,-1.3,h,0,'#735852')
                    if opening:
                        q(f,L/2,L,h-5.84,h,0,'#735852')
                face(g,p,end,end_wall)
        if not lod:
            plant(g,a+3.4,c+3.5,h,1.7,1,.58)
    # Projecting concrete stairs and recessed glazed links.
    for x,y,w,l,h in [(-21.85,108.8,2.3,6.25,13.42),(9.25,108.8,2.3,6,13.4),
            (-25.7,37.3,2.4,6,13.46),(13.1,37.3,2.4,6,13.4),
            (-17.9,-48.26,6,2.32,10.85),(25.95,-9.9,2.3,6.1,10.88),
            (-16.8,-92.8,2.4,6,10.84),(29.65,-92.8,2.4,6,10.86),
            (1.3,98.2,4.1,7.64,13.62),(1.3,47.9,4,7.64,13.6),
            (-17.8,26.75,4,7.56,11.12),(-7.15,-9.85,7.7,4,11.12),
            (17.85,-20.45,5,7.73,11.16),(17.85,-82.2,4,7.84,11.1)]:
        g.box(x-w/2-.03,x+w/2+.03,y-l/2-.03,y+l/2+.03,-1.3,h,'concrete',STONE,'d')
    for x,y,w,l,h in [(1.32,98.2,8.85,6.18,16.46),(1.3,47.9,8.88,6.1,14.93),
            (-17.8,26.75,8.8,6.05,14.9),(-7.23,-9.85,6.1,9.05,13.87),
            (17.87,-20.42,8.9,6,14.94),(17.88,-82.2,8.9,6.16,16.47)]:
        g.box(x-w/2,x+w/2,y-l/2,y+l/2,-1.32,h,'concrete','#bbb2aa','d')
        if not lod:
            g.box(x-w/2-.05,x+w/2+.05,y-l/2-.05,y+l/2+.05,h-.15,h+.03,'metal','#766e61')
            for z in (3.1,6.02,8.94,11.86):
                g.box(x-w/2-.02,x+w/2+.02,y-l/2-.02,y+l/2+.02,z,z+.045,'metal','#817566')
    m.add(g,yaw=math.radians(3.5))
