"""Pearl Street hall
MEASURED 2024 shallow barrel crest 10.77 and north apron near 9.25.
FOUND Red brick, stone bands, glass blocks and deep green marquee.
https://hosting.tighebond.com/northamptonma_public/
INFERRED East entrance on edge 3, bay spacing.
MADE UP service details, hidden sides and exact divisions.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_street_boxes_03_osm_113468768 import (wall, panel, opening, plant, rotate,
    IRON, PALE, Mesh, radians, sin, cos, pi)
from letters import sign

NAME = 'cloud_street_boxes_03_osm_55673454'
IDS = ['osm-55673454']


def build(b,lod,m,pieces):
    R=rotate(b,-42)
    M=Mesh()
    brick=('brick','#ad6243')
    stone='#d9c3a2'
    M.poly([(*p,9.28) for p in R],'roof_membrane','#dddcd4')
    # The wide span rises gently across the hall, with low flat side strips.
    profile=[(-8,9.26),(-8,9.65)]
    profile.extend((x,10.77-.0083*(x-3.6)**2) for x in range(-7,16,2))
    profile.extend([(15.3,9.61),(15.3,9.26)])
    roof=Mesh()
    roof.extrude(profile,-9.12,8.64,'roof_membrane','#e0ded4')
    M.add(roof,(0,-1.42,0),-pi/2)
    for i,a in enumerate(R):
        def side(f,L):
            count=[8,5,3,5,1,1,2,2][i]
            f.box(.08,L-.08,.02,.24,9.27,9.88,'stone',stone)
            panel(f,0,L,9.27,9.87,'stone',stone)
            panel(f,0,L,3,3.32,'stone',stone)
            for j in range(count):
                l,r=L*j/count,L*(j+1)/count
                x=(l+r)/2
                if (i==3 and j==2) or (i==0 and j==5):
                    opening(f,lod,l,r,-1.2,3,x,2,.11,2.75,brick,stone,2,1,door=True)
                    if i==3:
                        for u in (x-.92,x+.92):
                            f.box(u-.07,u+.07,.015,.09,.1,2.6,"stone",stone)
                        f.box(x-2.25,x+2.25,-1.89,-.06,2.57,2.62,"metal",IRON)
                        f.box(x-2.35,x+2.35,-1.91,.035,2.63,3.76,'metal_panel','#0c2d22')
                        sign(f,'PEARL STREET',x,-1.92,3.25,.31,depth=.02,lod=lod)
                        sign(f,'NIGHTCLUB',x,-1.92,2.83,.29,depth=.02,lod=lod)
                elif j%2 or i==4:
                    opening(f,lod,l,r,-1.2,3,x,1.28,.85,2.49,brick,stone,6,7,shade=1)
                else:
                    panel(f,l,r,-1.2,3,*brick)
                if i==3 and 0<j<4:
                    opening(f,lod,l,r,3.32,9.36,x,2.39,3.7,8.64,('stone',stone),IRON,5,9,shade=j)
                    f.box(x-1.14,x+1.14,.02,.1,3.86,4.52,'metal_panel','#36504c')
                else:
                    opening(f,lod,l,r,3.32,9.36,x,1.54,4.55,7.39,brick,stone,3,4,shade=j)
        wall(M,a,R[(i+1)%len(R)],side)
    # Package units in two pairs and two smaller boxes on the south end.
    for x,y,w,d,top in [(-3.55,6.15,2.1,3.2,11.86),(-4,-4.4,2,3,11.93),
                        (12.6,4.95,2.2,3.1,11.82),(13.1,-4.1,2,2.8,11.74),
                        (10.4,-9.3,1.4,1.4,11.84),(12.7,-9.39,1.6,1.72,11.4)]:
        plant(M,lod,x,y,9.55,w,d,top-9.61)
    m.add(M,yaw=radians(-42))
