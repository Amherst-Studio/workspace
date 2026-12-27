"""Kendrick enclosed porch. Measured paired dormer slopes and long transverse ridge.
Found west sash groups on https://gis.amherstma.gov/images/cards/3713.pdf
Inferred porch depth from sketch. Invented return windows and rear detailing.
"""
NAME = "kendrick_enclosed"
IDS = ["toa-9100"]
WALL, TRIM, ROOF = "#dedcd6", "#eae7df", "#b2afa6"
GLASS, DOOR, STONE = "#38444b", "#bab6aa", "#a6a5a1"
FOOT = -.72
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

    # Continuous roof sweeps down over the glazed porch.
    for y,z in [(-9.12,3.21),(9.12,3.42)]:
        plane([(-5.7,y,z),(5.7,y,z),(5.7,.25,9.22),(-5.7,.25,9.22)])
    for sign in (-1,1):
        x=5.42*sign
        h.poly([(x,-8.8,3.3),(x,8.8,3.3),(x,8.8,3.49),(x,.25,9.1)][::sign],"clapboard",WALL)
        bays=[(y,.99,.82,1.54) for y in (1.05,3.68,6.17,10.15,13.46,16.5)]
        wall((x,-8.8*sign),(x,8.8*sign),3.3,bays,.47)
        for y in (-2.32,1.15,2.25):
            q=Mesh()
            q.box(-.47,.47,-.085,0,4.28,5.91,"wood",TRIM)
            q.box(-.39,.39,-.104,-.084,4.36,5.83,"glass",GLASS)
            q.box(-.4,.4,-.14,-.09,5.08,5.13,"wood",TRIM)
            h.add(q,(x,y,0),radians(90*sign))
    lights=[(5.42,.55,1,2.11,"door")]
    for s in (-1,1):
        lights.append((5.42+s*.81,1.12,.34,1.52))
        lights.extend((5.42+s*x,1.19,.82,1.68) for x in (1.96,2.94,3.92))
        box(s*1.19-.08,s*1.19+.08,-8.96,-8.79,.45,3.27,"wood",TRIM)
        if not lod:
            box(s*1.19-.09,s*1.19+.09,-9.05,-8.95,2.16,2.53,"metal","#393534")
            box(s*1.19-.065,s*1.19+.065,-9.08,-9.04,2.22,2.45,"lit_glass","#fce6ae")
    wall((-5.42,-8.8),(5.42,-8.8),3.31,lights,.49)
    box(-5.64,5.64,-9.16,-9.02,3.03,3.23,"wood",TRIM)
    box(-5.62,5.62,9.02,9.15,3.22,3.4,"wood",TRIM)
    wall((5.42,8.8),(-5.42,8.8),3.49,[(u,.41,.92,2.1,"door") for u in (1,5.2)]+[(x,1,.91,1.38) for x in (2.68,3.82,7.1,8.3,9.49)],.34)
    for x in (.22,4.42):
        for j in range(2):
            box(x-.62,x+.62,8.8 if not j else 9.46,9.46+j*.32,-.28,.4-.165*j,"concrete",STONE)
    for j in range(5):
        y=-9.45-j*.31
        back=-8.8 if j==0 else -9.14-j*.31
        l=.54-.17*j
        r=.54-.18*j
        tread=[(-1.03,y,l),(1.03,y,r),(1.03,back,r),(-1.03,back,l)]
        h.poly(tread,"concrete",STONE)
        for a,c in zip(tread,tread[1:]+tread[:1]):
            h.poly([(*a[:2],-.62),(*c[:2],-.62),c,a],"concrete",STONE)
    for s in (-1,1):
        x=s*1.1
        h.extrude([(-8.8,-.6),(-10.75,-.6),(-10.75,.59),(-9.4,1.35),(-8.8,1.35)],x-.1,x+.1,"clapboard",WALL)
        h.tube((x,-10.75,.64),(x,-9.35,1.42),.075,n=6,slot="wood",color=TRIM)
        # Each dormer dies into the main slope along a V.
        y=-6.86 if s==-1 else 7.16
        back=-2.93 if s==-1 else 3.33
        wall((1.54*s,y),(-1.54*s,y),6.42,[(.93,4.97,.98,1.24),(2.15,4.97,.98,1.24)],4.68)
        h.poly([(1.54*s,y,6.42),(-1.54*s,y,6.42),(0,y,7.17)],"clapboard",WALL)
        for side in (-1,1):
            x=1.54*side
            h.poly([(x,y,4.48),(x,back-.98*s,6.44),(x,y,6.44)][::-side*s],"clapboard",WALL)
            plane([(0,y+.24*s,7.32),(side*1.88,y+.24*s,6.42),(side*1.88,back-1.03*s,6.42),(0,back,7.32)])
    if not lod:
        for x in (-1.12,1.12):
            box(x-.145,x+.145,-10.83,-10.56,-.51,.72,"wood",TRIM)
            box(x-.17,x+.17,-10.85,-10.53,.72,.77,"wood",TRIM)
        for x in (-.46,.46):
            box(x-.033,x+.033,-8.85,-8.79,.6,2.64,"wood",TRIM)
        for z in (1.48,2.57):
            box(-.43,.43,-8.86,-8.82,z,z+.075,"wood",TRIM)
        for x in (-5.28,5.28):
            h.tube((x,-8.99,-.37),(x,-8.99,3.12),.055,n=8,slot="metal",color=TRIM)
            h.tube((x,8.96,-.12),(x,8.96,3.29),.055,n=8,slot="metal",color=TRIM)
    m.add(h,yaw=radians(-78.7))
