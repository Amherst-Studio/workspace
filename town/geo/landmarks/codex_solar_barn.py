"""Hadley solar barn.
MEASURED: USGS 2024 ridge south of record centre, two slopes and long south eave.
FOUND: https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
Pale metal roof, three photovoltaic fields and eight vents.
INFERRED: livestock use from tanks and storage yard, west approach.
MADE UP: curtain bays, sliding doors, service hardware and posts.
"""
import os
import sys
from math import atan2
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import Mesh, face, q, bx, W, wall, lamp, louvre, downpipe

NAME = 'codex_solar_barn'
IDS = ['ma-113499_907004']
TRIM = '#d1d2cc'
STEEL = '#666b65'
CLAD = '#b3b8b0'
BASE = '#89867b'


def build(b, lod, m, pieces):
    barn = Mesh()
    ridge = -4.55
    south, north = -15.85, 11.1

    def z(y):
        return 9.68 - .327*abs(y-ridge)

    for a,c in ((-20.55,ridge),(ridge,11.55)):
        roof = Mesh()
        roof.box(-40.83,40.83,a,c,-.17,0,'roof_seam','#d9dad7')
        if a < ridge:
            for l,r,top,n in ((-39,-6,-5.45,21),(-5,2,-5.45,4),(2.35,40,-14,24)):
                roof.box(l,r,-19.6,top,.04,.16,'metal_panel','#8c9597')
                if not lod:
                    for j in range(1,n):
                        x=l+(r-l)*j/n
                        roof.box(x,x+.055,-19.56,top-.03,.16,.2,'metal',TRIM,'d')
                    for j in range(1,round((top+19.6)/1.8)):
                        y=-19.6+j*1.8
                        roof.box(l+.01,r-.01,y,y+.065,.16,.21,'metal',TRIM,'d')
        roof.v=[(x,y,h+z(y)) for x,y,h in roof.v]
        barn.add(roof)
    for j in range(8):
        x=-4.8+5.63*j
        barn.box(x-.4,x+.4,ridge-.42,ridge+.42,9.38,10.21,'metal',STEEL,'d')
        barn.box(x-.55,x+.55,ridge-.57,ridge+.57,10.21,10.33,'metal',TRIM,'d')

    def end(f,L):
        peak=abs(ridge-start)
        h0,h1=z(start)-.08,z(stop)-.08
        openings=[W(3.1,1.12,.08,2.18,door=True,leaf=STEEL,sill=False,head=None,depth=.18)]
        wall(f,L,-1,4.3,CLAD,openings,lod,'metal_panel')
        f.poly([(0,0,4.3),(L,0,4.3),(L,0,h1),(peak,0,9.59),(0,0,h0)],'metal_panel',CLAD)
        for u in (8,19.6):
            bx(f,u-2.3,u+2.3,0,.11,.05,4.16,STEEL,'metal_panel')
            for s in (-1,1):
                x=u+s*1.09
                bx(f,x-1.065,x+1.065,.11,.17,.09,4.12,'#869287','metal_panel')
        if lod:
            return
        for u in (8,19.6):
            bx(f,u-2.55,u+2.55,0,.31,4.17,4.35,TRIM,'metal')
            for sign in (-1,1):
                x=u+sign*2.21
                bx(f,x-.08,x+.08,.12,.24,.07,4.14,TRIM,'metal','')
                bx(f,x-.14,x+.14,.35,.63,0,1.06,'#ada16a','metal','')
                k=u+.19*sign
                bx(f,k-.035,k+.035,.17,.28,.96,1.38,'#383e37','metal')
            for i in range(1,8):
                bx(f,u-2.16,u+2.16,.17,.195,i*.5,i*.5+.037,STEEL,'metal')
            lamp(f,u+2.86,3)
        bx(f,2.37,3.83,0,.55,.01,.08,BASE,'concrete')
        bx(f,2.24,3.96,0,.83,2.49,2.62,STEEL,'roof_seam')
        for x in (2.48,3.72):
            bx(f,x-.05,x+.05,0,.1,.08,2.28,TRIM,'metal')
        bx(f,2.37,3.83,0,.14,2.2,2.32,TRIM,'metal')
        bx(f,2.68,3.07,-.15,-.06,1.96,2.06,TRIM,'metal','')
        lamp(f,4.23,2.24)
        downpipe(f,.61,4.1)
        louvre(f,peak,2.4,5.6,7.3)

    for x,start,stop in ((40.5,south,north),(-40.5,north,south)):
        face(barn,(x,start),(x,stop),end)
    for s,y in ((1,south),(-1,north)):
        def side(f,L):
            h=z(y)-.11
            q(f,0,L,-1,1,0,BASE,'concrete')
            q(f,0,L,1,h,-.1,'#83877c','metal_panel')
            for j in range(17):
                u=.11+j*(L-.22)/16
                bx(f,u-.105,u+.105,-.13,.08,.98,h,TRIM,'metal','')
                if s==1:
                    bx(f,u-.11,u+.11,4,4.22,-.3,4.5,STEEL,'metal','')
            bx(f,-.035,L+.035,0,.13,.9,1.12,STEEL,'metal')
            if lod:
                return
            bx(f,-.04,L+.04,-.14,.11,h-.24,h-.04,STEEL,'metal','')
            for j in range(16):
                u=.11+j*(L-.22)/16
                c=u+(L-.22)/16
                for t in (1.41,1.81,2.21,2.61):
                    bx(f,u+.105,c-.105,-.1,-.025,t,t+.049,STEEL,'metal')
                bx(f,u+.105,c-.105,-.1,.01,2.95,h-.24,('#c2c3b5','#b8bcae','#bdbbae')[j%3],'metal_panel')
                bx(f,u+.105,c-.105,-.12,.055,2.85,2.95,TRIM,'metal','')
                if s==1:
                    bx(f,u-.155,u+.155,3.95,4.27,0.01,.48,BASE,'concrete','')
                    f.tube((u,-4.11,3.23),(u+1.05,-4.11,4.34),.067,n=6,slot='metal',color=STEEL)
                if j in (1,7,14):
                    lamp(f,u,2.55)
            if s==1:
                bx(f,-.04,L+.04,3.96,4.26,4.29,4.47,STEEL,'metal','')
                bx(f,0,L,4.63,4.82,4.24,4.46,TRIM,'metal','')
            else:
                for u in (1,39,78):
                    downpipe(f,u,4.15)
        face(barn,(-40.5*s,y),(40.5*s,y),side)
    m.add(barn,yaw=atan2(15.27,79.7))
