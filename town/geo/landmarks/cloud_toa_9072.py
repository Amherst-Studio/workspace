"""Northampton solar hip. Measured low main hip, garage hip and rear gallery roof.
Found pale yellow frontage on https://gis.amherstma.gov/images/visionphotos/00/00/06/66.jpg
Solar layout from https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
Inferred northern gallery from sketch. Invented rear and west windows and rails.
"""
NAME = "northampton_solar"
IDS = ["toa-9072"]
WALL, TRIM, ROOF = "#f4dfbf", "#ece9e3", "#90908a"
GLASS, DOOR, STONE = "#3f4a4a", "#e0d8c4", "#888274"
FOOT = -1.04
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
            h.poly([low[j-1],low[j],vertices[j],vertices[j-1]],"metal" if slot=="glass" else "wood","#41494f" if slot=="glass" else TRIM)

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

    def hip(l,r,f,bk,cx,cy,base,peak):
        corners=[(l,f,base),(r,f,base),(r,bk,base),(l,bk,base)]
        for a,c in zip(corners,corners[1:]+corners[:1]):
            plane([a,c,(cx,cy,peak)])
    hip(-8.18,4.55,-7.03,6.02,-1.79,-.54,7.07,8.47)
    hip(3.96,10.13,-4.92,2.72,6.72,-1.09,3.81,4.57)
    # The covered northern extension has a shallow ridge running east-west.
    for y in (3.69,8.88):
        plane([(-7.02,y,4.11),(5.68,y,4.11),(5.68,5.9,4.52),(-7.02,5.9,4.52)])
    plane([(-6.54,-7.89,4.06),(-1.88,-7.89,4.06),(-1.88,-6.67,4.39),(-6.54,-6.67,4.39)])
    plane([(-2.14,-9.83,4.02),(3.51,-9.83,4.02),(3.51,-6.66,4.53),(-2.14,-6.66,4.53)])
    # The 2025 dark arrays sit on three separate slopes.
    for rot,reach in ((0,6.49),(-90,6.39),(90,6.34)):
        for row,n in enumerate((2,4,6,8)):
            for k in range(n):
                u=(k-(n-1)/2)*1.018
                r=2.13+row*.988
                def corner(w,d):
                    a=u+w
                    t=r+d
                    x,y={0:(a,-t),-90:(-t,-a),90:(t,a)}[rot]
                    return (x-1.79,y-.54,8.55-1.4*t/reach)
                plane([corner(-.49,-.465),corner(.49,-.465),corner(.49,.465),corner(-.49,.465)],
                      "#28353b" if k%3 else "#303b40",.085,"glass")
    # Front triplet in a shallow projecting bay
    lights=[(2.86,4.6,1.01,1.64),(4.15,4.6,1.01,1.64),(7.85,4.6,1.07,1.64),
            (8.54,.76,1.03,2.14,"door"),(10.25,1.35,.77,1.54)]
    wall((-7.73,-6.73),(4.12,-6.73),7.04,lights,.61)
    wall((-6.37,-7.7),(-1.9,-7.7),4.07,[(x,1.32,.86,1.73) for x in (1.14,2.22,3.3)],.56)
    for x in (-6.37,-1.9):
        box(x-.055,x+.055,-7.694,-6.72,FOOT,4.13,"clapboard",WALL)
    wall((4.12,-6.73),(4.12,3.91),7.04,
         [(x,4.66,.91,1.53) for x in (1.03,3.24,4.43,7.66,9.04)]+[(1.08,1.45,.82,1.45)],.62)
    wall((-7.73,5.66),(-7.73,-6.73),7.04,
         [(x,z,.96,1.56) for x in (1.66,4.22,5.48,8.76,10.11) for z in (1.38,4.58)]+
         [(x,-.91,.79,.62) for x in (1.66,3.61)],-1)
    wall((4.12,5.66),(-7.73,5.66),7.04,[(x,4.74,.93,1.49) for x in (1.58,3.5,6.48,9.13,10.51)],.42)
    wall((4.12,3.91),(4.12,5.66),7.04,[],.4)
    # Attached garage and ruled approach
    wall((4.12,-4.65),(9.88,-4.65),3.77,[],.18)
    wall((9.88,-4.65),(9.88,2.45),3.76,[(2.47,1.55,1.04,.83),(4.85,1.55,1.04,.83)],.37)
    wall((9.88,2.45),(4.12,2.45),3.76,[(1.89,1.38,1.32,.91)],.22)
    box(4.96,9.08,-4.75,-4.64,.18,2.69,"wood",TRIM)
    for j in range(5):
        box(5.05,8.99,-4.778,-4.74,.207+.476*j,.668+.476*j,"metal_panel","#deddd6")
    for l,r,z,t in ((5.06,7.02,.02,-.01),(7.02,8.98,-.01,.15)):
        a=(l,-4.77,.2)
        c=(r,-6.13,t)
        h.poly([a,(l,-6.13,z),c],"concrete",STONE)
        h.poly([a,c,(r,-4.77,.2)],"concrete",STONE)
        h.poly([(l,-6.13,-.32),(r,-6.13,-.32),c,(l,-6.13,z)],"concrete",STONE)
    # North gallery with a recessed open end on the stair side
    wall((1.95,8.65),(-6.8,8.65),4.03,[(x,1.39,.89,1.51) for x in (1.41,2.57,5.7,6.86)],.54)
    wall((-6.8,8.65),(-6.8,5.66),4.02,[(1.5,1.36,1,1.44)],.41)
    wall((1.95,5.66),(1.95,8.65),4.09,[(1.08,.66,.95,2.1,"door")],.55)
    wall((4.12,3.91),(5.47,3.91),4.04,[],.58)
    box(1.936,5.47,5.65,8.65,.46,.64,"wood",TRIM)
    box(4.124,5.47,3.89,5.65,.46,.64,"wood",TRIM)
    for x,y in ((5.32,8.49),(5.32,4.14),(5.32,5.76),(2.09,8.49)):
        box(x-.107,x+.107,y-.107,y+.107,-1.31,4.12,"wood",TRIM)
    for z in (.75,1.56):
        box(2.02,5.3,8.43,8.54,z,z+.081,"wood",TRIM)
    # Front entry porch and square posts
    box(-1.9,3.24,-9.55,-6.715,.49,.74,"wood",TRIM)
    box(-1.86,3.19,-9.52,-6.77,-.57,.49,"block",STONE)
    box(-2,3.32,-9.65,-9.39,3.59,3.95,"wood",TRIM)
    for x in (-1.72,3.07):
        box(x-.148,x+.148,-9.52,-9.22,.69,3.82,"wood",TRIM)
        if not lod:
            for z in (.74,3.42):
                box(x-.215,x+.215,-9.59,-9.15,z,z+.19,"wood",TRIM)
            box(x-.175,x+.175,-9.55,-9.19,.93,1.29,"wood",TRIM)
    for j in range(5):
        y=-9.88-j*.33
        l=.74-.172*(j+1)
        r=.74-.157*(j+1)
        tread=[(-.45,y,l),(1.75,y,r),(1.75,y+.33,r),(-.45,y+.33,l)]
        h.poly(tread,"concrete",STONE)
        for a,c in zip(tread,tread[1:]+tread[:1]):
            h.poly([(*a[:2],-.59),(*c[:2],-.59),c,a],"concrete",STONE)
        if not lod:
            h.tube(tread[0],tread[1],.018,n=6,slot="wood",color=TRIM,caps=False)
    # Six transverse treads feather into the northward crossfall
    for j in range(6):
        x=5.47+j*.34
        z=.64-(j+1)*.136
        t=.64-(j+1)*.17
        tread=[(x,6.55,z),(x+.34,6.55,z),(x+.34,7.65,t),(x,7.65,t)]
        h.poly(tread,"wood",STONE)
        for a,c in zip(tread,tread[1:]+tread[:1]):
            h.poly([(*a[:2],-.97),(*c[:2],-.97),c,a],"wood",TRIM)
    # Square caps, return beams and ironwork
    for x in (-1.72,3.07):
        box(x-.125,x+.125,-9.49,-6.7,3.7,4,"wood",TRIM)
    for y in (6.56,7.64):
        foot=.69 if y<7 else .52
        h.tube((5.43,y,1.55),(7.48,y,foot),.033,n=7,slot="metal",color=GLASS)
        for x,z in ((5.43,1.55),(7.48,foot)):
            h.tube((x,y,-.63),(x,y,z),.028,n=7,slot="metal",color=GLASS)
    if not lod:
        for x in (-.399,1.699):
            h.tube((x,-11.17,.84),(x,-9.53,1.64),.027,n=8,slot="metal",color=GLASS)
            for j in range(6):
                y=-11.15+j*.32
                h.tube((x,y,-.22+j*.168),(x,y,.85+j*.156),.017,n=6,slot="metal",color=GLASS)
        for x in (-.15,1.79):
            box(x-.084,x+.084,-6.85,-6.72,2.29,2.62,"metal",GLASS)
            box(x-.052,x+.052,-6.876,-6.84,2.35,2.55,"lit_glass","#f2dda6")
        for j in range(20):
            x=2.19+j*.15
            box(x-.024,x+.024,8.459,8.51,.82,1.57,"wood",TRIM)
        for x in (-7.63,4):
            h.tube((x,-6.87,-.63 if x>0 else -.89),(x,-6.87,7.1),.058,n=8,slot="metal",color=TRIM)
    # Rear soffit seats and end closure
    h.poly([(5.47,3.91,3.99),(5.47,8.65,3.99),(5.47,8.65,4),(5.47,5.9,4.4)],"clapboard",WALL)
    box(5.18,5.44,3.95,8.56,3.76,4.09,"wood",TRIM)
    box(2,5.46,8.31,8.55,3.78,4.085,"wood",TRIM)
    # Triangular ends where the low covers meet the clapboards
    for x in (-6.37,-1.9):
        sign=1 if x>-2 else -1
        h.poly([(x,-7.68,4.13),(x,-6.73,4.13),(x,-6.73,4.25)][::sign],"clapboard",WALL)
    for x in (-6.8,1.95):
        sign=1 if x>0 else -1
        h.poly([(x,5.67,4.02),(x,8.63,4.02),(x,5.9,4.39),(x,5.67,4.35)][::sign],"clapboard",WALL)
    for x in (5.06,8.98):
        sign=1 if x>7 else -1
        z=.15 if x>7 else .02
        h.poly([(x,-6.13,-.32),(x,-4.77,-.32),(x,-4.77,.2),(x,-6.13,z)][::sign],"concrete",STONE)
    # Foundation reaches below the falling north and west profiles
    h.v=[(x,y,min(z,-1.12-.088*max(0,y+1)-.084*max(0,-x-4))) if z==FOOT and (x<0 or y>4) else (x,y,z) for x,y,z in h.v]
    m.add(h,yaw=radians(21.54))
