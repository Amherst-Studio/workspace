"""Red gable behind the market, Hadley.
MEASURED: 2024 3DEP, main pitch .654, wing .63, projecting west skirt.
FOUND: https://cdn5.localdatacdn.com/ma/hadley/5610352/original/Up2WxbDltU.jpg
West clapboard, louver, shuttered pair, glazed double leaf heads and right display.
INFERRED: left display, paving and roof finish. MADE UP: other elevations' openings,
service fittings and drains. See research for the roofprint discrepancy.
"""
from math import atan, pi
from mesh import Mesh

NAME = 'barn_shops_red_gable'
IDS = ['ma-108873_899353']
red, pale, shadow = '#d09285', '#ede5d8', '#492f2d'
iron, glass, slate = '#342f2a', '#42505a', '#62594f'


def build(b, lod, m, pieces):
    q = Mesh()
    west, east, south, north = -3.91, 4.71, -6.29, 1.94
    peak, ridge = 7.60, -2.64

    def roof(parent, lo, hi, left, center, right, high, pitch):
        path = [(v, high-pitch*abs(v-center)) for v in (left, center, right)]
        profile = path + [(v, z-.145) for v,z in path[::-1]]
        parent.extrude(profile, lo, hi, 'roof_asphalt', slate, caps=False)
        for x in (lo-.035, hi):
            parent.extrude(profile, x, x+.035, 'paint', pale)
        for v,z in path[::2]:
            parent.box(lo,hi,v-.04,v+.04,z-.20,z-.055,'paint',pale)
        if not lod:
            parent.tube((lo-.016,center,high-.022),(hi+.016,center,high-.022),.064,
                        n=8,slot='roof_asphalt',color='#49443f')

    roof(q,-4.24,5.04,-6.88,ridge,2.12,peak,.654)
    wing = Mesh()
    roof(wing,.94,8.16,-4.0,-1.58,2.03,5.07,.63)
    q.add(wing,yaw=pi/2)

    def opening(w, u, width, z, top, style):
        box = w.box
        a,b = u-width/2,u+width/2
        display = style == 'show'
        door = style == 'pair'
        f = -.37 if display else 0.
        if display:
            box(a,b,f+.12,.10,z+.01,top-.01,'wood',shadow)
            box(a-.08,b+.08,f-.12,.05,top+.03,top+.42,'paint',pale)
        box(a,b,f+.078,f+.105,z,top,'wood' if door else 'glass',pale if door else glass)
        for x in (a,b):
            box(x-.06,x+.06,f-.055,.115,z,top,'paint',pale)
        box(a-.065,b+.065,f-.068,.09,top,top+.105,'paint',pale)
        box(a-.09,b+.09,f-.10,.12,z-.075,z,'paint',pale)
        if style=='sash':
            for x in (a-.265,b+.265):
                box(x-.175,x+.175,-.044,.025,z,top,'wood','#f8eee3')
                if not lod:
                    for i in range(18):
                        t=z+.07+i*(top-z-.14)/18
                        box(x-.14,x+.14,-.052,-.04,t,t+.023,'wood','#e2d7cc')
        if not lod:
            # Narrow stops and a stepped outer casing.
            for edge in (a+.073,b-.073):
                box(edge-.017,edge+.017,f-.012,f+.082,z+.01,top-.01,'wood','#d8cebe')
            box(a-.085,b+.085,f-.093,f+.04,top+.093,top+.133,'paint','#faf0e4')
        if lod:
            if door:
                box(u-.023,u+.023,.016,.085,z+.01,top-.01,'paint',shadow)
                for offset in (-.61,-.22,.22,.61):
                    box(u+offset-.132,u+offset+.132,.03,.083,top-.37,top-.10,'glass',glass)
            else:
                box(a,b,f+.015,f+.084,(top+z)/2-.032,(top+z)/2+.032,'wood',pale)
                if display:
                    box(u-.03,u+.03,f+.003,f+.075,z,top,'wood',pale)
            return
        if door:
            for side in (-1,1):
                x=u+side*width/4
                box(x-.414,x+.414,.044,.085,z+.019,top-.019,'wood','#e1dacc')
                for dx in (-.19,.19):
                    box(x+dx-.134,x+dx+.134,.015,.05,top-.365,top-.10,'glass','#383934')
                for t in (.12,.89):
                    box(x-.318,x+.318,.02,.05,z+t,z+t+.65,'wood',pale)
                for t in (.21,1.67):
                    r=x+side*.372
                    box(r-.021,r+.021,-.004,.056,t,t+.105,'metal',iron)
                h=u+side*.094
                box(h-.034,h+.034,-.044,.06,.81,1.22,'metal',iron)
                w.tube((h,-.065,.84),(h,-.065,1.19),.024,slot='metal',color=iron)
            box(u+.14,u+.23,-.012,.055,1.39,1.48,'metal',iron)
            w.tube((u+.185,-.034,1.435),(u+.185,-.01,1.435),.029,slot='metal',color='#b7aa84')
            box(u-.014,u+.014,.007,.05,z,top,'paint',shadow)
            return
        mid=(top+z)/2
        box(a,b,f+.006,f+.082,mid-.04,mid+.04,'wood',pale)
        for i in range(1,6 if display else 3):
            x=a+width*i/(6 if display else 3)
            box(x-.014,x+.014,f+.024,f+.074,z,top,'paint',pale)
        for t in ((mid+top)/2,(mid+z)/2):
            box(a,b,f+.03,f+.069,t-.014,t+.014,'paint',pale)
        if display:
            for x in (a+.28,b-.28):
                w.extrude([(-.38,z-.08),(0,z-.39),(0,z-.08)],x-.045,x+.045,'wood',pale)

    def wall(x,y,yaw,start,end,cap,rows,apex=None,tint=red):
        w=Mesh()
        w.box(start,end,0,.19,-1.2,-.07,'concrete','#80786b',skip='lrdu')
        def fill(a,b,l,h):
            if b<=a or h<=l:
                return
            if not apex:
                w.poly([(a,0,l),(b,0,l),(b,0,h),(a,0,h)],'clapboard',tint)
                return
            # Clip each horizontal course at the underside of both rakes.
            u,H,p=apex
            a,b=max(a,u-(H-l)/p),min(b,u+(H-l)/p)
            if a>=b:
                return
            breaks=sorted({a,b,*[v for v in (u-(H-h)/p,u,u+(H-h)/p) if a<v<b]})
            for left,right in zip(breaks,breaks[1:]):
                pts=[(left,0,l),(right,0,l)]
                for v in (right,left):
                    t=min(h,H-p*abs(v-u))
                    if t>l+.0001:
                        pts.append((v,0,t))
                if len(pts)>2:
                    w.poly(pts,'clapboard',tint)
        bottom=-.07
        for z,top,windows in rows:
            fill(start,end,bottom,z)
            cursor=start
            for u,width,style in windows:
                fill(cursor,u-width/2,z,top)
                opening(w,u,width,z,top,style)
                cursor=u+width/2
            fill(cursor,end,z,top)
            bottom=top
        fill(start,end,bottom,apex[1] if apex else cap)
        for u in (start,end-.116):
            w.box(u-.012,u+.128,-.034,.045,-.08,cap,'paint',pale,skip='d')
        q.add(w,(x,y,0),yaw)

    wall(west,0,-pi/2,-north,-south,4.43,[
        (.045,2.21,[(2.64,1.72,'pair')]),
        (4.05,5.20,[(1.18,.77,'sash'),(4.10,.77,'sash')])],
        (-ridge,peak-.145,.654))
    front=Mesh()
    for u in (-.04,5.02):
        opening(front,u,1.89,.84,2.24,'show')
    front.extrude([(-1.18,3.23),(.03,3.68),(.03,3.55),(-1.18,3.10)],
                  -1.88,6.26,'roof_asphalt',slate)
    front.box(-1.89,6.27,-1.22,-1.15,3.04,3.20,'paint',pale)
    front.box(2.38,2.9,-.072,.01,6.15,6.92,'wood',pale)
    front.box(2.44,2.84,-.093,-.07,6.21,6.85,'metal',iron)
    if not lod:
        for u in (-1.90,6.28):
            front.extrude([(-1.165,3.225),(0,3.67),(0,3.49),(-1.165,3.05)],
                          u-.026,u+.026,'paint',pale)
        for i in range(8):
            z=6.235+.076*i
            front.box(2.45,2.83,-.125,-.09,z,z+.04,'metal','#b9ae9c')
        for u in (1.47,3.81):
            front.box(u-.06,u+.06,-.12,.03,1.94,2.21,'metal',iron)
            front.box(u-.074,u+.074,-.235,-.095,1.9,2.12,'lit_glass','#ead6ae')
            front.box(u-.097,u+.097,-.26,-.08,2.12,2.17,'metal',iron)
            front.tube((u,-.17,2.17),(u,-.17,2.26),.105,.025,slot='metal',color=iron)
    # Sloping walk to the west path, no lip at the paired leaves.
    front.extrude([(-2.05,-.036),(-.32,.041),(.13,.045),(.13,-.38),(-2.05,-.38)],
                  1.53,3.75,'concrete','#aea595')
    q.add(front,(west,0,0),-pi/2)
    wall(east,0,pi/2,south,north,4.39,[
        (1.12,2.18,[(-4.42,1.12,'plain'),(-.44,1.12,'plain')]),
        (3.86,5.01,[(-2.64,.86,'sash')])],(ridge,peak-.145,.654),'#c7887e')
    wall(0,south,0,west,east,peak-.145-.654*(ridge-south),[
        (.92,2.26,[(-2.66,1.,'plain'),(-.68,1.,'plain'),(2.63,1.54,'plain')]),
        (3.41,4.56,[(-2.66,.85,'plain'),(2.62,.85,'plain')])])
    wall(0,north,pi,-east,-west,peak-.145-.654*(north-ridge),[])
    wall(-1.90,0,-pi/2,-7.92,-1.90,5.07-.145-.63*3.48,[
        (.86,2.03,[(-6.26,1.32,'plain'),(-3.52,.97,'plain')])])
    wall(3.70,0,pi/2,1.89,7.92,5.07-.145-.63*2.12,[
        (1.48,2.34,[(5.1,1.35,'plain')])],tint='#cb8b80')
    wall(0,7.92,pi,-3.70,1.90,2.61,[(1.14,2.23,[(-1.85,1.23,'plain')])],
         (-1.58,4.925,.63))
    if not lod:
        q.box(-1.37,-.64,7.90,8.01,1.14,1.83,'metal_panel','#696763')
        for i in range(9):
            q.box(-1.32,-.69,8.,8.05,1.2+.066*i,1.23+.066*i,'metal',iron)
        q.box(4.69,4.87,.43,.99,.68,1.48,'metal_panel','#797873')
        for y in (.53,.86):
            q.tube((4.79,y,-.36),(4.79,y,.7),.032,slot='metal',color=iron)
        for x in (-3.76,4.56):
            for z in (.44,2.73,4.14):
                q.box(x-.075,x+.075,-6.45,-6.28,z,z+.044,'metal','#c9c0af')
            q.tube((x,-6.38,-.22),(x,-6.38,4.27),.055,color=pale)
            q.tube((x,-6.38,4.27),(x,-6.88,4.69),.055,color=pale)
    m.add(q,yaw=atan(.053))
