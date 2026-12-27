"""Triangle Street retail strip.

Measured in the edge 3 frame: clipped shell, lower street and drive covers,
roof plant clusters. Town card: market, pizza and divided pale shop bays.
Inferred storefront widths, pavement behind the drip line and fan housings.
Invented service fittings on unseen walls. No placement adjustment.
"""
import math
import numpy as np
from letters import sign
from mesh import Mesh

NAME = "Triangle Street shops"
IDS = ["toa-10185"]
BRICK = "#844e40"
DARK = "#393236"
RED = "#a13730"
PALE = "#e0dacc"
ROOF = "#dedcd3"


def build(b, lod, m, pieces):
    r = np.array(b["ring"])
    u = r[4] - r[3]
    yaw = math.atan2(u[1], u[0])
    wall = Mesh()
    box = wall.box
    # Roof returns rise at 3.6 m behind the street edge.
    plan = [(-4.70, 3.61), (31.79, 3.61), (31.82, 24.31),
            (.59, 24.31), (-4.70, 20.77)]
    for low, high, slot, color in [(-1.2, 4.42, "brick", BRICK),
                                   (4.42, 4.57, "roof_membrane", ROOF)]:
        wall.poly([(x, y, high) for x, y in plan], slot, color)
        for (x, y), (a, c) in zip(plan, plan[1:] + plan[:1]):
            wall.poly([(x,y,low), (a,c,low), (a,c,high), (x,y,high)], slot, color)
    for (x,y), (a,c) in zip(plan, plan[1:] + plan[:1]):
        cap = Mesh()
        cap.box(0, math.hypot(a-x,c-y), -.035,.18,4.55,4.73,"metal",DARK)
        m_origin = (x,y,0)
        wall.add(cap, m_origin, math.atan2(c-y,a-x))

    for left, right in [(-4.69,0), (27.12,31.78)]:
        box(left,right,1.57,3.62,-1.2,3.23,"brick",BRICK)
        box(left-.03,right+.03,1.53,3.61,3.23,3.31,"metal",DARK)
    box(0,27.12,0,3.65,3.02,3.27,"metal_panel",DARK)
    box(-.06,27.18,-.065,.05,2.95,3.18,"metal",RED)
    box(.12,27,.68,.86,3.26,4.34,"metal_panel","#51454a")
    box(.08,27.04,.62,.92,4.34,4.41,"metal",DARK)
    for x in (.22, 8.9, 17.8, 26.83):
        box(x,x+.1,.84,3.64,3.41,3.53,"metal",DARK)
    if not lod:
        for x in np.arange(.2,27,.125):
            box(x,x+.023,.655,.69,3.28,4.34,"metal","#473e41")
    # The two returns and three unequal shop bays share a recessed arcade.
    for a,c in [(0,1.1),(9.05,9.46),(17.72,18.28),(21.8,22.42),(26,27.12)]:
        box(a,c,2.89,3.63,-1.2,3.06,"brick",BRICK)
    # Interpolate the supplied A/B stations at the outer walk toe (0.30 m).
    A = [-12,-11,-12,-14,-16,-14,-12,-11,-13,-12,-9,-10,-13,-14,-11]
    B = [-23,-22,-20,-24,-23,-24,-19,-23,-24,-24,-21,-21,-24,-24,-22]
    stations = np.linspace(0,np.linalg.norm(u),15)
    def toe(x):
        return np.interp(x,stations,.008*np.array(A)+.002*np.array(B))
    for a,c in zip(stations,stations[1:]):
        p = [(a,-.30,toe(a)),(c,-.30,toe(c)),(c,3.58,.035),(a,3.58,.035)]
        wall.poly(p[:3],"concrete","#b9ad99")
        wall.poly([p[0],p[2],p[3]],"concrete","#b9ad99")
    for x in (0,27.126):
        face = [(x,-.3,-.6),(x,3.58,-.6),(x,3.58,.035),(x,-.3,toe(x))]
        wall.poly(face if x else face[::-1],"concrete","#aaa293")

    def shop(a,c,n,frame,door=False,transom=False):
        bottom = .05 if door else .59
        box(a+.006,c-.006,3.34,3.63,-1.15,bottom,"block","#695948")
        box(a,c,3.39,3.54,bottom-.015,3.03,"glass","#354247" if frame!=RED else "#422f32")
        for x in np.linspace(a,c,n+1):
            if not door and x in (2.42,10.72,23.62,24.8):
                continue
            box(x-.036,x+.036,3.23,3.44,bottom-.026,3.02,"metal",frame)
        for h in [bottom,2.39 if door or transom else 2.9]:
            box(a,c,3.22,3.42,h+.012,h+.092,"metal",frame)
        if transom and not lod:
            for x in np.linspace(a,c,2*n+1)[1::2]:
                box(x-.02,x+.02,3.29,3.42,2.47,3,"metal",frame)
        if door:
            box(a,c,3.06,3.5,.028,.059,"metal",PALE)
            if not lod:
                box(a,c,3.21,3.32,.13,.32,"metal",frame)
                box(c-.19,c-.15,3.1,3.27,.89,1.34,"metal",PALE)
                box(a+.06,a+.34,3.14,3.28,2.26,2.35,"metal",DARK)
        else:
            box(a,c,3.12,3.49,bottom-.07,bottom+.01,"stone","#988576")
    shop(1.1,2.42,1,DARK,True)
    shop(2.42,9.05,6,DARK)
    shop(9.46,10.72,1,RED,True)
    shop(10.72,17.72,4,RED)
    shop(18.28,21.8,3,PALE,transom=True)
    shop(22.42,23.62,1,PALE,transom=True)
    shop(23.62,24.8,1,PALE,True,True)
    shop(24.8,26,1,PALE,transom=True)
    for x,w,z,h,text in [(4.65,4.2,3.39,.78,"MARKET"),(13.27,6.1,3.31,1.01,"PRIMO TOO")]:
        box(x-w/2,x+w/2,.46,.69,z,z+h,"paint","#efca90" if x>8 else PALE)
        sign(wall,text,x,.44,z+.28,.49,depth=.045,color="#bb2924",lod=lod)
    sign(wall,"PIZZERIA",13.27,.44,3.36,.2,depth=.04,color="#24583c",lod=lod)

    # Keep the drive aisle clear below the small end canopy.
    box(31.76,37.16,9.75,13.76,2.71,2.96,"metal_panel",ROOF)
    for y in (10,13.38):
        box(31.72,36.95,y,y+.12,2.56,2.73,"metal",DARK)
    # Roof equipment clustered at the high returns, with a separate curb.
    for x,y,w,d,h in [(-2.6,13.7,2.2,2.8,6.17),(1.8,20.9,1.2,1.2,5.61),
                      (7.8,14.7,1.7,1.8,5.77),(11.9,14.1,2.1,3,6.24),
                      (13.1,18.9,1.3,1.5,5.5),(20,12.5,1.8,2,5.87),
                      (28.9,14,2.1,2.8,6.19),(14.8,9,.85,.85,5.2),(23.5,8,.8,.8,5.12)]:
        box(x-w/2,x+w/2,y-d/2,y+d/2,4.56,h,"metal_panel","#aaa9a0")
        if not lod:
            box(x-w/2-.07,x+w/2+.07,y-d/2-.07,y+d/2+.07,4.57,4.77,"metal",DARK)
            wall.lathe([(w*.3,h),(w*.3,h+.07),(0,h+.07)],12,(x,y),"metal","#49494a")
            for z in np.arange(4.89,h-.08,.11):
                box(x-w*.39,x+w*.39,y+d/2-.01,y+d/2+.05,z,z+.045,"metal",DARK)
    if not lod:
        for x in (1.6,15.4,30.72):
            box(x,x+.12,24.29,24.5,-.34,4.6,"metal","#6e6059")
        for x in (3.4,20.7):
            box(x,x+1.15,24.28,24.45,1.75,2.57,"metal",DARK)
            for z in np.arange(1.8,2.56,.08):
                box(x,x+1.15,24.44,24.51,z,z+.03,"metal","#978779")
    m.add(wall, (*r[3],0), yaw)
