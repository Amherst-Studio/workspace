"""Low ranch with clipped garage corners and a braced porch.
MEASURED April 2024, central ridge and east cross gable.
FOUND https://ssl.cdn-redfin.com/photo/52/bigphoto/888/71345888_1_0.jpg
INFERRED deck, landings, rear roof breaks. MADE UP unseen windows and service details.
"""
from math import pi, radians
from mesh import Mesh

NAME = 'cloud_ma_111738_900612'
IDS = ['ma-111738_900612']


def build(b, lod, m, pieces):
    q = Mesh()
    box = q.box
    vinyl, white, blue = '#d4d6d4', '#eeeee8', '#3185bd'
    asphalt, shadow, pane = '#b2b1a5', '#666966', '#344555'
    concrete = '#a69e91'

    def mass(a,c,y,v):
        box(a,c,y,v,-.68,.21,'concrete',concrete)
        box(a,c,y,v,.21,2.88,'clapboard','#e0dad5' if y < -7 else vinyl)

    mass(-10.75,-5.32,-5.78,7.06)
    mass(-5.32,-2.48,-5.78,5.52)
    mass(-2.48,-1.97,-4.03,5.52)
    mass(-1.97,4.61,-4.03,6.71)
    mass(4.61,5.24,-7.64,6.71)
    mass(5.24,10.5,-7.64,5.54)
    q.extrude([(-5.78,2.88),(5.52,2.88),(5.52,3.17),
               (0,5.12),(-5.78,3.08)],-10.75,10.5,'clapboard',vinyl)
    # Main shingle slopes. Rear eaves follow the two jogs.
    for a,c,y in [(-11.04,10.8,-6.15),(-11.04,-5.18,7.32),
                  (-5.18,-2.12,5.89),(-2.12,5.4,6.98),(5.4,10.8,5.86)]:
        z = 5.21-abs(y)*.331
        q.extrude([(0,5.21),(y,z),(y,z-.14),(0,5.07)],a,c,'roof_asphalt',asphalt)
        box(a+.012,c-.012,y-.047,y+.047,z-.19,z-.033,'paint',white)
        if y>0:
            box(a+.025,c-.025,5.46,y-.18,2.84,z-.08,'clapboard',vinyl)
    # East gable running into the south plane.
    wing = Mesh()
    wing.extrude([(4.61,2.83),(10.5,2.83),(10.5,3.07),(7.56,4.09),(4.61,3.07)],
                 5.66,7.64,'clapboard',vinyl)
    for x in (4.27,10.84):
        wing.extrude([(x,3.04),(7.56,4.21),(7.56,4.08),(x,2.91)],
                     2.98,7.96,'roof_asphalt',asphalt)
        wing.extrude([(x,3.025),(7.56,4.195),(7.56,4.02),(x,2.85)],
                     7.95,8.015,'paint',white)
    q.add(wing,yaw=-pi/2)
    # Two separately trimmed overhead openings with chamfered shoulders.
    for x in (-8.71,-4.58):
        box(x-1.43,x+1.43,-5.818,-5.72,.1,2.43,'metal_panel','#c4c8c9')
        box(x-1.49,x+1.49,-5.99,-5.77,2.43,2.53,'paint',white)
        for sign in (-1,1):
            u = x+sign*1.43
            box(u-.065,u+.065,-5.98,-5.76,-.09,2.43,'paint',white)
            pts=[(u,-5.963,2.09),(u,-5.963,2.425),(u-sign*.34,-5.963,2.425)]
            q.poly(pts if sign>0 else pts[::-1],'paint',white)
        if not lod:
            for j in range(5):
                box(x-1.35,x+1.35,-5.833,-5.81,.17+j*.45,.19+j*.45,'paint','#b4b9bc')
            for j in range(4):
                for k in range(5):
                    u,v=x-1.29+.67*j,.24+.45*k
                    box(u,u+.57,-5.824,-5.812,v,v+.27,'metal_panel','#bcc1c4')
    # Southern apron toe at edge 5, profile C, and a recessed porch.
    for a,c,h,k in [(-10.35,-8.5,-.104,-.078),(-8.5,-6.6,-.078,-.067),
                    (-6.6,-4.6,-.067,-.046),(-4.6,-2.97,-.046,-.028)]:
        q.poly([(a,-8.78,h),(c,-8.78,k),(c,-5.79,.11),(a,-5.79,.11)],'concrete',shadow)
    for x,h in [(-10.35,-.104),(-2.97,-.028)]:
        side=[(x,-8.78,h),(x,-8.78,-.34),(x,-5.79,-.34),(x,-5.79,.11)]
        q.poly(side if x>-5 else side[::-1],'concrete',shadow)
    box(-2.48,4.61,-5.89,-4.02,-.49,.396,'concrete',concrete)
    box(2.82,4.28,-6.22,-5.865,-.42,.237,'concrete',concrete)
    box(-2.49,4.62,-5.92,-5.72,2.62,2.93,'wood',white)
    for x in (-2.37,.13,2.63):
        box(x-.075,x+.075,-5.86,-5.71,.38,2.69,'wood',white)
        if not lod:
            box(x-.115,x+.115,-5.89,-5.68,.389,.56,'paint',white)
            for sign in ((1,) if x<0 else (-1,1)):
                q.tube((x,-5.784,2.13),(x+.48*sign,-5.784,2.68),.067,n=4,slot='wood',color=white)
    for z in (.51,1.25,1.42):
        box(-2.4,2.66,-5.834,-5.74,z,z+.066,'wood',white)
    if not lod:
        for j in range(35):
            x=-2.26+j*.14
            box(x,x+.035,-5.81,-5.76,.564,1.26,'wood',white)
    # Wide exterior view shows the leaf east of the final post.
    box(3.01,4.09,-4.11,-4.01,.39,2.53,'paint',white)
    box(3.09,4.01,-4.136,-4.07,.408,2.46,'wood','#58332e')
    box(3.17,3.93,-4.175,-4.13,1.18,2.37,'glass',pane)
    box(2.97,4.13,-4.24,-4.05,.38,.424,'metal',shadow)

    def sash(x,y,w,angle=0,z=1.02,h=1.29,n=2):
        frame=Mesh()
        f=frame.box
        f(-w/2,w/2,-.072,.014,z,z+h,'glass',pane)
        for v in (z,z+h):
            f(-w/2-.093,w/2+.093,-.205,.01,v-.05,v+.05,'paint',white)
        for j in range(n+1):
            u=-w/2+j*w/n
            f(u-.041,u+.041,-.152,0,z+.026,z+h-.026,'paint',white)
        if not lod:
            f(-w/2,w/2,-.112,-.055,z+.58,z+.626,'paint',white)
        q.add(frame,(x,y,0),angle)

    sash(-.36,-4.03,2.94,n=3)
    for x in (-2.15,1.43):
        box(x-.21,x+.21,-4.13,-4.015,.93,2.39,'paint',blue)
        if not lod:
            for j in range(22):
                z=1+j*.061
                box(x-.17,x+.17,-4.156,-4.123,z,z+.024,'paint','#398dc0')
    sash(7.56,-7.64,2.21,n=3)
    for x in (6.14,8.98):
        box(x-.212,x+.212,-7.74,-7.62,.93,2.39,'paint',blue)
        if not lod:
            for j in range(22):
                z=1+j*.061
                box(x-.17,x+.17,-7.766,-7.735,z,z+.024,'paint','#398dc0')
    sash(10.5,-1.33,1.54,pi/2)
    sash(10.5,3.17,1.49,pi/2)
    sash(-10.75,2.8,1.15,-pi/2,1.42,.82)
    sash(-7.92,7.06,1.48,pi,1.23,.92)
    sash(-3.61,5.52,1.19,pi)
    sash(1.42,6.71,2.34,pi,.34,2.04)
    sash(8.11,5.54,1.72,pi)
    box(-1.32,4.16,6.69,8.88,.14,.301,'wood','#98816b')
    for x in (-1.19,1.36,4.03):
        box(x-.072,x+.072,8.61,8.76,-.61,.22,'wood','#745e49')
    box(-1.26,4.1,8.87,9.22,-.48,.14,'wood','#907660')
    box(-1.24,4.08,9.21,9.54,-.42,-.017,'wood','#907660')
    if not lod:
        for x in (-10.52,-5.6,4.99,10.32):
            y = 7.06 if x<0 else (6.71 if x<5 else 5.54)
            q.tube((x,y+.065,-.32),(x,y+.065,2.48),.055,slot='metal',color=white)
            q.tube((x,y+.065,2.48),(x,y+.26,5.1-.331*(y+.26)),.055,slot='metal',color=white)
        for x,y in [(-6.66,-5.78),(2.77,-4.03)]:
            q.tube((x,y,1.99),(x,y-.17,1.99),.119,n=8,slot='metal',color='#282a2a')
            q.tube((x,y-.145,1.89),(x,y-.145,2.105),.078,n=6,slot='glass',color='#c7b58f')
            q.tube((x,y-.145,2.1),(x,y-.145,2.21),.139,.028,n=6,slot='metal',color='#313435')
        for x in (-8.71,-4.58):
            box(x-.05,x+.05,-5.921,-5.77,2.57,2.79,'metal',shadow)
            q.tube((x,-5.91,2.67),(x,-6.015,2.59),.046,.089,slot='paint',color=vinyl)
        box(3.11,3.168,-4.205,-4.122,1.22,1.51,'metal','#aa9060')
        q.tube((3.14,-4.19,1.33),(3.14,-4.258,1.33),.039,slot='metal',color=shadow)
        for x in (3.18,3.59):
            box(x,x+.33,-4.162,-4.128,.53,1.086,'wood','#75433a')
        for x in (3.15,3.92):
            box(x,x+.035,-4.197,-4.17,1.15,2.39,'paint','#82675a')
        for z in (1.16,2.36):
            box(3.14,3.962,-4.208,-4.163,z,z+.034,'paint','#82675a')
        for x in (-1.2,4.06):
            box(x-.09,x+.09,6.705,6.85,.32,2.37,'paint',white)
        box(2.38,2.43,6.767,6.96,1.13,1.48,'metal',shadow)
        for j in range(14):
            y = 6.84+.145*j
            box(-1.3,4.14,y,y+.134,.299,.318,'wood','#a08b76')
        for x in (-10.68,-2.55,4.71,10.4):
            y = -5.78 if x<0 else -7.64
            box(x-.068,x+.068,y-.056,y+.04,.16,2.915,'paint',white)
    box(3.63,4.2,.99,1.64,4.22,5.8,'brick','#916557')
    box(3.56,4.27,.93,1.71,5.77,5.89,'concrete',concrete)
    m.add(q,yaw=radians(7.47))
