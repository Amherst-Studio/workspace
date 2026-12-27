"""Northampton cross gable. Measured steep intersecting roofs, side bay and rear addition.
Found south porch and east return on https://gis.amherstma.gov/images/cards/3728.pdf
and https://ssl.cdn-redfin.com/photo/52/bigphoto/344/30431344_0.jpg
Inferred west gable. Invented service openings and exact turned profiles.
"""
NAME = "northampton_return"
IDS = ["toa-9088"]
WALL, TRIM, ROOF = "#e3e3dd", "#eae9e3", "#596362"
GLASS, DOOR, STONE = "#35404b", "#e2e4de", "#696966"
FOOT = -1.33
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

    # Gable over the street wall, dying into the transverse roof
    for x,z in [(-5.25,6.43),(3.77,6.61)]:
        plane([(x,-7.59,z),(-.71,-7.59,10.78),(-.71,3.09,10.78),(x,3.09,z)])
    for y,z in [(-.58,6.11),(7.03,5.83)]:
        plane([(-5.29,y,z),(6.43,y,z),(6.43,3.1,9.64),(-5.29,3.1,9.64)])
    for y,s in ((-7.28,1),(3.08,-1)):
        h.poly([(-5.03,y,6.49),(3.44,y,6.49),(3.44,y,6.8),(-.71,y,10.66),(-5.03,y,6.525)][::s],"clapboard",WALL)
    front=[(2.28,.62,1.04,2.1,"door"),(4.73,1.24,.86,1.67),(7.24,1.24,.86,1.67)]
    front.extend((x,4.33,.81,1.63) for x in (2.08,4.77,7.15))
    wall((-5.03,-7.28),(3.44,-7.28),6.49,front,.52)
    box(-5,3.5,-7.395,-7.27,6.27,6.42,"wood",TRIM)
    def attic(at,angle):
        g=Mesh()
        for x in (-.423,.423):
            g.box(x-.419,x+.419,-.095,.015,7.31,8.73,"wood",TRIM)
            g.box(x-.338,x+.338,-.114,-.09,7.41,8.62,"glass",GLASS)
            g.box(x-.34,x+.34,-.147,-.107,8,8.065,"wood",TRIM)
            if not lod:
                for dx in (-.12,.12):
                    g.box(x+dx-.013,x+dx+.013,-.13,-.11,8.06,8.62,"wood",TRIM)
                for z in (8.25,8.45):
                    g.box(x-.34,x+.34,-.14,-.113,z,z+.026,"wood",TRIM)
        g.box(-.16,.16,-.1,.02,9.32,9.63,"metal",STONE)
        if not lod:
            for j in range(5):
                g.box(-.17,.17,-.13,-.09,9.35+.054*j,9.37+.054*j,"wood",TRIM)
        h.add(g,at,angle)
    attic((-.71,-7.28,0),0)
    wall((3.44,-7.28),(3.44,-.31),6.80,[(x,z,.82,1.66) for x in (1.49,5.28) for z in (1.21,4.28)],.47)
    wall((3.44,-.31),(6.14,-.31),6.25,[(1.46,4.36,.78,1.46)],.44)
    wall((6.14,-.31),(6.14,6.73),6.02,[(x,z,.81,1.48) for x in (1.72,5.64) for z in (1.16,4.23)],.48)
    for x,s in ((6.14,1),(-5.03,-1)):
        h.poly([(x,-.31,6.02),(x,6.73,6.02),(x,3.1,9.53),(x,-.31,6.25)][::s],"clapboard",WALL)
        g=Mesh()
        for y in (-.51,.51):
            g.box(y-.36,y+.36,-.085,0,6.72,8.12,"wood",TRIM)
            g.box(y-.28,y+.28,-.105,-.082,6.8,8.04,"glass",GLASS)
            g.box(y-.28,y+.28,-.13,-.1,7.37,7.43,"wood",TRIM)
        h.add(g,(x,3.12,0),s*radians(90))
    wall((6.14,6.73),(-5.03,6.73),6.04,[(x,4.13,.89,1.52) for x in (1.34,4.08,7.17,9.69)]+[(1.87,1.12,.87,1.51)],.37)
    wall((-5.03,6.73),(-5.03,-7.28),6.02,[(x,z,.82,1.52) for x in (1.64,4.13,12.55) for z in (1,4.18)],.28)
    h.poly([(-5.03,-.31,6.02),(-5.03,-7.28,6.02),(-5.03,-7.28,6.525),(-5.03,-.31,6.525)],"clapboard",WALL)
    for y in (-4.35,.86):
        plane([(-6.4,y,6.4),(-6.4,-1.78,8.72),(-3.31,-1.78,8.72),(-3.31,y,6.4)])
    h.poly([(-3.31,-2.57,7.88),(-3.31,-1.07,7.88),(-3.31,-1.78,8.61)],"clapboard",WALL)
    wall((-6.18,.61),(-6.18,-4.11),6.46,[(x,z,.88,1.55) for x in (1.22,3.43) for z in (.98,4.21)],.3)
    h.poly([(-6.18,.61,6.46),(-6.18,-4.11,6.46),(-6.18,-4.11,6.50),(-6.18,-1.78,8.61),(-6.18,.61,6.5)],"clapboard",WALL)
    for y in (-4.11,.61):
        box(-6.17,-4.94,y-.04,y+.04,FOOT,6.5,"clapboard",WALL)
    # Rear lower roof, offset ridge and shallow continuation
    for x,z in [(-5.16,3.04),(.01,2.66)]:
        plane([(x,6.68,z),(-2.96,6.68,4.38),(-2.96,11.7,4.38),(x,11.7,z)])
    plane([(-1.66,6.68,3.12),(1.53,6.68,2.27),(1.53,11.7,2.27),(-1.66,11.7,3.12)])
    wall((1.37,6.73),(1.37,11.53),2.26,[(2.41,.32,.9,1.22)],-.32)
    wall((1.37,11.53),(-5.03,11.53),2.21,[(1.65,.17,.8,1.25),(4.55,.17,.8,1.25)],-.37)
    wall((-5.03,11.53),(-5.03,6.73),3,[],-.24)
    # The two descending planes cross at x=-0.038, underside 2.548 m.
    h.poly([(1.37,11.53,2.21),(-5.03,11.53,2.21),(-5.03,11.53,3.01),(-2.96,11.53,4.25),(-.038,11.53,2.57)],"clapboard",WALL)
    box(-.39,.24,2.35,2.99,9.16,11.71,"brick","#915a49")
    # Three facets to the rounded porch corner
    path=[(-4.93,-10.08),(-.47,-10.08),(-.47,-9.69),(3.47,-9.69),(4.57,-9.26),(5.38,-8.72),(5.92,-7.91),(6.14,-7.05),(6.14,-.31)]
    inner=(3.43,-7.27)
    for j,(a,c) in enumerate(zip(path,path[1:])):
        if j in (0,2,7):
            p,q=[((-4.93,-7.27),(-.47,-7.27)),None,((-.47,-7.27),inner),None,None,None,None,(inner,(3.43,-.31))][j]
            plane([(*a,3.93),(*c,3.93),(*q,4.52),(*p,4.52)])
            h.poly([(*a,.6),(*c,.6),(*q,.6),(*p,.6)],"wood",TRIM)
        elif j!=1:
            plane([(*a,3.93),(*c,3.93),(*inner,4.52)])
            h.poly([(*a,.6),(*c,.6),(*inner,.6)],"wood",TRIM)
        L=hypot(c[0]-a[0],c[1]-a[1])
        g=Mesh()
        if j==1:
            continue
        g.box(0,L,-.02,.13,.39,.59,"wood",TRIM)
        g.box(0,L,.01,.2,3.59,3.85,"wood",TRIM)
        if j:
            g.box(0,L,.075,.14,-.51,.395,"wood","#81827d")
            for z in (.73,1.4):
                g.box(0,L,.01,.09,z,z+.065,"wood",TRIM)
            if not lod:
                for k in range(1,int(L/.112)):
                    x=k*.112
                    g.box(x-.016,x+.016,.03,.069,.79,1.4,"wood",TRIM)
        h.add(g,(*a,0),atan2(c[1]-a[1],c[0]-a[0]))
    for x,y in ((-4.56,-9.94),(-.94,-9.93),(.07,-9.61),(3.33,-9.61),(5.99,-7.04),(6,-3.34)):
        box(x-.092,x+.092,y-.092,y+.092,-.86,3.7,"wood",TRIM)
        if not lod:
            for z in (.63,1.5,3.28,3.51):
                box(x-.13,x+.13,y-.13,y+.13,z,z+.092,"wood",TRIM)
            # Braces terminate within the adjacent header, including the turn.
            targets={
                -4.56:[(-4.16,-9.96),(-4.79,-9.57)],
                -.94:[(-1.35,-9.96),(-.55,-9.98)],
                .07:[(-.34,-9.60),(.48,-9.60)],
                3.33:[(2.92,-9.60),(3.73,-9.49)],
                5.99:[(5.94,-7.44),(6.03,-6.62)],
                6:[(6.03,-3.77),(6.03,-2.91)]}
            for u,v in targets[x]:
                h.tube((x,y,3.04),(u,v,3.65),.048,n=6,slot="wood",color=TRIM)
    box(3.43,3.55,-.54,-.29,6.1,6.79,"wood",TRIM)
    for x in (-4.83,-.65):
        plane([(x,-10.36,3.89),(-2.74,-10.36,4.54),(-2.74,-7.32,4.54),(x,-7.32,3.89)])
    h.poly([(-4.83,-10.24,3.72),(-.65,-10.24,3.72),(-2.74,-10.24,4.41)],"wood",TRIM)
    for j in range(5):
        y=-10.42-j*.34
        # Left, centre and right meet a sloping walk. Lose the crossfall by the deck.
        line=[(x,y,.60-(j+1)*rise) for x,rise in ((-4.06,.186),(-2.75,.167),(-1.44,.165))]
        for a,c in zip(line,line[1:]):
            tread=[a,c,(c[0],y+.34,c[2]),(a[0],y+.34,a[2])]
            h.poly(tread,"wood","#a6a5a0")
            for k,(u,v) in enumerate(zip(tread,tread[1:]+tread[:1])):
                if k in (1,3) and u[0]==-2.75:
                    continue
                h.poly([(*u[:2],-.73),(*v[:2],-.73),v,u],"wood",TRIM)
            h.tube(a,c,.018,n=6,slot="wood",color=STONE,caps=False)
    for x in (-4.05,-1.45):
        h.tube((x,-11.8,.68),(x,-10.09,1.51),.028,n=7,slot="metal",color=GLASS)
        for j in range(6):
            h.tube((x,-11.77+j*.33,-.39+j*.17),(x,-11.77+j*.33,.7+j*.16),.018,n=6,slot="metal",color=GLASS)
    box(-4.918,-4.07,-10.08,-7.29,-.96,.58,"wood",STONE)
    box(-1.43,-.482,-10.08,-7.29,-.67,.58,"wood",STONE)
    # Slim flanking panels and the open diamond skirt
    for x in (-3.61,-1.89):
        box(x-.166,x+.166,-7.35,-7.27,.69,2.79,"wood","#777571")
        box(x-.131,x+.131,-7.38,-7.34,.74,2.74,"wood",TRIM)
        if not lod:
            box(x-.1,x+.1,-7.395,-7.37,1.83,2.65,"glass","#586266")
    if not lod:
        for a,c in zip(path[2:7],path[3:8]):
            L=hypot(c[0]-a[0],c[1]-a[1])
            g=Mesh()
            for k in range(-5,int(L/.146)+1):
                l=max(k*.146,.008)
                r=min(k*.146+.71,L-.008)
                if r-l<.03:
                    continue
                for s in (-1,1):
                    g.tube((l,.03*s,.01+s*(l-k*.146-.35)),(r,.03*s,.01+s*(r-k*.146-.35)),.014,n=4,slot="wood",color=TRIM)
            h.add(g,(*a,0),atan2(c[1]-a[1],c[0]-a[0]))
    box(-4.87,-4.73,-10.02,-7.28,3.48,3.94,"wood",TRIM)
    # Front stair rail extensions onto deck
    for x in (-4.05,-1.45):
        h.tube((x,-10.09,1.51),(x,-9.61,1.51),.029,n=7,slot="metal",color=GLASS)
        h.tube((x,-9.61,.6),(x,-9.61,1.51),.027,n=7,slot="metal",color=GLASS)
    # Low north-west corner drops rapidly toward the neighbour.
    h.v=[(x,y,min(z,-1.36-.103*max(0,y-4))) if z==FOOT and x<0 else (x,y,z) for x,y,z in h.v]
    for x in (-4.8,3.32):
        box(x-.056,x+.056,-7.38,-7.26,4.52,6.25,"wood",TRIM)
    box(-.52,-.41,-10.06,-9.62,.36,.575,"wood",TRIM)
    box(-.54,-.42,-10.05,-9.59,3.55,3.83,"wood",TRIM)
    if not lod:
        for x,y in ((-4.56,-9.94),(-.94,-9.93),(.07,-9.61),(3.33,-9.61),(5.99,-7.04),(6,-3.34)):
            for z in (1.64,2.94):
                h.lathe([(.09,z),(.148,z+.048),(.115,z+.11),(.09,z+.132)],10,(x,y),"wood",TRIM)
        for y in (-9.74,-9.9):
            h.tube((-.49,y,3.65),(-.92,y,3.04),.049,n=8,slot="wood",color=TRIM)
    m.add(h,yaw=radians(20))
