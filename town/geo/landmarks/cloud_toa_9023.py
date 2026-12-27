"""Northampton red gable. Measured successive ridges and porch.
Found north and west elevations on https://gis.amherstma.gov/images/cards/1158.pdf
Inferred low garage from sketch. Invented east recess and south door treatment.
"""
NAME = "northampton_vermilion"
IDS = ["toa-9023"]
WALL, TRIM, ROOF = "#cb4736", "#ece8df", "#835e50"
GLASS, DOOR, STONE = "#3a3430", "#ede6d9", "#706864"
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

    def gable(l,r,mid,y0,y1,eave,peak):
        for x in (l,r):
            plane([(x,y0,eave),(mid,y0,peak),(mid,y1,peak),(x,y1,eave)])
    gable(-4.34,4.06,-.14,-10.59,-.72,4.37,8.53)
    for y,s in [(-10.35,1),(-.89,-1)]:
        h.poly([(-4.04,y,4.33),(3.76,y,4.33),(3.76,y,4.52),(-.14,y,8.38),(-4.04,y,4.52)][::s],"clapboard",WALL)
    wall((-4.04,-10.35),(3.76,-10.35),4.33,[(1.55,.32,.96,2.1,"door"),(3.55,1.13,.86,1.52),(5.74,1.13,.96,1.52)],.25)
    for x in (-1.12,.57):
        box(x-.48,x+.48,-10.43,-10.33,4.59,6.33,"wood",TRIM)
        box(x-.394,x+.394,-10.46,-10.42,4.68,6.24,"glass",GLASS)
        for z in (5.47,5.86):
            box(x-.39,x+.39,-10.49,-10.45,z,z+.034,"wood",TRIM)
    for x in (-.49,1.7):
        box(x-.62,x+.62,-10.51,-10.37,2.753,2.84,"wood",TRIM)
    wall((3.76,-10.35),(3.76,-.89),4.55,[(x,.99,.87,1.77) for x in (1.45,4.48,5.58,8.04)],.21)
    wall((-4.04,-.89),(-4.04,-10.35),4.55,[(x,1.04,.87,1.56) for x in (1.42,3.95,7.94)],.23)
    wall((3.76,-.89),(-4.04,-.89),4.33,[],.22)
    # Small projecting hood and fenced stoop
    gable(-4.03,-.91,-2.47,-12.54,-10.34,3.01,4.51)
    h.poly([(-3.87,-12.37,2.88),(-1.07,-12.37,2.88),(-2.47,-12.37,4.34)],"wood",TRIM)
    box(-3.86,-1.09,-12.4,-10.36,.01,.3,"concrete","#968f84")
    for x in (-3.74,-1.2):
        box(x-.074,x+.074,-12.36,-12.2,.26,3.05,"wood",TRIM)
        box(x-.055,x+.055,-12.22,-10.36,1,1.08,"wood",TRIM)
        if not lod:
            for j in range(13):
                y=-12.12+.14*j
                box(x-.036,x+.036,y,y+.069,.3,1,"wood",TRIM)
            for z in (.33,2.78):
                box(x-.115,x+.115,-12.39,-12.17,z,z+.15,"wood",TRIM)
    # Paired west dormers, independent from the smaller rear gable
    for y in (-7.71,-3.85):
        wall((3.42,y-.71),(3.42,y+.71),5.94,[(.71,5.18,.76,.6)],5.03)
        h.poly([(3.42,y-.71,5.94),(3.42,y+.71,5.94),(3.42,y,6.77)],"clapboard",WALL)
        for s in (-1,1):
            plane([(3.6,y,6.92),(3.6,y+s*.88,5.96),(2.22,y+s*.88,5.96),(1.31,y,6.92)])
            h.poly([(2.17,y+s*.71,5.98),(3.42,y+s*.71,4.83),(3.42,y+s*.71,5.98)][::-s],"clapboard",WALL)
    box(-.44,.28,-6.42,-5.73,7.65,9.08,"brick","#814b3f")
    gable(-2.36,3.31,.45,-.91,9.25,3.42,6.17)
    wall((3.07,-.89),(3.07,9.05),3.56,[(u,.81,.79,1.44) for u in (1.38,3.84,6.91)],-.04)
    wall((-2.11,9.05),(-2.11,-.89),3.56,[(2.43,.89,.87,1.41),(7.44,.27,.93,2.1,"door")],.12)
    h.poly([(3.07,9.05,3.45),(-2.11,9.05,3.45),(.45,9.05,6.04)],"clapboard",WALL)
    wall((3.07,9.05),(-2.11,9.05),3.51,[],.11)
    plane([(-4.15,-.91,3.27),(-1.98,-.91,3.92),(-1.98,3.19,3.92),(-4.15,3.19,3.27)])
    box(-3.98,-2.12,-.88,3.06,-.36,.23,"wood",STONE)
    for y in (-.72,2.91):
        box(-3.97,-3.81,y-.08,y+.08,.23,3.24,"wood",TRIM)
    plane([(-2.31,8.76,3),(3.9,8.76,3),(3.9,12.56,2.19),(-2.31,12.56,2.19)])
    for x,s in ((-2.11,-1),(3.71,1)):
        h.poly([(x,9.05,FOOT),(x,12.34,FOOT),(x,12.34,2.15),(x,9.05,2.84)][::s],"clapboard",WALL)
    wall((3.71,12.34),(-2.11,12.34),2.13,[], -.51)
    for x in (-.53,2.13):
        box(x-1.22,x+1.22,12.34,12.41,-.74,1.61,"wood","#8c392e")
        for j in range(4):
            box(x-1.18,x+1.18,12.41,12.47,-.7+j*.56,-.18+j*.56,"wood",WALL)
    wall((3.08,9.05),(3.71,9.05),2.82,[],.02)
    # The small eastern projection and the covered side approach
    for p,q in [((-4.04,-2.69),(-4.9,-2.69)),((-4.9,-2.69),(-4.9,-4.69)),((-4.9,-4.69),(-4.04,-4.69))]:
        wall(p,q,3.57,[(1,1.05,.79,1.43)] if p[0]==q[0] else [],.19)
    plane([(-5,-4.8,3.62),(-4,-4.8,3.99),(-4,-2.59,3.99),(-5,-2.59,3.62)])
    box(-3.64,-2.39,3.06,3.4,-.54,.035,"wood",STONE)
    box(-3.64,-2.39,3.4,3.72,-.55,-.16,"wood",STONE)
    # Shallow garage thresholds taper to the crossfall along edge 3
    for x,levels in ((-.53,(-.80,-.78,-.76)),(2.13,(-.76,-.76,-.78))):
        for j in (0,1):
            l=x+(j-1)*1.22
            r=l+1.22
            a=(l,12.4,-.72)
            c=(r,13.31,levels[j+1])
            h.poly([a,(r,12.4,-.72),c],"concrete",STONE)
            h.poly([a,c,(l,13.31,levels[j])],"concrete",STONE)
        for u in (x-1.22,x+1.22):
            box(u-.04,u+.04,12.36,12.5,-.73,1.69,"wood","#803834")
    for x,y in ((-3.74,-12.31),(-1.2,-12.31)):
        h.tube((x,y,2.45),(x+(.41 if x<-2 else -.41),y,2.89),.051,n=7,slot="wood",color=TRIM)
    if not lod:
        for x in (-.49,1.7):
            for dx in (-.22,0,.22):
                box(x+dx-.012,x+dx+.012,-10.328,-10.29,1.94,2.65,"wood",TRIM)
        for x in (-1.12,.57):
            box(x-.013,x+.013,-10.48,-10.454,5.51,6.23,"wood",TRIM)
        for x in (-4.13,3.85):
            h.tube((x,-1.08,-.23),(x,-1.08,4.36),.056,n=8,slot="metal",color="#7b4739")
    m.add(h,yaw=radians(187.7))
