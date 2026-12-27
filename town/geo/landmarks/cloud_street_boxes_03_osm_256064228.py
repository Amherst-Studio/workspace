"""Progression Brewing Company
MEASURED 2024 pitched span above sloping wedge, ridge 13.1.
FOUND Painted brick and round sign https://progressionbrewing.com/
https://hosting.tighebond.com/northamptonma_public/
INFERRED Entry near north tip and solar grids from MassGIS.
MADE UP service details, hidden sides and exact divisions.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_street_boxes_03_osm_113468768 import (wall, panel, opening, plant, rotate,
    IRON, PALE, Mesh, radians, sin, cos, pi)
from letters import sign

NAME = 'cloud_street_boxes_03_osm_256064228'
IDS = ['osm-256064228']


def build(b,lod,m,pieces):
    R=rotate(b,46)
    M=Mesh()
    brick=('brick','#b1aca5')
    def deck(x,y):
        return 8.52-.027*x+.014*y
    M.poly([(x,y,deck(x,y)) for x,y in R],'roof_membrane','#494947')
    for i,a in enumerate(R):
        c=R[(i+1)%8]
        def side(f,L):
            count=[6,0,2,0,3,6,4,1][i]
            if not count:
                panel(f,0,L,-1.2,7.69,*brick)
            for j in range(count):
                l,r=L*j/count,L*(j+1)/count
                x=(l+r)/2
                if i==0 and j==4:
                    opening(f,lod,l,r,-1.2,4.05,x,3.45,.12,3.45,brick,IRON,4,4)
                    for u in (l+.27,r-.27):
                        f.box(u-.11,u+.11,.012,.16,.14,3.42,"metal",IRON)
                    for k in range(6):
                        f.box(l+.32,r-.32,.028,.09,.22+k*.27,.45+k*.27,"metal_panel","#474648")
                    f.box(l+.08,r-.08,-.84,.05,3.54,3.73,'metal',IRON)
                elif (i==0 and j==1) or (i==5 and j==2):
                    opening(f,lod,l,r,-1.2,4.05,x,1.96,.12,2.87,brick,IRON,2,1,door=True)
                    for u in (x-.9,x+.9):
                        f.box(u-.055,u+.055,.018,.24,.18,2.85,"metal",IRON)
                    f.box(x-.96,x+.96,.012,.18,2.74,2.87,"metal",IRON)
                elif i==0 and j==2:
                    panel(f,l,r,-1.2,4.05,*brick,.14)
                    for u in [l,r]:
                        f.poly([(u,0,-1.2),(u,.14,-1.2),(u,.14,4.05),(u,0,4.05)][::1 if u==l else -1],*brick)
                    f.box(l,r,.005,.15,4.01,4.05,'metal',IRON)
                    f.tube((x,.13,2.31),(x,.061,2.31),1.56,n=36,slot='paint',color='#d5d6d6')
                    sign(f,'PROGRESSION',x,.06,2.24,.253,depth=.024,color=IRON,lod=lod)
                    sign(f,'BREWING COMPANY',x,.06,1.83,.162,depth=.024,color=IRON,lod=lod)
                    for u in [x-1.04,x+1.04]:
                        f.box(u-.11,u+.11,.02,.145,3.79,3.96,'metal',IRON)
                        f.box(u-.08,u+.08,.03,.11,3.73,3.79,'lit_glass','#ffdf94')
                elif j%2 or i==0:
                    opening(f,lod,l,r,-1.2,4.05,x,1.17,.8,2.96,brick,IRON,1,2,shade=j)
                else:
                    panel(f,l,r,-1.2,4.05,*brick)
                opening(f,lod,l,r,4.05,7.69,x,2.31 if i==0 and j==4 else 1.06,4.86,6.98,brick,IRON,2,2,shade=j+1)
            h,k=deck(*a),deck(*c)
            f.poly([(0,0,7.69),(L,0,7.69),(L,0,k+.17),(0,0,h+.17)],*brick)
            f.poly([(0,0,h+.17),(L,0,k+.17),(L,0,k+.29),(0,0,h+.29)],'metal',IRON)
        wall(M,a,c,side)

    # The high roof is parallel to the adjoining southwest wall.
    # Its slopes terminate on the wedge at the east valley.
    def end(x,j):
        a,c=R[j:j+2]
        return a[1]+(c[1]-a[1])*(x-a[0])/(c[0]-a[0])
    def pitched(x):
        return min(13.12,13.36-.73*abs(x+9.27))
    X=[-13.209,-9.6,-8.94,-3.36]
    for a,c in zip(X,X[1:]):
        for j in (2,4):
            pts=[(x,end(x,j),z) for x,z in [(a,min(pitched(a),deck(a,end(a,j))+.29)),(c,min(pitched(c),deck(c,end(c,j))+.29)),(c,pitched(c)),(a,pitched(a))]]
            M.poly(pts if j==4 else pts[::-1],*brick)
        M.poly([(x,end(x,j),pitched(x)) for x,j in [(a,4),(c,4),(c,2),(a,2)]],'roof_seam','#414447')
    for x,sgn in [(X[0],-1),(X[-1],1)]:
        M.poly([(x,end(x,j),z) for j,z in [(4,deck(x,end(x,4))-.04),(2,deck(x,end(x,2))-.04),(2,pitched(x)),(4,pitched(x))]][::sgn],*brick)
    def solar(x,y,z):
        return x,y,z+.07
    for j in range(12):
        y=-17.86+1.82*j
        for a,c in [(-12.91,-9.87),(-8.8,-3.59)]:
            M.poly([solar(u,v,pitched(u)) for u,v in [(a,y),(c,y),(c,y+1.74),(a,y+1.74)]],'metal_panel','#262f39')
    for i in range(12):
        x=2+i*1.55
        for j in range(8):
            y=-5+j*1.52
            if y < x-13.55 or y+1.5 > 6.7+.18*x or (x<5 and y<0):
                continue
            M.poly([solar(u,v,deck(u,v)) for u,v in [(x,y),(x+1.5,y),(x+1.5,y+1.44),(x,y+1.44)]],'metal_panel','#283343')
    for x,y,h in [(0,-9,1.1),(1,-4,1.72),(-.9,-5,1),(-1,1,.65)]:
        plant(M,lod,x,y,deck(x,y),1.2,1.28,h)
    m.add(M,yaw=radians(46))
