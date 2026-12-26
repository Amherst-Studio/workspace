"""Bay Road Tennis Club and MultiSport Center.
MEASURED: two parallel roof steps, ridge, cross gables and entrance projection.
FOUND: pale patches, opposing cross roofs and parking in the aerial
https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/17/48498/39126
https://www.hampshire.edu/student-life/outdoor-programs-recreation-and-athletics/recreation-and-fitness/bay-road-tennis-club
INFERRED: north lobby and ribbed metal construction.
MADE UP: wall colors, doors, windows, service fittings and thresholds.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME = 'codex_multisport'
IDS = ['toa-380']
PANEL = '#c5c6bc'
TRIM = '#475e59'
ROOF = '#dfe0c5'
LIGHT = '#e1e0d5'


def entry_trim(f,L,north):
    x=L/2
    # Recessed storefront stops, threshold and a pair of narrow pull bars.
    for side in (-1,1):
        j=x+side*1.06
        bx(f,j-.047,j+.047,-.34,.06,.24,2.42,TRIM,'metal')
        u=x+side*.52
        bx(f,u-.42,u+.42,-.345,-.322,.28,.56,'#788381','metal')
        bx(f,u-.32,u+.32,-.339,-.223,2.185,2.292,'#68716c','metal')
        bx(f,u-.03,u+.03,-.225,-.12,2.239,2.365,IRON,'metal')
        v=x+side*.132
        for z in (1.16,1.61):
            bx(f,v-.02,v+.02,-.34,-.16,z-.02,z+.02,METAL,'metal')
        f.tube((v,.16,1.12),(v,.16,1.65),.021,n=8,slot='metal',color='#bcc1b9')
        if north:
            # Canopy stays, shoes and two side lights.
            u=x+side*1.63
            f.tube((u,-1.28,2.92),(u,-.055,3.4),.024,n=6,slot='metal',color=TRIM)
            bx(f,u-.065,u+.065,0,.095,3.31,3.48,TRIM,'metal')
            v=x+side*2.51
            for edge in (v-.965,v+.965):
                bx(f,edge-.035,edge+.035,0,.074,.73,2.51,TRIM,'metal')
            bx(f,v-1.01,v+1.01,0,.082,2.51,2.587,TRIM,'metal')
            bx(f,v-.041,v+.041,-.18,.025,.746,2.492,TRIM,'metal')
            bx(f,v-.91,v+.91,-.173,-.13,2.04,2.099,TRIM,'metal')
    bx(f,x-1.11,x+1.11,0,.071,2.35,2.435,TRIM,'metal')
    bx(f,x-1.03,x+1.03,-.35,.157,.246,.275,'#969991','metal','d')
    if north:
        bx(f,x-.72,x+.72,.23,1.17,.247,.26,'#383e40','paint','d')
        bx(f,x-.46,x+.46,.44,.85,2.665,2.72,'#ebdfba','lit_glass','u')
        f.extrude([(-1.78,.24),(-4.75,.02),(-4.75,-.28),(-1.78,-.28)],
                  x-1.27,x+1.27,'concrete','#aba89c')
        for u in (x-1.65,x+1.65):
            f.tube((u,-1.48,.24),(u,-1.48,1.12),.067,n=10,slot='metal',color=TRIM)
            f.tube((u,-1.48,1.12),(u,-1.48,1.2),.068,n=10,slot='metal',color=STONE)
    else:
        for u in (x-1.32,x+1.32):
            bx(f,u-.155,u+.155,2.385,2.695,-.35,.37,'#98978c','concrete','')
            bx(f,u-.122,u+.122,2.418,2.662,.37,.43,IRON,'metal','')


def draw(m,b,lod,pieces):
    # Independent low roofs over the sidelines stop below the court eaves.
    for side in (-1,1):
        for u,v,h in [(0,18.5,12.36),(18.5,23.45,5.1)]:
            a,bottom=side*u,side*v
            z=h-(v-u)/3
            def sheet(l,r,color,half=False):
                edge=(a+bottom)/2 if half else bottom
                level=(h+z)/2 if half else z
                pts=[(l,a,h),(r,a,h),(r,edge,level),(l,edge,level)]
                if half:
                    m.poly([(l,bottom,z),(r,bottom,z),(r,edge,level),(l,edge,level)],'roof_seam','#ede9d4')
                m.poly(pts if side>0 else pts[::-1],'roof_seam',color)
            if side>0:
                sheet(-40,40.2,ROOF if not u else '#dfe1c7')
            else:
                cuts=[-40,-39,-29,-25,-12,-3,9,14,40.2]
                for j,(l,r) in enumerate(zip(cuts,cuts[1:])):
                    sheet(l,r,'#faf5df' if u or j in (1,3,5,7) else '#e0decb',not u)
            m.box(-40,40.2,bottom-.06,bottom+.06,z-.23,z+.01,'metal',TRIM,'d')
            if not lod:
                for j in range(1,80):
                    x=j-40
                    m.tube((x,a,h),(x,bottom,z),.022,n=4,slot='metal',color='#979b8f',caps=False)
        m.box(-39.7,39.9,side*18.45,side*18.55,5,6.16,'metal_panel',PANEL,'udlr')
    m.box(-40,40.2,-.17,.17,12.32,12.43,'metal',LIGHT)

    def cladding(f,L,ops):
        wall(f,L,-1,3.55,PANEL,ops,lod,'metal_panel')
        bx(f,0,L,0,.06,-.95,.18,'#88877d','concrete')
        if not lod:
            for x in bays(L, max(1,round(L/5))):
                if all(x<o['x0']-.2 or x>o['x1']+.2 for o in ops):
                    bx(f,x-.06,x+.06,0,.08,.2,3.45,'#a2aaa1','metal')

    def end(f,L):
        cladding(f,L,[W(5,1.14,.21,2.31,door=True,leaf=TRIM)])
        for x,y,h,k in [(0,4.6,3.55,5.08),(4.6,23,6.2,12.35),
                        (23,41.5,12.35,6.2),(41.5,L,5.08,3.55)]:
            outline = [(x,0,3.55),(y,0,3.55),(y,0,k),(x,0,h)]
            f.poly(list(dict.fromkeys(outline)),'metal_panel',PANEL)
            f.tube((x,-.08,h),(y,-.08,k),.085,n=4,slot='metal',color=TRIM,caps=False)
            if not lod:
                for i in range(1,round(y-x)):
                    s=x+i
                    bx(f,s-.024,s+.024,0,.045,3.55,h+(k-h)*i/(y-x),'#aeb3a9','metal')
        if not lod:
            lamp(f,6,2.55)
            louvre(f,23,3.2,8.5,9.8)
            for x in (1,44):
                downpipe(f,x,3.52)

    face(m,(39.9,-23.15),(39.9,23),end)
    face(m,(-39.7,23),(-39.7,-23.15),end)

    def longwall(f,L):
        cladding(f,L,[W(L-4,1.1,.22,2.32,door=True,leaf=TRIM)] if L>30 else [])
        if not lod:
            for x in bays(L,round(L/16)):
                downpipe(f,x,3.35)
                for z in (.61,2.41):
                    bx(f,x-.095,x+.095,0,.195,z,z+.042,TRIM,'metal')
            if L>30:
                lamp(f,L-5,2.48)
                louvre(f,6,1.5,1.2,2.1)

    face(m,(-39.7,-23.15),(-18.9,-23.15),longwall)
    face(m,(-11.9,-23.15),(39.9,-23.15),longwall)
    face(m,(39.9,23),(-10.65,23),longwall)
    face(m,(-18.65,23),(-39.7,23),longwall)
    for x in (-18.65,-10.65):
        m.box(x-.06,x+.06,22.94,26,-1,3.55,'metal_panel',PANEL,'udbf')

    def portal(f,L,north):
        h=3.52 if north else 6.12
        ops=[W(L/2,2.08,.24,2.34,door=True,leaf=TRIM)]
        if north:
            ops.extend(W(x,1.85,.72,2.5,bars=(1,0),frame=TRIM,head=None)
                       for x in (1.49,L-1.49))
        wall(f,L,-1,h,PANEL,ops,lod,'metal_panel')
        if north:
            bx(f,L/2-1.85,L/2+1.85,0,1.48,2.72,2.92,TRIM,'metal','')
        else:
            bx(f,L/2-1.45,L/2+1.45,0,2.72,2.83,3.02,LIGHT,'metal','')
            for x in (L/2-1.32,L/2+1.32):
                bx(f,x-.06,x+.06,2.48,2.6,-.25,2.83,TRIM,'metal','')
        bx(f,L/2-1.9,L/2+1.9,0,1.78,-.45,.24,STONE,'concrete')
        if not lod:
            # The entrance has pull bars in place of the stock handles.
            f.f=[face for face in f.f if face[2] != "#b09a5e"]
            entry_trim(f,L,north)
            for x in (L/2-1.27,L/2+1.27):
                lamp(f,x,2.12)
            if not north:
                louvre(f,L/2,2,4.6,5.58)

    face(m,(-18.9,-23.15),(-11.9,-23.15),lambda f,L:portal(f,L,False))
    face(m,(-10.65,26),(-18.65,26),lambda f,L:portal(f,L,True))
    pitched(m,-18.65,-10.65,18.4,26,3.52,24,'v',False,.18,LIGHT,PANEL,lod)
    pitched(m,-18.9,-11.9,-23.15,-11,6.12,34,'v',False,.2,'#d5d6c1',PANEL,lod)
    for x in (-18.9,-11.9):
        m.box(x-.04,x+.04,-23.14,-18.45,3.48,6.12,'metal_panel',PANEL,'udbf')
    if not lod:
        m.box(-8.4,-6.6,-23.8,-23.14,.15,1.72,'metal','#8c9489')
        # Meter cans, lockable access covers and conduit clamps.
        for x in (-7.99,-7.11):
            m.box(x-.39,x+.39,-23.84,-23.8,.27,1.61,'metal','#757e77','b')
            m.tube((x,-23.84,1.32),(x,-24.04,1.32),.18,n=12,slot='metal',color=METAL)
            m.tube((x,-24.04,1.32),(x,-24.08,1.32),.141,n=12,slot='glass',color='#8b978f')
            m.box(x+.21,x+.245,-23.92,-23.84,.57,.76,'metal',IRON,'b')
        for x in (-8,-7.4):
            for z in (1.96,2.87):
                m.box(x-.106,x+.106,-23.41,-23.15,z,z+.05,'metal',IRON,'b')
            m.tube((x,-23.34,.1),(x,-23.34,3.25),.05,slot='metal',color=DARK)

draw.angle = -3
build = turned(draw)
