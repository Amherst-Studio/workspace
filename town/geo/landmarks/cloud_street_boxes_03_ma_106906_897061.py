"""Gazette building
MEASURED 2024 sloped white roof 8.7 down to 7.68 and up to 8.12.
FOUND Paired windows in two rows, cellar grilles and pale portal.
https://hosting.tighebond.com/northamptonma_public/
INFERRED Armory front edge 1 and canopy on 0.
MADE UP service details, hidden sides and exact divisions.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_street_boxes_03_osm_113468768 import (wall, panel, opening, plant, rotate,
    IRON, PALE, Mesh, radians, sin, cos, pi)
from letters import sign

NAME = 'cloud_street_boxes_03_ma_106906_897061'
IDS = ['ma-106906_897061']


def build(b,lod,m,pieces):
    R=rotate(b,-36)
    M=Mesh()
    brick=('brick','#d18d52')
    stone='#dbc7a2'
    def h(x):
        return max(8.04-.037*x,6.86+.073*x)
    x=1.18/.11
    def valley(i):
        (a,c),(d,e)=R[i],R[i+1]
        return x,c+(e-c)*(x-a)/(d-a)
    for P in [[valley(0),R[1],R[2],valley(2)],[R[0],valley(0),valley(2),R[3]]]:
        M.poly([(u,v,h(u)) for u,v in P],'roof_membrane','#e4e3d8')
    for i,a in enumerate(R):
        def side(f,L):
            count=[9,3,9,2][i]
            top=[8.96,9.23,8.96,8.56][i]
            panel(f,0,L,7.58,top,*brick,.08 if i==1 else 0)
            f.box(.18,L-.18,.095,.28,7.59,top+.05,'stone',stone)
            for z in (7.93,top-.13):
                f.box(.04,L-.04,-.16,.06,z,z+.12,'stone',stone)
            for j in range(count):
                x=(j+.5)*L/count
                l,r=j*L/count,(j+1)*L/count
                main=i==1 and j==1
                entry=main or (i==0 and j==6) or (i==2 and j==1)
                if entry:
                    portal=Mesh()
                    opening(portal,lod,l,r,-1.2,4.71,x,1.96,.11,3.81,brick,IRON,2,3,door=True)
                    f.add(portal,(0,.23,0))
                    for u in (l,r):
                        f.poly([(u,0,-1.2),(u,.23,-1.2),(u,.23,4.71),(u,0,4.71)][::1 if u==l else -1],*brick)
                    for u in (x-1.2,x+1.2):
                        f.box(u-.18,u+.18,.016,.29,0,4.42,'stone',stone)
                        f.box(u-.27,u+.27,.006,.31,3.94,4.13,'stone',PALE)
                        f.box(u-.12,u+.12,.009,.135,2.44,2.83,'metal',IRON)
                    f.box(l,r,.015,.24,4.43,4.71,'stone',stone)
                    f.box(x-1.04,x+1.04,.04,.29,2.44,2.68,'stone',PALE)
                    if not lod:
                        for u in (x-1.2,x+1.2):
                            f.box(u-.079,u+.079,.003,.04,2.48,2.78,'lit_glass','#ffe3ab')
                            for z in (.22,.37,3.79):
                                f.box(u-.21,u+.21,.007,.25,z,z+.075,'stone',stone)
                        for k in range(5):
                            u=x-.8+.4*k
                            f.box(u-.022,u+.022,.27,.34,2.69,3.79,'metal',stone)
                    if i==0:
                        f.box(l,r,-1.62,.15,3.01,3.26,'metal',IRON)
                else:
                    opening(f,lod,l,r,-1.2,.96,x,1.83,.21,.83,brick,IRON,5,1)
                    panel(f,l,r,.96,1.17,'stone',stone)
                    opening(f,lod,l,r,1.17,4.71,x,2.16,1.88,4.08,brick,stone,2,2,shade=j)
                opening(f,lod,l,r,4.71,7.58,x,2.07,5.21,7.03,brick,stone,2,2,shade=j+1)
                if not lod:
                    for z,t in ([(5.23,7.02)] if entry else [(1.9,4.07),(5.23,7.02)]):
                        f.box(x-.055,x+.055,.015,.1,z,t,'wood',stone)
                        for k in (-1,1):
                            u=x+k*.51
                            f.box(u-.014,u+.014,.059,.12,z,t,'metal',stone)
                        for v in (z+.4,t-.4):
                            f.box(x-1,x+1,.04,.084,v-.012,v+.012,'metal',stone)
                    for z in ([7.03] if entry else [4.08,7.03]):
                        f.box(x-1.14,x+1.14,.012,.14,z-.1,z+.02,'stone',stone)
                        f.box(x-.12,x+.12,.006,.15,z-.17,z+.01,'stone',PALE)
            if i==1:
                f.box(L/2-2,L/2+2,.048,.13,8.14,8.85,'stone',PALE)
                sign(f,'GAZETTE',L/2,.044,8.28,.39,depth=.025,color=IRON,lod=lod)
        wall(M,a,R[(i+1)%4],side)
    M.box(-5.24,-4.49,-3.56,-2.73,8.05,12.68,*brick)
    M.box(-5.32,-4.41,-3.64,-2.65,12.68,12.86,'stone',stone)
    for x,y in [(-9,2),(-5,-2),(8,.3)]:
        plant(M,lod,x,y,h(x),1.1,1.17,.64)
    m.add(M,yaw=radians(-36))
