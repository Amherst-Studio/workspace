"""Amherst Medical Center.
MEASURED: stepped plan, T-shaped roof ridge and mechanical cabinets.
FOUND: grey roof and east approach in the 2025 state aerial
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: repeated west windows, two levels and glazed entry canopy.
MADE UP: wall finishes, bay divisions, frames, entrance and service details.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, wall, face, turned, bx, bays, q
from old_campus_common import uv

NAME = 'codex_medical'
IDS = ['toa-16181']
WALL = ('#997865','#a27f6c','#977765')
BAND, FRAME, ROOF = '#c5b6a2', '#49484a', '#7e8484'


def draw(m, b, lod, pieces):
    ring = uv(b['ring'],-8.08)
    m.poly([(x,y,7.66) for x,y in ring],'roof_membrane',ROOF)
    for j,p in enumerate(ring):
        def elevation(f,L):
            ops = []
            def window(c,w,z,n=1):
                ops.append(W(c,w,z,z+1.55,head=None,frame=FRAME,glass='#354754',
                             depth=.18,bars=(n,0),sill=True))
            if j==12:
                ops.append(W(L/2,2.3,.25,2.35,door=True,leaf=FRAME,head=None))
                for x in (.82,L-.82):
                    window(x,1.02,.8,0)
                window(L/2,4.8,4.26,4)
            elif j==24:
                for k,x in enumerate(bays(L,16,.84)):
                    window(x,1.67,3.98)
                    if k==5:
                        ops.append(W(x,1.98,-.46,1.64,door=True,leaf=FRAME,head=None))
                    else:
                        window(x,1.67,.34)
            elif j in (3,5,6,7,9,10,14,15,17,19,23):
                for k,x in enumerate(bays(L,max(1,round(L/3.9)),.38)):
                    width = 2.43 if j in (10,14) else 1.76
                    window(x,width,4.45)
                    if j==19 and k==4:
                        ops.append(W(x,1.26,-.31,1.79,door=True,leaf=FRAME,head=None))
                    elif j!=15:
                        window(x,width,.92)
            wall(f,L,-1.4,7.66,WALL[j%3],ops,lod,'brick')
            bx(f,0,L,-.11,.09,7.55,7.83,BAND,'metal')
            if not lod:

                # Deep bronze stops, drip caps and low-profile door hardware.
                for o in ops:
                    a,c,z,h = (o[k] for k in ('x0','x1','z0','z1'))
                    if z>3: continue
                    for x in (a-.012,c-.053):
                        bx(f,x,x+.065,-.14,.035,z+.015,h-.008,FRAME,'metal',skip='')
                    bx(f,a-.11,c+.11,.002,.092,h,h+.085,BAND,'stone')
                    if not o.get('door'):
                        bx(f,a+.066,c-.066,-.15,.015,h-.071,h-.009,FRAME,'metal')
                        continue
                    bx(f,a+.01,c-.01,-.37,.09,z-.012,z+.027,'#9d998c','metal',skip='')
                    leaves = 2 if c-a>1.6 else 1
                    for x in bays(c-a,leaves):
                        x += a
                        bx(f,x-.2,x+.2,-.346,-.25,h-.15,h-.064,'#797874','metal',skip='')
                        bx(f,x-.36,x+.36,-.344,-.335,z+.04,z+.23,'#766f65','metal')
                    if j==12:
                        bx(f,c+.14,c+.31,.01,.09,1.11,1.39,FRAME,'metal')
                        bx(f,c+.17,c+.28,.09,.11,1.18,1.31,'#a9b2ad','metal')
                        bx(f,a-.31,a-.12,.01,.08,1.03,1.27,'#93948c','metal')
                        f.tube((a-.215,-.08,1.15),(a-.215,-.114,1.15),.074,
                               slot='metal',color='#426184')
                bx(f,0,L,0,.065,3.18,3.39,BAND,'stone')
                bx(f,0,L,0,.04,6.81,6.94,BAND,'stone')
                if j in (10,14,19,24):
                    for x in (.17,L-.17):
                        bx(f,x-.11,x+.11,-.01,.19,-1.13,7.54,BAND,'stone')
                if j==24:
                    x = bays(L,16,.84)[5]
                    bx(f,x-1.85,x+1.85,0,1.79,2.2,2.39,FRAME,'metal')
                    for u in (x-1.68,x+1.68):
                        bx(f,u-.07,u+.07,1.52,1.66,-1,2.2,FRAME,'metal')
                if j==15:
                    for k in range(9):
                        bx(f,1.1,L-1.1,0,.12,1.1+.13*k,1.18+.13*k,FRAME,'metal')
        face(m,p,ring[(j+1)%len(ring)],elevation)

    def ridge(a,c,center,half,h,z,cross=False):
        def point(u,v,H):
            return (u,center+v,H) if cross else (center-v,u,H)
        for v,V,l,r in [(-half,0,z,h),(0,half,h,z)]:
            m.poly([point(a,v,l),point(c,v,l),point(c,V,r),point(a,V,r)],
                   'roof_seam','#a59e91')
        for u in (a,c):
            g = [point(u,-half,z),point(u,half,z),point(u,0,h)]
            m.poly(g[::-1] if u==a else g,'stucco',BAND)
    ridge(-28.52,28.54,7.6,2.98,10.6,7.62)
    ridge(7.62,21.78,-3.21,2.85,10.51,7.61,True)
    for x in (14.4,17.35,19.08):
        m.poly([(u,v,10.56-(v+3.21)*2.9/2.85) for u,v in
                [(x,-2.34),(x+.72,-2.34),(x+.72,-1.5),(x,-1.5)]],
               'glass','#39434b')
    # Dark roof lights on the western pitch.
    for y in (-20,-17,-12,-8,-4,5,10,16,20,24):
        m.poly([(x,t,x+3.045) for x,t in [(5.55,y),(6.24,y),(6.24,y+.88),(5.55,y+.88)]],
               'glass','#34434c')
    for x,y,w,length,H in [(-7.6,15.39,2.56,10.17,10.28),
                            (-7.36,-26.91,2.63,10.45,10.25),(9.54,-10.2,3.42,4.72,10.4)]:
        m.box(x,x+w,y,y+length,7.65,H,'metal_panel','#b6b8b4')
        m.box(x-.06,x+w+.06,y-.06,y+length+.06,H,H+.11,'metal','#d4d4cb')
        if not lod:
            for k in range(7):
                m.box(x-.07,x+.03,y+.32,y+length-.32,H-1.6+.16*k,H-1.52+.16*k,'metal',FRAME)
            for t in (y+1,y+2.7):
                m.tube((x+w/2,t,H+.1),(x+w/2,t,H+.19),.72,n=14,color=FRAME)
    for y in (-26,-9,10,25):
        for x in (-16,-12,-1,2):
            m.box(x,x+.77,y,y+.74,7.64,8.08,'metal_panel','#bbbcb6')
            m.box(x-.06,x+.83,y-.08,y+.82,8.08,8.18,'metal','#d6d4c9')
    if not lod:
        for x,y in [(-13,-15),(-11,-14),(-8,8),(-11,7),(13,9),(16,9),(17,16),(17,-16),(15,-15)]:
            m.tube((x,y,7.65),(x,y,8.23),.17,n=8,color=FRAME)
            m.tube((x,y,8.23),(x,y,8.34),.26,n=8,color=BAND)
    # Covered drop-off facing the loop.
    for y in (-5.47,-.69):
        m.box(21.67,25.65,y-.045,y+.045,2.87,3.16,'metal',BAND)
    for y in (-4.57,-1.56):
        m.box(21.69,21.94,y-.066,y+.066,1.79,2.24,'metal',FRAME)
        m.box(21.93,21.97,y-.06,y+.06,1.88,2.16,'lit_glass','#efe1b8')
    m.box(21.64,25.61,-5.51,-.67,2.96,3.13,'metal',FRAME)
    ridge(21.66,25.64,-3.09,2.45,3.77,3.12,True)
    for y in (-5.18,-.99):
        m.box(24.88,25.24,y-.18,y+.18,-.7,1.04,'stone',BAND)
        m.box(24.95,25.17,y-.11,y+.11,1.04,2.97,'metal',FRAME)
    if not lod:
        for y in (-5.18,-.99):
            m.box(24.8,25.32,y-.26,y+.26,.96,1.07,'stone','#ad9f88')
            m.box(24.84,25.28,y-.22,y+.22,2.77,2.95,'metal',FRAME)
        for y in (-3.74,-2.44):
            m.box(22.86,23.28,y-.14,y+.14,2.91,2.97,'metal',FRAME)
            m.box(22.9,23.24,y-.1,y+.1,2.89,2.91,'lit_glass','#f1e4bc')
        m.box(21.7,22.55,-4.27,-1.68,.232,.251,'paint','#353537')
    m.box(21.65,25.55,-5.38,-.76,-.32,.23,'concrete','#b5afa4')


draw.angle = -8.08
build = turned(draw)
