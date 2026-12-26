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
BRICK = '#894937'
TRIM = '#b8b19e'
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
                bx(f,.22,3.55,.17,.21,1.5,1.87,TRIM)
        wall(f,L,-1.47,h,BRICK if i%3 else '#81402e',ops,lod)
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
