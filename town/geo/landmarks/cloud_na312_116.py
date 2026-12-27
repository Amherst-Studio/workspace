"""MEASURED Two long pitches, slight ridge skew, east approach above west.
FOUND Pale south slope and tracks at both ends in MassGIS aerials.
INFERRED Agricultural drying barn. MADE UP Board tones, vent leaves and
sliding doors, shown closed. Sources in out/research/na312-116.md.
"""
import math
import numpy as np
from mesh import Mesh

NAME = 'field_lane_barn'
IDS = ['na312-116']


def build(b, lod, m, pieces):
    a = math.radians(-14.63)
    rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    ring = np.array(b['ring']) @ rot
    f = Mesh()
    tin, trim, shadow = '#babbb5', '#afa894', '#393530'
    plank = ['#796255', '#70594c', '#756052', '#67564c']

    def ridge(x):
        return .16 - .012*x

    def height(x, y):
        return 8.36 - .665*abs(y-ridge(x))

    def top(p):
        return (*p, height(*p))

    east, west = [(x, ridge(x)) for x in (23.255, -23.265)]
    for side in (0, 2):
        p, q = ring[side:side+2]
        r, s = (west, east) if side == 0 else (east, west)
        f.poly([top(t) for t in (p,q,r,s)], 'roof_seam', tin)
        if not lod:
            for x in np.arange(-22.9,23,.93):
                y = np.interp(x, sorted([p[0],q[0]]), sorted([p[1],q[1]]))
                f.tube((x,y,height(x,y)), (x,ridge(x),8.36), .018,
                       n=5, slot='metal', color='#979990')
    f.tube(top((west[0]-.11,west[1])), top((east[0]+.11,east[1])), .086, n=8, slot='metal', color='#969993')

    for i, p in enumerate(ring):
        q = ring[(i+1)%4]
        length = math.dist(p,q)
        wall = Mesh()

        def panel(x, w, z, h, depth, color, slot='wood'):
            wall.box(x-w/2,x+w/2,-depth,-.012,z,z+h,slot,color,skip='b')

        path = [q,p] if i%2 == 0 else [q, east if i==3 else west, p]
        wall.poly([(0,0,-1.2),(length,0,-1.2)] +
                  [(math.dist(p,t),0,height(*t)) for t in path], 'board_batten', plank[i])
        if i%2:
            # Paired sliding leaves under the through ridge.
            x = length/2
            grade = .17 if i == 3 else -.04
            panel(x,4.48,grade+.01,4.03,.055,shadow)
            for sign in (-1,1):
                c = x+sign*1.08
                panel(c,2.13,grade+.03,3.92,.094,plank[2])
                if not lod:
                    for z in (.14,1.97,3.76):
                        panel(c,2.1,grade+z,.115,.13,trim)
                    for j in range(8):
                        panel(c+(j-3.5)*.26,.029,grade+.05,3.88,.112,plank[3])
                    panel(x+sign*.235,.048,grade+1,.32,.18,shadow,'metal')
                    for z in (.27,2.1):
                        wall.tube((c-sign*.99,-.16,grade+z),
                                  (c+sign*.99,-.16,grade+z+1.6),
                                  .058,n=4,slot='wood',color=trim)
            panel(x,8.96,grade+4.05,.12,.19,shadow,'metal')
            panel(x,1.25,5.6,1.32,.043,shadow)
            if not lod:
                for j in range(8):
                    panel(x,1.18,5.63+j*.16,.093,.097,plank[0])
                panel(x+2.99,1.02,grade,2.1,.07,plank[3])
                panel(x+3.31,.065,grade+.94,.105,.14,trim,'metal')
        elif not lod:
            for j in range(24):
                c = (j+.5)*length/24
                h = height(*(p+(q-p)*c/length))-.65
                panel(c,1.83,.26,h,.034,plank[(j//4+i)%4])
                for dx in (-.63,0,.63):
                    panel(c+dx,.052,.29,h-.05,.06,plank[3])
                for z in (1.01,3.61):
                    panel(c+.74,.29,z,.052,.079,shadow,'metal')
        if not lod:
            panel(length/2,length-.02,-1.17,1.35,.023,'#777269','concrete')
            for x in (.09,length-.09):
                panel(x,.14,.19,4.25,.085,trim)
            for u,v in zip(path,path[1:]):
                wall.tube((math.dist(p,u),-.044,height(*u)-.07),
                          (math.dist(p,v),-.044,height(*v)-.07),.095,
                          n=4,slot='wood',color=trim)
        f.add(wall, (*p,0), math.atan2(*(q-p)[::-1]))
    m.add(f,yaw=a)
