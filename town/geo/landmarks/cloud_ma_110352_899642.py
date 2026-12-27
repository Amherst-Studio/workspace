"""Hadley Farm Museum. MEASURED north ridge and unequal eaves, 2024 3DEP.
FOUND west elevation and scrolled surround in June 2013 exterior photographs
https://commons.wikimedia.org/wiki/Category:Hadley_Farm_Museum
INFERRED bay centres and closed leaves. MADE UP east and end openings.
"""
from mesh import Mesh
from math import atan2, pi

NAME = 'hadley_farm_museum'
IDS = ['ma-110352_899642']
WHITE, TRIM, TIN = '#eff0f1', '#dfe6ef', '#fffdf5'


def build(b, lod, m, pieces):
    # In this frame the long public elevation faces -Y.
    barn = Mesh()
    def wall(length, high, bays, public=False):
        w = Mesh()
        def board(a,b,z,h):
            if b>a and h>z:
                w.box(a,b,0,.17,z,h,'clapboard',WHITE,skip='ud'+('l' if a==-length else '')+('r' if b==length else ''))
        def trim(a,b,z,h,d=.05):
            w.box(a,b,-d,.01,z,h,'wood',TRIM,skip='b')
        for row,(base,top) in enumerate([(-1.2,2.96),(2.96,high)]):
            end=-length
            for c in bays:
                door=public and row==0 and c==0
                z,h=(.16,2.35) if door else ((.71,2.15) if row==0 else (3.62,5.08))
                a,b=c-.62,c+.62
                board(end,a,base,top)
                board(a,b,base,z)
                board(a,b,h,top)
                end=b
                w.box(a,b,.095,.15,z,h,'wood' if door else 'glass',TRIM if door else '#343538')
                if lod:continue
                trim(a-.095,a+.04,z-.06,h+.1)
                trim(b-.04,b+.095,z-.06,h+.1)
                trim(a,b,h-.04,h+.1)
                trim(a-.12,b+.12,z-.07,z+.045,.095)
                if door:
                    w.box(-.018,.018,.06,.09,z,h,'wood',TRIM,skip='b')
                    for j in (-1,1):
                        for k in range(3):
                            u=j*(.13+.174*k)
                            w.box(u-.071,u+.071,.075,.09,1.97,2.24,'glass','#343538')
                    continue
                for dx in (-.3,0,.3):
                    w.box(c+dx-.013,c+dx+.013,.05,.097,z,h,'wood',TRIM,skip='b')
                for k in (1,2,3):
                    u=z+(h-z)*k/4
                    t=.038 if k==2 else .014
                    w.box(a,b,.042,.096,u-t,u+t,'wood',TRIM)
            board(end,length,base,top)
        for x in [-length,length-.16]:trim(x,x+.16,-.12,high-.17)
        trim(-length,length,high-.16,high,.085)
        return w

    for y,h,angle in [(-6.88,5.48,0),(6.88,5.52,pi)]:
        barn.add(wall(9.95,h,[-7.75,-3.87,0,3.87,7.75],y<0),(0,y,0),angle)
    for s in (-1,1):
        end=wall(6.88,5.48,[-4.25,0,4.25])
        end.poly([(-6.88,0,5.48),(6.88,0,5.48),(0,0,9.55)],'clapboard',WHITE)
        barn.add(end,(s*9.95,0,0),s*pi/2)
    barn.extrude([(-7,5.43),(0,9.55),(7,5.43),(7,5.54),(0,9.66),(-7,5.54)],
                 -10.03,10.03,'roof_seam',TIN)
    if not lod:
        for k in range(-21,22):
            for s in (-1,1):
                barn.tube((k*.46,0,9.665),(k*.46,s*7,5.55),.018,n=5,slot='metal',color=TIN)
        for s in (-1,1):
            barn.box(.72*s-.11,.72*s+.11,-7.07,-6.85,.05,2.58,'wood',TRIM)
        barn.box(-1.24,1.24,-7.85,-6.85,-.35,.09,'stone','#918c81')
        barn.box(-1,1,-7.14,-6.85,2.59,2.8,'wood',TRIM)
        # Broken swan neck. Each return ends in a turned boss.
        for s in (-1,1):
            last=None
            for j in range(15):
                t=j/14
                x=s*(1.06-.92*t)
                z=2.84+.68*t*t*(3-2*t)
                if last:
                    u,h=last
                    face=[(u,-7,2.8),(x,-7,2.8),(x,-7,z),(u,-7,h)]
                    barn.poly(face if s<0 else face[::-1],'wood',TRIM)
                    for r,y,dz in [(.055,-7.09,0),(.024,-7.06,-.09)]:
                        barn.tube((u,y,h+dz),(x,y,z+dz),r,n=8,caps=False,slot='wood',color=TRIM)
                last=x,z
            for r,y in [(.115,-7.17),(.076,-7.19),(.037,-7.22)]:
                barn.tube((s*.145,y+.035,3.49),(s*.145,y,3.49),r,n=14,slot='wood',color=TRIM)
            for z in [.15,.64,2.19,2.54]:
                barn.box(s*.74-.14,s*.74+.14,-7.125,-7.03,z,z+.06,'wood',TRIM)
        for j in range(-12,13):
            barn.box(j*.08-.021,j*.08+.021,-7.18,-7.11,2.69,2.77,'wood',TRIM)
        barn.box(-.115,.115,-7.075,-6.99,2.81,3.2,'wood',TRIM)
        barn.box(-.15,.15,-7.1,-6.99,3.205,3.25,'wood',TRIM)
        barn.box(.05,.09,-6.85,-6.76,1.03,1.25,'metal','#423933')
        barn.tube((.07,-6.89,1.16),(.07,-6.83,1.16),.027,slot="metal",color="#4a433d")
        for s in (-1,1):
            for k in (-1,0,1):
                x=s*.74+k*.047
                barn.box(x-.009,x+.009,-7.082,-7.064,.71,2.18,"wood",TRIM)
        barn.tube((.07,-6.89,1.16),(.19,-6.89,1.16),.018,slot='metal',color='#4a433d')
        barn.box(1.02,1.21,-6.94,-6.87,1.31,1.62,'metal','#403c38')
    m.add(barn,yaw=atan2(-19.9,.28))
