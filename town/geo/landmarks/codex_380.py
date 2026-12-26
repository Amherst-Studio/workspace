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
ROOF = '#afb4a4'
LIGHT = '#e1e0d5'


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
                    m.poly([(l,bottom,z),(r,bottom,z),(r,edge,level),(l,edge,level)],'roof_seam','#d0cfc3')
                m.poly(pts if side>0 else pts[::-1],'roof_seam',color)
            if side>0:
                sheet(-40,40.2,ROOF if not u else '#b4b8a9')
            else:
                cuts=[-40,-39,-29,-25,-12,-3,9,14,40.2]
                for j,(l,r) in enumerate(zip(cuts,cuts[1:])):
                    sheet(l,r,LIGHT if u or j in (1,3,5,7) else '#c9c9bb',not u)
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
            for x in (L/2-1.27,L/2+1.27):
                lamp(f,x,2.12)
            if not north:
                louvre(f,L/2,2,4.6,5.58)

    face(m,(-18.9,-23.15),(-11.9,-23.15),lambda f,L:portal(f,L,False))
    face(m,(-10.65,26),(-18.65,26),lambda f,L:portal(f,L,True))
    pitched(m,-18.65,-10.65,18.4,26,3.52,24,'v',False,.18,LIGHT,PANEL,lod)
    pitched(m,-18.9,-11.9,-23.15,-11,6.12,34,'v',False,.2,ROOF,PANEL,lod)
    for x in (-18.9,-11.9):
        m.box(x-.04,x+.04,-23.14,-18.45,3.48,6.12,'metal_panel',PANEL,'udbf')
    if not lod:
        m.box(-8.4,-6.6,-23.8,-23.14,.15,1.72,'metal','#8c9489')
        for x in (-8,-7.4):
            m.tube((x,-23.34,.1),(x,-23.34,3.25),.05,slot='metal',color=DARK)

draw.angle = -3
build = turned(draw)
