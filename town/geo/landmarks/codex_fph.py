"""Hampshire FPH lecture and classroom wings.
MEASURED two roof levels, plant enclosures, north canopy, lower east grade.
FOUND brick returns, deep concrete lintels and entrance steps
https://live.staticflickr.com/8155/7613565194_2771b7dcf5_b.jpg
https://live.staticflickr.com/3042/2549335597_7b19995d44_b.jpg
INFERRED north approach from the green and lower path.
MADE UP classroom spacing, service doors and court details.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import face, wall, W, bx, lamp, plant, louvre, bays, q

NAME = 'codex_fph'
IDS = ['toa-456']
BRICK = '#6f3e29'
TRIM = '#87877d'
FRAME = '#26292b'


def build(b, lod, m, pieces):
    r = b['ring']
    # The projecting north porch is open below its slab.
    for ring, h in [(r[2:24]+r[29:31],7.08), (r[23:30],5.95)]:
        m.poly([(*p,h) for p in ring],'roof_membrane','#757372')
    a, c = r[29], r[23]
    face(m,a,c,lambda f,L: q(f,0,L,5.95,7.08,0,BRICK))
    def elevation(f,L):
        main = i == 30
        east = i == 27
        court = i in (15,20,23)
        ops = []
        def pane(x,w,z,t,count=3):
            ops.append(W(x,w,z,t,frame=FRAME,glass='#202f35',head=None,
                         sill=False,depth=.24,bars=(count,1)))
        def door(x,z):
            ops.append(W(x,2.04,z,z+2.1,door=True,frame=FRAME,leaf=FRAME,depth=.4))
        if main:
            pane(L/2,L-1.3,3.7,6.05,9)
            door(L/2,.12)
            pane(L/2,2.04,2.39,2.86,1)
            if not lod:
                # Concrete planter at one end of the landing, fixed seat opposite.
                bx(f,L-5.35,L-2.25,2.15,2.94,.099,.63,TRIM,'concrete',skip='')
                bx(f,L-5.42,L-2.18,2.09,3,.64,.735,'#b4ae9c','stone',skip='')
                bx(f,L-5.25,L-2.35,2.22,2.87,.74,.756,'#453b2c','stone',skip='')
                for u in (2.4,4.7):
                    bx(f,u,u+.11,.6,1.04,.098,.51,FRAME,'metal',skip='')
                for j in range(4):
                    bx(f,2.2,5,.55+j*.135,.66+j*.135,.515,.578,'#84674d','wood',skip='')
                for u in (1,L-1):
                    bx(f,u-.255,u+.255,2.34,2.85,.096,.31,'#aca290','stone',skip='')
                for u in (L/2-2.1,L/2+2.1):
                    bx(f,u-.39,u+.39,1.21,1.47,2.93,3.024,'#e3dfce','lit_glass',skip='')
                bx(f,L/2-1.24,L/2+1.24,-.05,.14,2.26,2.36,FRAME,'metal')
                bx(f,L/2-1.04,L/2+1.04,.19,1.41,.108,.119,'#373934','metal',skip='')

            for x in (L/2-3.75,L/2+3.75):
                pane(x,5.25,.16,2.89)
            bx(f,.55,L-.55,-.02,.24,6.06,7.05,TRIM,'concrete')
            bx(f,.53,L-.53,-.02,3.1,3.01,3.62,TRIM,'concrete',skip='')
            for x in (1, L-1):
                bx(f,x-.19,x+.19,2.4,2.79,-1.35,3,TRIM,'concrete',skip='')
            bx(f,.3,L-.3,0,3.45,-1.41,.105,TRIM,'concrete')
            for k in range(7):
                bx(f,.35,L-.35,3.46+k*.33,3.78+k*.33,-1.44,-.05-.16*k,TRIM,'concrete',skip='d')
            if not lod:
                for x in (2,L-2):
                    for y,z in [(3.5,.94),(5.66,-.1)]:
                        f.tube((x,-y,z-1.12),(x,-y,z),.04,slot='metal',color=FRAME)
                    f.tube((x,-3.5,.94),(x,-5.66,-.1),.04,slot='metal',color=FRAME)
        elif east or court or i in (9,26):
            n = max(2,round(L/5.6))
            floor = -1.04 if east else .52 if court else .18
            for k,x in enumerate(bays(L,n,.54)):
                w = (L-1.08)/n-.55
                if (court and k==0) or (east and k==n-2) or (i==9 and k==2):
                    door(x,floor)
                    bx(f,x-1.55,x+1.55,0,1.38,floor+2.27,floor+2.49,TRIM,'concrete',skip='')
                    if not lod:
                        lamp(f,x+1.28,floor+1.8)
                elif i != 26 or k == 1:
                    pane(x,w,floor+.67,floor+2.16)
                pane(x,w,h-2.45,h-.72)
            bx(f,.45,L-.45,0,.13,h-.68,h-.11,TRIM,'concrete')
        elif i == 7:
            door(L/2,.21)
            if not lod:
                louvre(f,1,1.2,1.2,2.4)
        elif i in (3,4,5,28,29):
            bx(f,.13,L-.13,0,.075,3.1,3.24,'#593730','brick')
            if i == 29:
                bx(f,.08,3.72,-.03,.18,-1.45,7.04,BRICK,"brick")
                bx(f,.22,3.55,.17,.21,1.5,1.87,'#b8b19e')
        if not lod:
            for o in ops:
                left,right,lo,hi = (o[k] for k in ('x0','x1','z0','z1'))
                if lo > 3:
                    continue
                if o.get('door'):
                    bx(f,left-.04,right+.04,-.415,.17,lo-.045,lo+.018,'#a6aaa5','metal')
                    for u in (left,right):
                        bx(f,u-.05,u+.05,-.385,.065,lo+.02,hi+.03,FRAME,'metal')
                    for side in (-1,1):
                        center = (left+right)/2+side*.51
                        bx(f,center-.36,center+.36,-.36,-.319,lo+.043,lo+.27,'#807f73','metal')
                        bx(f,center-.18,center+.18,-.35,-.24,hi-.16,hi-.063,'#878680','metal')
                        bx(f,center-.37,center+.37,-.35,-.27,lo+.86,lo+.92,'#a5a394','metal')
                else:
                    bx(f,left,right,-.15,.09,lo-.046,lo+.015,TRIM,'concrete')
                    bx(f,left,right,-.09,.067,hi+.01,hi+.078,FRAME,'metal')
                    for k in range(1,o['bars'][0]+1):
                        u = left+(right-left)*k/(o['bars'][0]+1)
                        bx(f,u-.029,u+.029,-.185,-.068,lo+.032,hi-.032,FRAME,'metal')
            if i == 7:
                bx(f,5.5,6.11,0,.23,1.14,1.91,'#777975','metal')
                for u in (5.63,5.98):
                    f.tube((u,-.13,-.12),(u,-.13,1.18),.032,slot='metal',color=FRAME)
        wall(f,L,-1.47,h,BRICK if i%3 else '#693925',ops,lod)
        bx(f,.12,L-.12,-.1,.05,h-.065,h+.03,'#585658','metal')

    for i in range(2,31):
        h = 5.95 if 23 <= i <= 28 else 7.08
        face(m,r[i],r[i+1] if i<30 else r[2],elevation)
    for x,y,w,d,z in [(7,8,3.8,9,10.85),(-13.45,-26.4,2.2,3.85,10.17)]:
        m.box(x-w/2,x+w/2,y-d/2,y+d/2,7,z,'brick',BRICK,'d')
        m.box(x-w/2-.07,x+w/2+.07,y-d/2-.07,y+d/2+.07,z-.11,z+.05,'metal',FRAME,'d')
    for y in (-20,-3,15):
        plant(m,16,y,5.94,1.7,1.55,.81,lod)
    plant(m,-4,28,7.07,1.4,2,.95,lod)
