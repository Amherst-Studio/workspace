"""Kendrick stacked galleries. Measured hip and two lower roof skirts.
Found west porch and north escape on https://gis.amherstma.gov/images/cards/6992.pdf
Inferred rear gallery from sketch. Invented rear and south openings.
"""
NAME = "kendrick_galleries"
IDS = ["toa-9150"]
WALL, TRIM, ROOF = "#e6e4d9", "#efede6", "#565656"
GLASS, DOOR, STONE = "#343c39", "#685f52", "#69665c"
FOOT = -.71
from math import radians, hypot, atan2
from mesh import Mesh


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box

    def plane(vertices, color=ROOF, thickness=.14, slot="roof_asphalt"):
        # Closed sloped panel with painted returns
        if sum(a[0]*p[1]-a[1]*p[0] for a,p in zip(vertices,vertices[1:]+vertices[:1])) < 0:
            vertices = vertices[::-1]
        low = [(x,y,z-thickness) for x,y,z in vertices]
        h.poly(vertices,slot,color)
        h.poly(low[::-1],"wood",TRIM)
        for j in range(len(low)):
            h.poly([low[j-1],low[j],vertices[j],vertices[j-1]],"wood",TRIM)

    def wall(a, end, top, openings=(), base=.32, finish="clapboard", tint=WALL):
        # Work along each elevation, leaving real holes in the siding
        u,v = end[0]-a[0],end[1]-a[1]
        length = hypot(u,v)
        f = Mesh()
        def rect(l,r,z,t,y,slot,col):
            if r-l>.003 and t-z>.003:
                f.poly([(l,y,z),(r,y,z),(r,y,t),(l,y,t)],slot,col)
        def trim(l,r,z,t,y=-.075,col=TRIM):
            f.box(l,r,y,.018,z,t,"wood",col)
        rect(0,length,FOOT if base<3 else base-.18,base,0,"concrete",STONE)
        cuts = {0.,length}
        for x,z,w,H,*_ in openings:
            cuts.update([x-w/2,x+w/2])
        for l,r in zip(sorted(cuts),sorted(cuts)[1:]):
            bot=base
            for x,z,w,H,*_ in sorted(openings,key=lambda o:o[1]):
                if abs((l+r)/2-x)<w/2:
                    rect(l,r,bot,z,0,finish,tint)
                    bot=z+H
            rect(l,r,bot,top,0,finish,tint)
        for x,z,w,H,*kind in openings:
            l,r,t=x-w/2,x+w/2,z+H
            door=kind and kind[0]=="door"
            rect(l,r,z,t,.092,"wood" if door else "glass",DOOR if door else GLASS)
            for e,s in [(l,1),(r,-1)]:
                f.poly([(e,0,z),(e,.092,z),(e,.092,t),(e,0,t)][::s],"wood",TRIM)
            for e,s in [(z,1),(t,-1)]:
                f.poly([(l,0,e),(r,0,e),(r,.092,e),(l,.092,e)][::s],"wood",TRIM)
            if lod:
                rect(l-.07,r+.07,t,t+.085,-.03,"wood",TRIM)
                if not door: rect(l,r,z+H*.48,z+H*.52,.05,"wood",TRIM)
                continue
            trim(l-.084,l+.022,z,t)
            trim(r-.022,r+.084,z,t)
            trim(l-.11,r+.11,t,t+.105,-.098)
            trim(l-.094,r+.094,z-.065,z+.012,-.13)
            if door:
                rect(l+.12,r-.12,z+.87,t-.14,.065,"glass",GLASS)
                for e in (l+.11,r-.14):
                    f.box(e,e+.03,.025,.072,z+.86,t-.12,"wood",TRIM)
                for e in (z+.84,t-.15):
                    f.box(l+.098,r-.098,.022,.076,e,e+.036,"wood",TRIM)
                for e in (l+.1,x+.03):
                    f.box(e,e+w*.35,.054,.09,z+.14,z+.69,"wood",DOOR)
                f.tube((r-.083,.09,z+.97),(r-.083,-.064,z+.97),.029,.045,8,"metal","#9b8254")
            else:
                for e in (l+.02,r-.055):
                    f.box(e,e+.035,.024,.09,z,t,"wood",TRIM)
                f.box(l,r,.014,.084,z+.48*H,z+.52*H,"wood",TRIM)
                if kind:
                    f.box(x-.014,x+.014,.033,.068,z,t,"wood",TRIM)
                    for e in (.25,.75):
                        f.box(l,r,.04,.08,z+e*H-.014,z+e*H+.014,"wood",TRIM)
        h.add(f,(*a,0),atan2(v,u))

    nose=(0,-3.36,10.62)
    tail=(0,3.32,10.62)
    a,b1,c,d=(-4.99,-7.85,9.38),(4.98,-7.85,9.38),(4.98,8.64,9.38),(-4.99,8.64,9.38)
    plane([a,b1,nose])
    plane([a,nose,tail,d])
    plane([nose,b1,c,tail])
    plane([tail,c,d])
    plane([(-5,-11,6.25),(4.68,-11,6.25),(4.68,-7.43,6.81),(-5,-7.43,6.81)])
    plane([(-5,8.3,9.44),(4.36,8.3,9.44),(4.36,11,8.87),(-5,11,8.87)])
    box(-1.61,-.97,-4.15,-3.52,9.68,10.94,"brick","#895746")
    box(-1.68,-.9,-4.22,-3.45,10.94,11.06,"stone",STONE)

    front=[]
    for z in (.38,3.38,6.41):
        front.extend([(1.91,z+.65,.81,1.52),(3.87,z if z<6 else z+.65,.92,2.1 if z<6 else 1.52,"door" if z<6 else "sash"),(7.14,z+.66,1.32,1.51,"sash")])
    wall((-4.83,-7.62),(4.49,-7.62),9.32,front,.29)
    wall((-4.83,8.38),(-4.83,-7.62),9.32,
         [(x,z,.87,1.5) for x in (1.57,4.14,9.93,13.62) for z in (1.07,4.02,7.05)]+
         [(7.31,z,.91,2.1,"door") for z in (3.38,6.41)],.33)
    wall((4.49,-7.62),(4.49,8.38),9.32,[(x,z,.88,1.58) for z in (1,4,7) for x in (1.55,2.74,6.13,9.62,12.03,14.36)],.32)
    wall((4.49,8.38),(-4.83,8.38),9.32,
         [(x,z+.63,.91,1.49) for z in (.27,3.38,6.41) for x in (3.6,5.42,7.72)]+
         [(1.19,z,.97,2.1,"door") for z in (.27,3.38,6.41)],.24)
    # Two-storey angled bay along the south return
    for start,end in [((4.49,-8.1),(5.83,-6.72)),((5.83,-6.72),(5.83,-4.17)),((5.83,-4.17),(4.49,-3.2))]:
        # Follow the underside of the shed, including the two slant returns.
        def soffit(p):
            return (*p,6.83-(p[0]-4.48)*.58/1.52-.14)
        h.poly([(*start,6.12),(*end,6.12),soffit(end),soffit(start)],"clapboard",WALL)
        wall(start,end,6.12,[(.88,z,.71,1.48) for z in (1.03,4.06)],.27)
    wall((4.49,-7.62),(4.49,-8.1),6.69,[],.27)
    plane([(4.48,-8.12,6.83),(6,-6.76,6.25),(6,-4.08,6.25),(4.48,-3.05,6.83)])
    for y in (-10.56,10.63):
        rear=y>0
        right=4.16 if rear else 4.45
        for x in (-4.62,.36,right-.14):
            box(x-.104,x+.104,y-.104,y+.104,FOOT,8.85 if rear else 6.22,"wood",TRIM)
        for z in ((.26,3.36,6.39) if rear else (.36,3.36)):
            box(-4.8,right,8.36 if rear else -10.73,10.83 if rear else -7.60,z-.25,z,"wood",TRIM)
            spans=[(-4.61,.34),(.38,right-.16)]
            if z<1:
                spans=[(-4.61,2.56)] if rear else [(.38,right-.16)]
            for l,r in spans:
                for level in (.16,.91):
                    box(l,r,y-.055,y+.055,z+level,z+level+.07,"wood",TRIM)
                if not lod:
                    for j in range(1,int((r-l)/.15)):
                        x=l+.15*j
                        box(x-.019,x+.019,y-.019,y+.019,z+.23,z+.91,"wood",TRIM)
    for j in range(5):
        box(-2.32,.25,-11.04-.3*j,-10.73-.3*j,FOOT,.21-.15*j,"wood",STONE)
    for x in (-2.26,.18):
        h.tube((x,-12.19,.51),(x,-10.62,1.24),.034,n=7,slot="metal",color=GLASS)
        for y,z in [(-12.15,.53),(-10.75,1.17)]:
            h.tube((x,y,-.51),(x,y,z),.028,n=7,slot="metal",color=GLASS)
    box(2.61,4.1,10.84,11.15,FOOT,.109,"wood",STONE)
    # North escape above the drive
    for z in (3.36,6.39):
        box(-5.54,-4.84,-2.44,2.29,z-.16,z,"metal",GLASS)
        box(-6.49,-5.54,-2.44 if z>4 else 1.73,-1.97 if z>4 else 2.29,z-.16,z,"metal",GLASS)
        for y in (-2.38,-.03,2.24):
            box(-6.48,-6.42,y-.03,y+.03,z-.12,z+1,"metal",GLASS)
            h.tube((-4.82,y,z-1.13),(-6.46,y,z),.056,n=6,slot="metal",color=GLASS)
        for t in (.24,.57,.94):
            box(-6.47,-6.43,-2.4,2.26,z+t,z+t+.043,"metal",GLASS)
    for j in range(16):
        box(-6.41,-5.55,2.18-.275*(j+1),2.18-.275*j,3.45+j*.18,3.54+j*.18,"metal",GLASS)
    for x in (-6.4,-5.56):
        for z in (3.36,4.28):
            h.tube((x,2.18,z),(x,-2.22,z+3.03),.048,n=6,slot="metal",color=GLASS)
    for x in (-6.4,-5.56):
        for y,z in ((2.18,3.36),(-2.22,6.39)):
            h.tube((x,y,z),(x,y,z+.96),.034,n=6,slot="metal",color=GLASS)
    for x in (-4.61,4.06):
        for t in (1.15,4.25,7.3):
            box(x-.044,x+.044,8.4,10.64,t,t+.068,"wood",TRIM)
    if not lod:
        for y in (-10.72,10.82):
            box(-4.73,4.09,y-.08,y+.08,3.07,3.16,"wood",TRIM)
        for x in (-4.55,4.15):
            h.tube((x,-10.72,-.59),(x,-10.72,6.14),.05,n=8,slot="metal",color=TRIM)
        for j in range(5):
            y=-11.05-.3*j
            box(-2.33,.26,y-.022,y+.05,.18-.15*j,.216-.15*j,"wood",TRIM)
        for x in (-4, .19):
            box(x-.1,x+.1,-7.77,-7.6,1.75,2.07,"metal",GLASS)
            box(x-.07,x+.07,-7.8,-7.76,1.81,2.01,"lit_glass","#ecc489")
        for y in (-10.61,10.65):
            for x in (-4.61, .36):
                for z in (.34,3.34):
                    box(x-.14,x+.14,y-.15,y+.15,z,z+.18,"wood",TRIM)
        for x in (-4.62,4.29):
            for z in (.36,3.36):
                for j in range(17):
                    y=-10.43+.16*j
                    box(x-.018,x+.018,y-.019,y+.019,z,z+.92,"wood",TRIM)
                box(x-.044,x+.044,-10.51,-7.65,z+.9,z+.97,"wood",TRIM)
    m.add(h,yaw=radians(-78.8))
