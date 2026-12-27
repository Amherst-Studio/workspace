"""Former United States Post Office
MEASURED 2024 membrane 8.74, parapets 9.25, raised plant to 10.4.
FOUND Arched lights, red brick and four fluted columns.
https://hosting.tighebond.com/northamptonma_public/
INFERRED Main Street portico recess and entry depth.
MADE UP service details, hidden sides and exact divisions.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_street_boxes_03_osm_113468768 import (wall, panel, opening, plant, rotate,
    IRON, PALE, Mesh, radians, sin, cos, pi)
from letters import sign

NAME = 'cloud_street_boxes_03_ma_106929_897095'
IDS = ['ma-106929_897095']


def build(b,lod,m,pieces):
    R=rotate(b,-41)
    M=Mesh()
    brick=('brick','#bb6d52')
    stone='#ded1b9'
    M.poly([(*p,8.74) for p in R],'roof_membrane','#535354')
    for i,a in enumerate(R):
        def side(f,L):
            front=i==0
            count=[7,7,7,6][i]
            panel(f,0,L,7.86,9.28,'stone',stone,.08 if front else 0)
            f.box(.16,L-.16,.10,1.57 if i in (0,1) else .32,8.73,9.43+i*.007,'stone',stone,skip='d')
            f.box(.05,L-.05,-.24,.12,8.82,9.04,'stone',PALE)
            if not lod:
                for k in range(int(L/.41)):
                    u=.22+k*.41
                    f.box(u-.09,u+.09,-.17,.04,8.6,8.81,'stone',stone)
            for j in range(count):
                l,r=L*j/count,L*(j+1)/count
                x=(l+r)/2
                inner=front and 0<j<6
                bay=Mesh()
                if i in (0,2) and j==3:
                    opening(bay,lod,l,r,-1.2,7.86,x,2.21,.12,5.55,brick,PALE,2,4,True,True)
                    if front:
                        for u in (x-1.27,x+1.27):
                            bay.box(u-.14,u+.14,-.18,.04,.01,4.39,'stone','#ece4df')
                        bay.box(x-1.6,x+1.6,-.29,.03,4.4,4.68,'stone',PALE)
                        bay.box(x-1.11,x+1.11,.04,.12,2.35,3.2,'wood',IRON)
                elif i==2:
                    opening(bay,lod,l,r,-1.2,7.86,x,1.8,1.12,3.15,brick,PALE,3,3,shade=j)
                else:
                    opening(bay,lod,l,r,-1.2,7.86,x,2.04,1.45,5.66,brick,PALE,4,5,True,shade=j)
                f.add(bay,(0,1.18 if inner else 0,0))
            if front:
                l,r=L/7,L*6/7
                f.box(l,r,0,1.19,7.74,7.86,'stone',stone)
                for u in [l,r]:
                    f.poly([(u,0,-1.2),(u,1.18,-1.2),(u,1.18,7.86),(u,0,7.86)][::1 if u==l else -1],*brick)
                for u in [l+.91,l+4.36,r-4.36,r-.91]:
                    f.lathe([(radius,z) for z,radius in [(0,.61),(.24,.61),(.33,.5),(.54,.44),(.65,.51),(.74,.46),(7.11,.36),(7.2,.45),(7.36,.45),(7.52,.56)]],16,(u,.63),'stone',stone)
                    f.box(u-.64,u+.64,.01,1.26,7.52,7.74,'stone',stone)
                    if not lod:
                        for k in range(16):
                            t=k*pi/8
                            f.tube((u+.45*cos(t),.63+.45*sin(t),.76),(u+.35*cos(t),.63+.35*sin(t),7.1),.025,n=5,slot='stone',color='#b8ab94')
                sign(f,'UNITED STATES POST OFFICE',L/2,.06,8.03,.34,depth=.025,color='#766b59',style='serif',lod=lod)
        wall(M,a,R[(i+1)%4],side)
    for x,y in [(-8.6,5.8),(-4.7,6),(-8.6,-1),(-4.6,-1),(-8.5,-10),(-3.8,-7),(1.5,-10),(5.6,-10),(10.7,-10),(10.8,-3),(3.4,-2),(-1.6,3.5),(4.5,5.2),(6.7,5.5),(9.7,5.6)]:
        plant(M,lod,x,y,8.74,2.0,2.7,1.53 if x in (5.6,6.7) else .97)
    m.add(M,yaw=radians(-41))
