"""Sage Cape, south door and staggered double garage.
MEASURED: spring 2024 USGS asymmetric main slopes, link and rear lean-to.
FOUND: https://images1.apartments.com/i2/cvdVbOxEHGOVMqQq41tPraAhg1a1-wWfOcCr0D6nsx0/110/photo.jpg
INFERRED: side and rear openings, downpipes, apron transitions and step dimensions.
"""
from mesh import Mesh
from math import pi

NAME = 'sage_cape'
IDS = ['ma-110445_900181']


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box
    sage, white, slate = '#7d987c', '#efeee7', '#a4abb0'
    pane, dark = '#394955', '#302d32'

    def band(x, y, z, w, d, height, color=white):
        box(x-w/2,x+w/2,y-d/2,y+d/2,z,z+height,'paint',color)

    def span(a, c, low, ridge, high, wall, base, end):
        l, z = low
        r, peak = ridge
        u, top = high
        # Interpolate the roof soffits at each inset wall.
        f = z + (peak-z)*(wall-l)/(r-l)-.14
        g = top + (peak-top)*(u-end)/(u-r)-.14
        box(a,c,wall,end,-1.2,base,'concrete','#99968d')
        h.extrude([(wall,base),(end,base),(end,g),(r,peak-.14),(wall,f)],a,c,'clapboard',sage)
        for (y1,z1),(y2,z2) in [(low,ridge),(ridge,high)]:
            h.extrude([(y1,z1-.15),(y2,z2-.15),(y2,z2),(y1,z1)],a-.19,c+.19,'roof_asphalt',slate)
            for x in (a-.212,c+.212):
                h.extrude([(y1,z1-.17),(y2,z2-.17),(y2,z2-.01),(y1,z1-.01)],x-.016,x+.016,'paint',white)
        for y,t in (low,high):
            band((a+c)/2,y,t-.19,c-a+.43,.055,.18)
        for x in (a+.07,c-.07):
            band(x,wall,base+.02,.12,.07,f-base-.02)
            band(x,end,base+.02,.12,.065,g-base-.02)

    span(-11.08,1.58,(-6.15,2.97),(-1.57,6.47),(4,5.16),-5.66,.19,3.67)
    span(1.58,5.1,(-4.04,3.05),(-.56,5.91),(3.76,2.91),-3.57,-.07,3.59)
    # East ridge runs perpendicular to the house.
    main = h
    h = Mesh()
    box = h.box
    span(-4.68,3.32,(-11.7,2.68),(-8.28,5.13),(-4.87,2.68),-11.36,-.14,-5.1)
    main.add(h,yaw=pi/2)
    h = main
    box = h.box
    h.extrude([(3.56,-1.2),(8.47,-1.2),(8.47,2.04),(3.56,2.98)],.16,5.1,'clapboard',sage)
    h.extrude([(3.38,3),(8.76,1.97),(8.76,2.12),(3.38,3.15)],-.02,5.28,'roof_asphalt',slate)
    band(2.63,8.76,1.94,5.33,.06,.16)

    def window(x,y,z,w=1.06,shutter=False):
        box(x-w/2,x+w/2,y-.018,y+.019,z,z+1.28,'glass',pane)
        for side in (-1,1):
            band(x+side*w/2,y-.056,z-.008,.08,.13,1.296)
            if shutter:
                u=x+side*(w/2+.26)
                band(u,y-.04,z+.012,.38,.1,1.256)
                if not lod:
                    for j in range(15):
                        band(u,y-.097,z+.09+j*.078,.31,.024,.024,'#d6d7cf')
        for a in (z,z+.65,z+1.28):
            band(x,y-.069,a-.036,w+.13,.145,.072)
        if not lod:
            for j in (-1,1):
                band(x+j*w/6,y-.05,z+.009,.029,.045,1.262)
            for j in (.325,.97):
                band(x,y-.061,z+j,w,.045,.03)
            band(x,y-.095,z-.088,w+.22,.195,.07)

    for x in (-8.51,-1.77,.23):
        window(x,-5.66,1.08,1.03,True)
    # Reverse the local facade for the rear shed dormer and kitchen.
    h=Mesh()
    box=h.box
    for x in (2.2,5.6,8.9):
        window(x,-3.67,3.46)
        window(x,-3.67,1.02)
    window(-2.6,-8.47,.67,1.45)
    main.add(h,yaw=pi)
    h=Mesh()
    box=h.box
    window(1.48,-11.08,3.62,.82)
    window(1.48,-11.08,1.05)
    main.add(h,yaw=-pi/2)
    h=main
    box=h.box

    def door(x,y,z,w,color):
        band(x,y-.024,z+.016,w,.07,2.13,color)
        for s in (-1,1):
            band(x+s*(w/2+.05),y-.078,z+.021,.115,.17,2.18)
        band(x,y-.084,z+2.12,w+.37,.18,.14)
        band(x,y-.125,z-.06,w+.22,.229,.068,'#a29f94')
        band(x+w*.36,y-.145,z+.9,.075,.14,.12,'#ae9464')
        if color==white:
            box(x-.31,x+.31,y-.082,y-.055,z+.88,z+1.95,'glass',pane)
            for j in (1.23,1.59):
                band(x,y-.1,z+j,.65,.04,.04)
            for j in (-.11,.11):
                band(x+j,y-.114,z+.88,.038,.04,1.07)
        else:
            for s in (-1,1):
                band(x+s*.66,y-.08,z+.009,.27,.16,2.16,dark)
                band(x+s*.85,y-.11,z+.015,.13,.22,2.22)
                if not lod:
                    for j in range(3):
                        band(x+s*.235,y-.063,z+.12+j*.66,.36,.039,.54,'#443d41')
            band(x,y-.142,z+2.21,2.01,.24,.12)
        if not lod:
            u=x-w/2-(.66 if color==dark else .23)
            band(u,y-.09,z+1.72,.17,.21,.31,dark)
            box(u-.074,u+.074,y-.28,y-.18,z+1.75,z+1.97,'lit_glass','#ffe3a4')
            band(u,y-.21,z+1.97,.24,.24,.065,dark)
    door(-4.54,-5.66,.466,1.01,dark)
    for j in range(3):
        box(-5.38,-3.70,-7.28+j*.31,-5.65,(-.47 if not j else .146+(j-1)*.16),.146+j*.16,'concrete','#aca79c')
    door(5.84,-4.68,-.08,.91,white)
    def paving(points):
        h.poly(points,'concrete','#a6a59e')
        for a,c in zip(points,points[1:]+points[:1]):
            h.poly([(*a[:2],-.57),(*c[:2],-.57),c,a],'concrete','#9a9a94')

    paving([(5.22,-6.18,-.12),(6.72,-6.18,-.13),(6.72,-4.68,-.1),(5.22,-4.68,-.08)])
    band(8.85,-4.8,2.36,.18,.24,.17,dark)
    for x,y,w,z in [(3.25,-3.57,2.83,-.05),(8.85,-4.68,4.26,-.1)]:
        band(x,y-.035,z+.012,w,.08,2.22)
        for s in (-1,1):
            band(x+s*w/2,y-.082,z,.125,.2,2.215)
        band(x,y-.08,z+2.22,w+.22,.2,.14)
        for j in range(4):
            u=x+(j-1.5)*w/4
            if not lod:
                for k in range(4):
                    band(u,y-.084,z+.06+.55*k,w/4-.07,.029,.42,'#dedfdc')
            if w<3:
                box(u-.27,u+.27,y-.114,y-.09,z+1.74,z+2.04,'glass',pane)
                if not lod:
                    for d in (-1,1):
                        h.tube((u-.26,y-.122,z+1.89-.15*d),(u+.26,y-.122,z+1.89+.15*d),.017,n=5,slot='paint',color=white)
        # Feather the driveway to the surveyed crossfall.
        a,c=x-w/2,x+w/2
        l,r=(-.075,-.081) if w<3 else (-.13,-.158)
        paving([(a,y-1.5,l),(c,y-1.5,r),(c,y,z),(a,y,z)])
    if not lod:
        for x in (-10.97,1.44):
            h.tube((x,-5.78,-.27),(x,-5.78,2.88),.049,n=8,slot='metal',color=white)
            h.tube((x,-5.78,2.84),(x,-6.14,2.86),.05,n=8,slot='metal',color=white)
    m.add(h,yaw=.017)
