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
BRICK = "#b5795a"
DARK = "#393236"
RED = "#d33f33"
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
        wall.add(cap, (x,y,0), math.atan2(c-y,a-x))

    for left, right in [(-4.69,0), (27.12,31.78)]:
        box(left,right,1.57,3.62,-1.2,3.23,"brick",BRICK)
        box(left-.03,right+.03,1.53,3.61,3.23,3.31,"metal",DARK)
    box(0,27.12,0,3.65,3.02,3.27,"metal_panel",DARK)
    box(-.06,27.18,-.065,.05,2.95,3.18,"metal","#fb6955")
    box(.12,27,.68,.86,3.26,4.34,"metal_panel","#78675c")
    box(.08,27.04,.62,.92,4.34,4.41,"metal",DARK)
    for x in (.22, 8.9, 17.8, 26.83):
        box(x,x+.1,.84,3.64,3.41,3.53,"metal",DARK)
    if not lod:
        for x in np.arange(.2,27,.125):
            box(x,x+.023,.655,.69,3.28,4.34,"metal","#675950")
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
        box(a,c,3.39,3.54,bottom-.015,3.03,"glass","#495860" if frame!=RED else "#654745")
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
            wall.extrude([(3.06,-.14),(3.5,-.14),(3.5,.062),(3.34,.053),
                          (3.06,.004)], a,c,"metal",PALE)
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
        sign(wall,text,x,.44,z+.34,.57,depth=.045,color="#bb2924",lod=lod)
    box(11.69,14.85,.39,.47,3.32,3.64,"paint","#ffe1b0")
    sign(wall,"PIZZERIA",13.27,.37,3.35,.25,depth=.04,color="#24583c",lod=lod)

    if not lod:
        # Warm end panels and plain lettering, no reproduction of the artwork.
        for x in (10.26,15.46):
            box(x,x+.79,.406,.47,3.35,4.28,"paint","#ca6432")
            for j in range(3):
                box(x+.08,x+.71,.38,.42,3.45+j*.28,3.53+j*.28,"paint","#edaa53")
        # Pendant highlights above the counter, round lower glass decals.
        for x,z in [(11.24,1.92),(12.5,1.86),(14.9,1.93),(16.5,1.97)]:
            wall.tube((x,3.34,z),(x,3.34,2.86),.012,slot="metal",color=DARK)
            wall.tube((x,3.34,z-.09),(x,3.34,z+.04),.14,.055,slot="lit_glass",color="#ffcc78")
        for x,z,radius in [(14.71,.99,.31),(16.37,1.08,.37),(16.99,.86,.2)]:
            for y,k,color in [(3.36,1,"#efdfb0"),(3.34,.80,"#bf673a"),(3.32,.65,"#efb565")]:
                wall.tube((x,y,z),(x,y-.014,z),radius*k,n=18,slot="paint",color=color)
            for dx,dz in [(-.3,.25),(.25,.2),(0,-.31)]:
                wall.tube((x+dx*radius,3.3,z+dz*radius),(x+dx*radius,3.29,z+dz*radius),
                          radius*.13,n=8,slot="paint",color="#b33d29")
        for x in (3.06,6.25):
            box(x-.39,x+.39,3.33,3.41,1.44,1.92,"paint","#252333")
            for z in (1.48,1.84):
                box(x-.34,x+.34,3.28,3.35,z,z+.032,"lit_glass","#5394c4")
            sign(wall,"OPEN",x,3.26,1.57,.17,depth=.022,slot="lit_glass",color="#ff513e")
        for x in (2.6,5.94,7.2,11.1,12.95,15.91):
            box(x,x+.07,3.372,3.40,.73,2.81,"glass","#657275")
    # Low masonry beds seen outside the arcade. Leave a clear line at each door.
    for a,c,shift in [(-1.4,.5,.12),(4.1,7.3,0),(12.4,15.2,-.18),(19,22.2,.06)]:
        box(a,c,-1.48+shift,-.48+shift,-.68,.24,"block","#837763")
        box(a-.04,c+.04,-1.52+shift,-.44+shift,.24,.31,"stone","#c4af95")
        box(a+.09,c-.09,-1.38+shift,-.58+shift,.31,.35,"stone","#564638")
        if not lod:
            for x in np.arange(a+.17,c-.13,.36):
                box(x,x+.018,-1.5+shift,-1.47+shift,-.2,.23,"concrete","#ada18b")
            for j,x in enumerate(np.arange(a+.28,c-.19,.37)):
                y = -.97+shift+.13*math.sin(j*2)
                h = .50+.08*math.cos(j*1.5)
                wall.tube((x,y,.33),(x,y,h),.21,.13,7,"paint","#495934")
                for dx in (-.08,.07):
                    wall.tube((x+dx,y,h-.04),(x+dx,y,h+.07),.09,.06,6,
                              "paint",("#ece0cd","#ad5770","#e6b3ba")[j%3])
    if not lod:
        # Divided entry lights, sill flashing and canopy lighting.
        for x in (2.05,5.8,10.1,14.8,19.3,24.25):
            box(x-.39,x+.39,1.85,2.1,2.93,3.04,"metal",DARK)
            box(x-.35,x+.35,1.88,2.07,2.89,2.94,"lit_glass","#fff2cc")
        for x in (1.1,9.46,23.62):
            box(x+.08,x+.18,3.13,3.28,1.22,1.46,"metal","#a19784")
        for x in (18.38,19.55,20.72):
            for dx in np.arange(.04,1.02,.12):
                box(x+dx,x+dx+.052,3.345,3.37,.69,2.37,"paint","#9d9384")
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
            box(x-.11,x+.23,24.27,24.58,4.12,4.57,"metal",DARK)
            for z in (.32,2.18,3.97):
                box(x-.04,x+.16,24.3,24.55,z,z+.05,"metal",DARK)
            box(x,x+.12,24.29,24.5,-.34,4.6,"metal","#6e6059")
        for x in (3.4,20.7):
            box(x,x+1.15,24.28,24.45,1.75,2.57,"metal",DARK)
            for z in np.arange(1.8,2.56,.08):
                box(x,x+1.15,24.44,24.51,z,z+.03,"metal","#978779")
        for x in (5.4,6.3,7.2):
            box(x,x+.54,24.26,24.54,.69,1.42,"metal","#8d8b84")
            box(x+.19,x+.35,24.52,24.62,1.06,1.24,"glass",DARK)
            box(x+.12,x+.18,24.36,24.46,-.48,.74,"metal","#878481")
        for y in (5.6,18.7):
            box(-4.87,-4.68,y,y+.15,-.48,4.59,"metal","#756255")
    m.add(wall, (*r[3],0), yaw)
