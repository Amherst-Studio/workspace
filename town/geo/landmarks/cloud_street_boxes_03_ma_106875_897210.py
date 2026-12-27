"""Art Deco bank
MEASURED 2024 roof 10.07, raised skylight and parapet.
FOUND Carved pale stone, navy awnings and prominent arch. Bank identification https://www.openstreetmap.org/node/1630894817
https://hosting.tighebond.com/northamptonma_public/
INFERRED Chase sign treatment and secondary entrance.
MADE UP service details, hidden sides and exact divisions.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_street_boxes_03_osm_113468768 import (wall, panel, opening, plant, rotate,
    IRON, PALE, Mesh, radians, sin, cos, pi)
from letters import sign

NAME = 'cloud_street_boxes_03_ma_106875_897210'
IDS = ['ma-106875_897210']


def build(b,lod,m,pieces):
    R=rotate(b,-49.3)
    M=Mesh()
    limestone=('stone','#dad5c8')
    bronze='#39372f'
    M.poly([(*p,10.07) for p in R],'roof_membrane','#eceae1')
    for i,a in enumerate(R):
        def side(f,L):
            front=i==2
            count=5 if front or i==0 else 4
            H=11.32 if front else 10.58
            for j in range(count):
                l,r=L*j/count,L*(j+1)/count
                x=(l+r)/2
                bay=Mesh()
                main=front and j==2
                if main:
                    opening(bay,lod,l,r,-1.2,9.88,x,3.17,.11,7.27,limestone,bronze,2,4,True,True)
                    bay.box(x-1.59,x+1.59,.04,.11,3.64,4.57,*limestone)
                    bay.box(x-1.58,x+1.58,.045,.12,4.64,4.94,'stone',PALE)
                    sign(bay,'CHASE',x,.035,3.87,.46,depth=.025,color='#182d48',lod=lod)
                    if not lod:
                        for u in (x-1.43,x+1.43):
                            bay.box(u-.12,u+.12,.035,.24,.12,3.52,'metal',bronze)
                            bay.box(u-.07,u+.07,.015,.15,2.53,3.14,'lit_glass','#f4dfae')
                        for k in range(9):
                            u=x-1.21+k*.3
                            bay.box(u-.012,u+.012,.14,.19,2.42,3.55,'metal',bronze)
                else:
                    staff=i==0 and j==3
                    opening(bay,lod,l,r,-1.2,5.05,x,1.67,.12 if staff else 1.14,3.47,limestone,bronze,2,2,front,staff,shade=j)
                    opening(bay,lod,l,r,5.05,9.88,x,1.67,5.9,8.28,limestone,bronze,3,1,shade=j+2)
                    if front:
                        if not lod:
                            for u in (x-.99,x+.99):
                                bay.box(u-.07,u+.07,-.08,.14,1.13,4.69,"stone",PALE)
                            bay.box(x-1.07,x+1.07,-.09,.1,4.63,4.76,"stone","#c2baab")
                            bay.box(x-.16,x+.16,-.12,.105,4.53,4.84,"stone",PALE)
                        # Ribbed quarter dome awnings over the four side lights.
                        for k in range(12):
                            def dome(u,v):
                                t=u*pi/12
                                return x+.87*cos(t)*cos(v),-.83*sin(t)*cos(v),3.35+.86*sin(v)
                            for t in range(5):
                                s=t*pi/10
                                bay.poly([dome(k+1,s),dome(k,s),dome(k,s+pi/10)]+([dome(k+1,s+pi/10)] if t<4 else []),'paint','#021334')
                        bay.box(x-.88,x+.88,-.78,.1,3.18,3.35,'paint','#21344d')
                f.add(bay,(0,.145,0))
                for u in (l+.14,r-.14):
                    f.box(u-.14,u+.14,.011,.21,-1.2,9.86,*limestone,skip='du')
                    if not lod:
                        for shift in (-.08,0,.08):
                            f.box(u+shift-.022,u+shift+.022,.003,.055,1.1,8.99,'stone','#bcb8ae',skip='du')
            f.box(.21,L-.21,.042,.225,9.24,9.88,*limestone)
            panel(f,0,L,9.88,H,*limestone)
            f.box(.16,L-.16,.02,.31,10.02,H+.04,'stone',PALE)
            f.box(.05,L-.05,-.18,.04,H-.21,H-.06,*limestone)
            if front:
                f.box(L/2-3.1,L/2+3.1,.015,.42,H,H+.59,*limestone)
                for j in range(15):
                    x=L/2-2.8+j*.4
                    f.box(x-.13,x+.13,.005,.12,H+.14,H+.44,'stone','#b3aa99')
            # Bevel the inner ends of the pilasters at the two acute corners.
            f.v=[(max(.08*y,min(L-.08*y,x)),y,z) for x,y,z in f.v]
        wall(M,a,R[(i+1)%4],side)
    # Shallow hipped lantern over the banking floor.
    P=[(-2.15,-3.51),(2.17,-3.51),(2.17,1.35),(-2.15,1.35)]
    for j,a in enumerate(P):
        c=P[(j+1)%4]
        M.poly([(*a,10.06),(*c,10.06),(*c,10.61),(*a,10.61)],'metal',bronze)
        M.poly([(*a,10.61),(*c,10.61),(0,-1.07,11.97)],'glass','#7c8680')
        M.tube((*a,10.61),(0,-1.07,11.97),.057,n=6,slot='metal',color=bronze)
    for x,y in [(-8,3.23),(-1.2,5.1),(1,5.1)]:
        plant(M,lod,x,y,10.07,1.62,1.7,1.47)
    M.box(-4.07,-2.85,7.12,8.19,10,15.59,'brick','#854e39')
    M.box(-4.14,-2.78,7.05,8.26,15.59,15.78,*limestone)
    m.add(M,yaw=radians(-49.3))
