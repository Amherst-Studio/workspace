"""Historic Hampshire County courthouse
MEASURED 2024 scan, main ridge 19.8, tower peak 32.94.
FOUND Coursed stone, brown arches, orange pyramid, corner pinnacles.
https://hosting.tighebond.com/northamptonma_public/
INFERRED Hips on transverse end roofs, slate.
MADE UP service details, hidden sides and exact divisions.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_street_boxes_03_osm_113468768 import (wall, panel, opening, plant, rotate,
    IRON, PALE, Mesh, radians, sin, cos, pi)
from letters import sign

NAME = 'cloud_street_boxes_03_ma_106807_897184'
IDS = ['ma-106807_897184']


def build(b,lod,m,pieces):
    R=rotate(b,-38)
    M=Mesh()
    grey=('stone','#969b9b')
    band=('stone','#834b33')
    slate=('roof_slate','#666b68')
    clay=('roof_slate','#cf7446')

    def hip(x0,x1,y0,y1,eave,p,q,material):
        # Ridge endpoints p and q run south to north or west to east.
        corners=[(x0,y0,eave),(x1,y0,eave),(x1,y1,eave),(x0,y1,eave)]
        ends=[q,q,p,p] if p[0]!=q[0] else [p,q,q,p]
        for k,a in enumerate(corners):
            c=corners[(k+1)%4]
            s,t=ends[k],ends[k-1]
            M.poly([a,c,s]+([t] if s!=t else []),*material)
            M.poly([(*a[:2],eave-.18),(*c[:2],eave-.18),c,a],*band)
        M.poly([(*a[:2],eave-.18) for a in corners[::-1]],*band)

    body=R[:10]+R[12:]
    M.poly([(*a,14.62) for a in body],*slate)
    for i,a in enumerate(body):
        def side(f,L):
            count=max(1,round(L/4.1))
            if i==9:
                return
            if L<3.4:
                panel(f,0,L,-1.2,14.72,*grey)
                return
            for z,h in [(-1.2,2.5),(2.5,2.78),(7.72,8.16),(12.84,13.25),(13.25,14.72)]:
                panel(f,0,L,z,h,*(grey if h==2.5 or h>14 else band))
            for j in range(count):
                l,r=L*j/count,L*(j+1)/count
                x=(l+r)/2
                for k,(z,h) in enumerate([(2.78,7.72),(8.16,12.84)]):
                    foot=z+.8
                    opening(f,lod,l,r,z,h,x,1.93,foot,h-1.61,grey,band[1],2,3,True,False,shade=j+k)
        wall(M,a,body[(i+1)%len(body)],side)
    hip(-12,13.5,-8.83,8.97,14.72,(-11.45,-.43,19.79),(12.87,-.43,19.79),slate)
    hip(-14.56,-7.77,-10.8,11.49,14.73,(-11.18,-7,19.71),(-11.18,6.8,19.71),slate)
    hip(9.68,16.47,-11.94,11.29,14.75,(13.08,-7.7,19.69),(13.08,6.4,19.69),slate)
    M.box(-15.12,-12.4,-3.28,-1.1,15.1,21.27,*band)
    M.box(-15.2,-12.3,-3.38,-1,21.27,21.41,*grey)

    # The stone tower rises behind a much lower three-arch porch.
    tower=[(9.48,-4.8),(16.88,-4.78),(16.88,3.24),(9.48,3.32)]
    for i,a in enumerate(tower):
        def towerwall(f,L):
            if i==1:
                opening(f,lod,0,L,8.08,20.38,L/2,3.37,8.5,15.8,grey,band[1],3,5,True)
            else:
                panel(f,0,L,14.39,20.38,*grey)
            panel(f,0,L,20.38,20.8,*band)
            for j in range(5):
                opening(f,lod,L*j/5,L*(j+1)/5,20.8,23.98,L*(j+.5)/5,.73,21.11,23.36,band,IRON,1,1,False,False,False)
        wall(M,a,tower[(i+1)%4],towerwall)
    hip(9.05,17.31,-4.95,3.38,23.98,(13.13,-.77,32.18),(13.13,-.77,32.18),clay)
    M.tube((13.13,-.77,31.76),(13.13,-.77,32.94),.11,.05,8,'metal',IRON)
    for x,y in tower:
        x=min(15.78,x)
        y=min(3.25,max(-4.38,y))
        M.box(x-.24,x+.24,y-.24,y+.24,20,24.6,*grey)
        M.lathe([(.53,24.59),(.53,24.8),(.07,26.55),(.01,26.98)],4,(x,y),'roof_slate',clay[1],False)
    # Return the tower into the facade above the projecting arcade.
    for a,c in [(R[9],(16.88,-4.78)),((16.88,3.24),R[12])]:
        wall(M,a,c,lambda f,L: panel(f,0,L,8.08,14.75,*grey))
    porch=R[9:13]
    M.poly([(*p,8.1) for p in porch],'roof_membrane','#776457')
    for i in range(3):
        def arcade(f,L):
            count=3 if i==1 else 1
            for j in range(count):
                x=L*(j+.5)/count
                entry=i==1 and j==1
                opening(f,lod,L*j/count,L*(j+1)/count,-1.2,7.65,x,2.17,.12 if entry else 2.27,5.41,grey,band[1],2,4,True,entry,shade=2)
                if not lod:
                    # Brownstone archivolt and impost blocks inside the reveal.
                    for k in range(14):
                        t,u=k*pi/14,(k+1)*pi/14
                        f.poly([(x+r*cos(v),.012,5.41+r*sin(v)) for r,v in
                                [(1.085,t),(1.085,u),(.88,u),(.88,t)]],*band)
                    for u in (x-.98,x+.98):
                        f.box(u-.10,u+.10,.022,.165,2.16,5.38,*band)
                        f.box(u-.123,u+.123,.009,.172,5.18,5.39,*band)
            panel(f,0,L,7.65,8.1,*band)
        wall(M,porch[i],porch[i+1],arcade)
    # Two small roof lights with steep caps flank the tower.
    for y in (-8.66,8.08):
        M.box(12.64,15.91,y-1,y+1,14.6,17.54,*grey)
        M.box(15.91,15.99,y-.64,y+.64,15.57,17.4,'glass','#273738')
        M.box(15.99,16.04,y-.04,y+.04,15.57,17.4,*band)
        apex=(14.53,y,19.06)
        hip(12.56,16.12,y-1.1,y+1.1,17.66,apex,apex,slate)
    m.add(M,yaw=radians(-38))
