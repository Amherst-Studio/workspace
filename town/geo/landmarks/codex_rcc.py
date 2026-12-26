"""Hampshire RCC.
MEASURED plan, setbacks across greenhouse strips and plant heights.
FOUND buff block, glazed stair and white grid in the 2019 exterior
https://commons.wikimedia.org/wiki/File:Buildings_at_Hampshire_College_in_2019.jpg
INFERRED return of the glass apron around the gym.
MADE UP west openings, service hardware and interior behind glass.
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import face, wall, W, bx, q, plant, louvre, lamp, shade

NAME = 'codex_rcc'
IDS = ['toa-482']
BLOCK = '#bdad90'
BAR = '#d2d5ce'
GLASS = '#536571'


def build(b, lod, m, pieces):
    ring = np.array(b['ring'])
    directions = np.roll(ring, -1, axis=0) - ring
    directions /= np.linalg.norm(directions, axis=1)[:, None]
    normals = directions[:, ::-1] * [-1, 1]
    widths = [0, 0, 0, 0, 0, 0, 2.55, 1.5, 2.55, 0, 0, 1.55,
              1.5, 1.55, 1.65, 1.45, 1.4, 1.3, 1.25]
    # Intersect adjacent inset eave lines so the hips meet.
    inner = [p + np.linalg.solve(normals[[i-1, i]], [widths[i-1], widths[i]])
             for i, p in enumerate(ring)]
    m.poly([(*p, 9.66) for p in inner], 'roof_membrane', '#817e76')
    for i, a in enumerate(ring):
        j = (i+1) % len(ring)
        c, u, v = ring[j], inner[i], inner[j]
        d = widths[i]
        color = shade(BLOCK, 1 - .025*(i % 3))
        if d:
            m.poly([(*a, 5.98), (*c, 5.98), (*v, 7.52), (*u, 7.52)], 'glass', '#74848b')
            if not lod:
                m.tube((*((a+u)/2),6.77), (*((c+v)/2),6.77), .038, n=5, slot="metal", color=BAR)
            n = round(np.linalg.norm(c-a)/1.32)
            if not lod:
                for k in range(n):
                    t = k/n
                    m.tube((*((1-t)*a+t*c), 6), (*((1-t)*u+t*v), 7.55),
                           .054, n=5, slot='metal', color=BAR)
            face(m, u, v, lambda f,L: wall(f,L,7.52,9.66,color,slot='block'))
        def elevation(f, L):
            if not d:
                ops = []
                if i in (3,10):
                    ops = [W(3,2,.1,2.2,door=True,leaf='#585956'),
                           W(L-3,3,3,5,bars=(2,0),head=None)]
                    if not lod:
                        louvre(f,7,2,1.3,2.6)
                        lamp(f,4.5,2.6)
                        bx(f,1.87,4.13,-.38,.32,.042,.103,BAR,'metal')
                        bx(f,1.85,4.15,0,.31,2.37,2.47,BAR,'metal')
                        bx(f,8.5,9,0,.24,1.1,1.79,'#747875','metal')
                        f.tube((8.7,-.11,.12),(8.7,-.11,1.16),.034,slot='metal',color=BAR)
                wall(f,L,-1.2,9.66,color,ops,lod,'block')
                return
            stair = i == 8
            public = i in (6,7,8,13,14)
            sill = .14 if public else 3.65
            entry = i in (6,13,14)
            mid = L*.46
            spans = [(0,mid-1.12),(mid+1.12,L)] if entry and not lod else [(0,L)]
            for left,right in spans:
                q(f,left,right,-1.2,sill,0,color,'block')
                q(f,left,right,sill,5.98,-.012,GLASS,'glass')
            if entry and not lod:
                q(f,mid-1.12,mid+1.12,2.29,5.98,-.012,GLASS,'glass')
                q(f,mid-1.12,mid+1.12,-1.2,.06,0,color,'block')

            if stair:
                profile = [(0,.14),(.15,.14),(.15,1.1),(.25,1.1),(.53,3.37),
                           (.64,3.37),(.83,4.85),(1,4.85),(1,.14)]
                f.poly([(x*L,-.075,z) for x,z in reversed(profile[1:])],'block',color)
                for z in (3,3.34,3.51,3.68,3.91):
                    bx(f,.12,L*.55,0,.04,z,z+(.29 if z==3 else .034),BAR,'metal')
            for z in ([5.9] if lod else [sill,5.9]+([1.06,3.1] if public else [])):
                for left,right in spans if z < 2.3 else [(0,L)]:
                    bx(f,left,right,-.06,.065,z,z+.085,BAR,'metal')
            if not lod:
                for k in range(n):
                    x = k*L/n+.014
                    bx(f,x,x+.086,-.07,.074,2.34 if entry and abs(x-mid)<1.18 else sill+.09,5.89,BAR,'metal')
            if entry and not lod:
                # Recess the pair behind the curtain wall. Return the head and
                # jambs through the full depth of the vestibule.
                bx(f,mid-1.21,mid+1.21,-.32,.15,2.17,2.33,BAR,'metal',skip='')
                bx(f,mid-1.19,mid+1.19,-.33,.29,.043,.098,'#888984','metal')
                for side in (-1,1):
                    jamb = mid+side*1.11
                    bx(f,jamb-.064,jamb+.064,-.34,.115,.1,2.16,BAR,'metal',skip='')
                    center = mid+side*.526
                    q(f,center-.526,center+.526,.099,2.17,-.306,'#273a40','glass')
                    for edge in (center-.49,center+.49):
                        bx(f,edge-.032,edge+.032,-.305,-.225,.1,2.16,BAR,'metal')
                    for z,h in ((.11,.19),(.97,.085),(2.04,.12)):
                        bx(f,center-.455,center+.455,-.299,-.213,z,z+h,BAR,'metal')
                    bx(f,center-.18,center+.18,-.203,-.131,2.055,2.14,'#535956','metal')
                    pull = mid+side*.16
                    for z in (.87,1.32):
                        bx(f,pull-.02,pull+.02,-.298,-.083,z,z+.032,BAR,'metal')
                    f.tube((pull,.08,.86),(pull,.08,1.36),.021,slot='metal',color=BAR)
                bx(f,mid+1.04,mid+1.18,.12,.185,1.11,1.38,'#373c40','metal')
                if i == 6:
                    bx(f,mid-1.57,mid+1.57,.01,1.33,-.25,.042,'#9e988c','concrete')
                    for sign in (-1,1):
                        post = mid+sign*1.73
                        f.tube((post,-1,-.32),(post,-1,.8),.082,slot='metal',color='#596268')
                        f.tube((post,-1,.69),(post,-1,.74),.09,slot='metal',color=BAR)
            elif entry:
                x = L*.46
                bx(f,x-1.14,x+1.14,-.07,.09,.04,2.35,BAR,'metal')
                for dx in (-1.04,.05):
                    q(f,x+dx,x+dx+.99,.16,2.26,.1,'#283c43','glass')
                    bx(f,x+dx,x+dx+.99,.11,.15,.95,1.03,BAR,'metal')
        face(m,a,c,elevation)

    m.box(2,6.2,-31,-26,9.51,12.58,'block',BLOCK,'d')
    for args in [(-16,-21,3,6,1.3),(14,24,3,2,1),(-5,-23,3,1.7,.8),(-15,-4,2,2,.9)]:
        x,y,w,h,z = args
        plant(m,x,y,9.64,w,h,z,lod)
    for x,y,length in [(-1,9,24),(12,-5,5),(1,-16,5)]:
        m.tube((x-length*.35,y-length*.35,9.56),(x+length*.35,y+length*.35,9.56),
               .59,n=8,slot='metal',color='#97968c')
