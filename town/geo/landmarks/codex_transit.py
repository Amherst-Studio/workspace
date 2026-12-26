"""UMass Transit garage.
MEASURED rotated outline, stepped flat decks, exhaust and skylight centres.
FOUND pale ribbed panels, yellow guards, four open bays and blue door
https://www.flickr.com/photo.gne?id=44152244704
White membrane and northern cover in https://www.arcgis.com/home/webmap/viewer.html
INFERRED open bays face east across the bus apron, office in chamfered wing.
MADE UP office glazing, service elevations, equipment details and canopy structure.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (turned, face, wall, W, q, bx, lamp, plant,
                               louvre, downpipe, shade)

NAME = 'codex_transit'
IDS = ['toa-4549']
PANEL = '#c7c9c6'
CAP = '#9da6a3'
NAVY = '#081427'
YELLOW = '#af8518'


def bay(f, x, w, h, lod, opened):
    a, b = x-w/2, x+w/2
    depth = 3.8 if opened else .24
    q(f,a,b,.12,h,-depth,'#201f1d' if opened else '#aeaead','metal_panel')
    if lod:
        q(f,a,b,.12,h,.02,'#343538' if opened else '#999c9c','metal')
        return
    for u in (a,b):
        bx(f,u-.05,u+.05,-depth,.025,.1,h,'#727677','metal')
    bx(f,a,b,-depth,0,h-.08,h+.026,'#60605a','metal')
    for u in (a+.08,b-.08):
        bx(f,u-.044,u+.044,-.22,.042,.14,h-.07,'#474f52','metal')
        if opened:
            bx(f,u-.063,u+.063,-.08,.075,.15,1.27,YELLOW,'paint')
        else:
            bx(f,u-.13,u+.13,0,.16,.24,.93,'#343638','paint')
    if opened:
        q(f,a,b,.7,.86,-depth+.04,'#b99b43','paint')
        for u in (a+1.3,b-1.3):
            q(f,u-.32,u+.32,3.18,3.26,-depth+.06,'#ffe09b','lit_glass')
        bx(f,a,b,-depth,.08,.03,.12,'#69675f','concrete')
        for u in (a+1,b-1):
            bx(f,u,u+.08,-depth,0,.12,.14,'#af9644','paint')
            bx(f,u,u+.6,-3,-2.7,h-.24,h-.15,'#e6d9b6','lit_glass')
    else:
        for i in range(1,9):
            q(f,a,b,h*i/9,h*i/9+.035,-.21,CAP,'metal')
        for i in range(4):
            u = a+.18+i*w/4
            q(f,u,u+w/4-.36,1.94,2.32,-.18,NAVY,'glass')


def landing(f):
    for j in range(4):
        d=1.9+.32*j
        z=.608-.152*j
        bx(f,2.41,4.89,d,d+.32,-.42,z,'#b7b4a9','concrete','bd')
        bx(f,2.42,4.88,d+.27,d+.325,z,z+.012,'#767572','metal')
    for x,edge in [(2.46,1.06),(4.84,6.24)]:
        a,b=sorted((x,edge))
        for u,d,z in [(edge,.08,.76),(edge,1.84,.76),(x,1.84,.76),(x,3.11,.16)]:
            bx(f,u-.068,u+.068,d-.07,d+.07,z-.02,z+.04,CAP,'metal')
            f.tube((u,-d,z),(u,-d,z+.98),.036,n=8,color=NAVY)
        for h in (.51,.98):
            for p,r in [((edge,-.08,.76+h),(edge,-1.84,.76+h)),
                        ((a,-1.84,.76+h),(b,-1.84,.76+h)),
                        ((x,-1.84,.76+h),(x,-3.11,.16+h))]:
                f.tube(p,r,.033,n=8,color=NAVY)
        bx(f,a,b,.75,.93,3.109,3.17,'#f6ecc6','lit_glass')
    bx(f,2.68,4.62,.08,.91,.76,.78,'#434543','paint')
    bx(f,4.77,4.91,0,.084,1.92,2.16,'#323941','metal')
    q(f,4.8,4.88,2.07,2.1,.091,'#89ad80','paint')


def surround(f,o):
    a,b,z,h=o['x0'],o['x1'],o['z0'],o['z1']
    for x in (a,b):
        bx(f,x-.052,x+.052,-.16,.06,z+.009,h-.006,NAVY,'metal')
    bx(f,a-.07,b+.07,-.15,.092,h,h+.085,NAVY,'metal','bd')
    if o.get('door'):
        bx(f,a,b,-.38,.116,z,z+.032,CAP,'metal','bd')
        for x in ([a+.15,b-.41] if b-a>1.5 else [a+.15]):
            bx(f,x,x+.26,-.35,-.26,h-.144,h-.065,CAP,'metal')
            f.tube((x+.14,.26,h-.08),(x+.32,.19,h+.02),.015,n=6,color=CAP)
        bx(f,a+.07,b-.07,-.35,-.327,z+.04,z+.19,'#65717a','metal')
    else:
        x=(a+b)/2
        bx(f,x-.032,x+.032,-.2,-.125,z+.008,h-.008,NAVY,'metal')


def draw(m,b,lod,pieces):
    R = [(4.9,-38.7),(4.9,-40),(5.7,-40.9),(7.3,-40.9),(7.3,-45.9),
         (19.6,-45.9),(24.8,-41),(24.8,-29.1),(30.9,-29.1),(30.9,5.4),
         (23.5,5.4),(23.5,33.6),(-2.2,33.6),(-2.2,46.5),(-10.2,46.5),
         (-10.2,53.9),(-25.2,53.9),(-25.2,-38.7)]
    for i,p in enumerate(R):
        office = i < 7
        top = 4.14 if office else 5.71
        def side(f,L):
            ops = []
            gates = []
            if i == 8:
                gates = [(5.7+8*j,7.12,3.95) for j in range(4)]
                ops.append(W(.73,1,.19,2.29,door=True,leaf=NAVY,head=None))
            if i in (11,13,15,17):
                gates = [(x,4.45,4.38) for x in
                         {11:[4,9.8,15.6,21.4],13:[4],15:[4,10],17:[4,10,16,22]}[i]]
            if i in (4,5,6):
                for x in {4:[1.9,5,8.1,10.8],5:[1.45,5.85],6:[2,5,8.6]}[i]:
                    ops.append(W(x,2.14,1.41,3.12,bars=(1,0),frame=NAVY,head=None))
                if i==5:
                    ops.append(W(3.65,1.94,.76,2.86,door=True,leaf=NAVY,head=None))
                    bx(f,1,6.3,0,1.8,3.17,3.4,CAP,'metal')
                    bx(f,1,6.3,0,1.9,-.9,.76,'#a6a498','concrete')
            if i in (10,16,17):
                ops.append(W(L-2,1.04,.14,2.24,door=True,leaf=NAVY,head=None))
                if not lod:
                    lamp(f,L-1,2.7)
                    louvre(f,L-4.8,1.8,2.6,3.7)
            # Cut the full-height vehicle openings independently of the office windows.
            last = 0
            for x,w,h in gates:
                a,c = x-w/2,x+w/2
                if i==8 and last==0:
                    wall(f,a,-1.2,top,PANEL,ops,lod,'metal_panel')
                else:
                    q(f,last,a,-1.2,top,0,PANEL,'metal_panel')
                q(f,a,c,h,top,0,PANEL,'metal_panel')
                bay(f,x,w,h,lod,i==8)
                last = c
            if gates:
                if i==17:
                    face(f,(last,0),(L,0),lambda g,length: wall(
                        g,length,-1.2,top,PANEL,[W(length-2,1.04,.14,2.24,door=True,
                                                    leaf=NAVY,head=None)],lod,'metal_panel'))
                else:
                    q(f,last,L,-1.2,top,0,PANEL,'metal_panel')
            else:
                wall(f,L,-1.2,top,shade(PANEL,1-.017*(i%3)),ops,lod,'metal_panel')
            bx(f,0,L,-.08,.075,top-.05,top+.14,CAP,'metal','blr')
            if lod:return
            for o in ops:surround(f,o)
            if i==5:landing(f)
            if i==8:
                # Solid personnel door and call station on the first pier.
                bx(f,.42,1.04,-.35,-.322,1.025,2.13,NAVY,'metal')
                bx(f,1.36,1.48,0,.07,1.45,1.62,'#713e31','metal')
                bx(f,.16,1.29,0,.48,-.4,.19,'#a7a397','concrete')

                for x in [1.8,9.7,17.7,25.7,33.7]:
                    f.tube((x,-.16,-.1),(x,-.16,1.28),.56,n=12,slot='paint',color=YELLOW)
                lamp(f,1.39,2.68)
            if i==16:
                for x in range(4,92,8):
                    downpipe(f,x,top)
                    if x%16==4:louvre(f,x+2,2,3.2,4.42)
            for j in range(1,int(L/.58)):
                x=j*.58
                z=max([h for c,w,h in gates if abs(c-x)<w/2+.04]+
                      [o['z1'] for o in ops if o['x0']-.05<x<o['x1']+.05]+[.05])
                q(f,x,x+.024,z,top-.06,.012,'#9da6a6','metal')
        face(m,p,R[(i+1)%len(R)],side)

    def deck(r,z):
        m.poly([(x,y,z) for x,y in r],'roof_membrane','#d6d6ce')
    deck(R[:8]+[(4.9,-29.1)],4.14)
    deck([(-25.2,-38.7),(4.9,-38.7),(4.9,-29.1)]+R[7:],5.71)
    for a,c in [((4.9,-38.7),(4.9,-29.1)),((4.9,-29.1),(24.8,-29.1))]:
        face(m,a,c,lambda f,L:q(f,0,L,4.14,5.71,0,PANEL,'metal_panel'))
    m.box(-2.2,23.5,15,33.6,5.71,7.04,'metal_panel',PANEL,'du')
    m.box(7,23.5,8.6,15,5.71,7.04,'metal_panel',PANEL,'dub')
    deck([(-2.2,15),(7,15),(7,8.6),(23.5,8.6),(23.5,33.6),(-2.2,33.6)],7.04)
    for x,y in [(-17.8,v) for v in (-20.2,-3.2,14.2,34.8)]+[(-6,34.5),(-5.5,21.5),
                (-6.8,6.2),(1.5,-5),(2,-20.2),(18.2,-20.2),(18.8,-3.2)]:
        w=3.4 if x<-10 else 2.2
        m.box(x-w,x+w,y-.72,y+.72,5.68,6.32,'metal',CAP,'d')
        if not lod:
            for j in range(5):
                a=x-w+.1+j*w*.4
                m.box(a,a+w*.4-.18,y-.6,y+.6,6.32,6.45,'glass','#636f71','d')
    for x in (2.5,7.8,11.8,17.5):
        m.box(x-.85,x+.85,19,24,7,7.61,'metal',CAP,'d')
        if not lod:
            for y in range(20,24):
                m.box(x-.7,x+.7,y-.4,y+.4,7.61,7.68,'glass','#586466','d')
    plant(m,19.5,27.5,7.03,2.4,3,2.4,lod)
    plant(m,-.8,-34,5.7,2,2,1.5,lod)
    if not lod:
        for x,v in [(-12,40),(13,7)]:
            m.box(x,x+.64,-26,v,5.714,5.74,'roof_membrane','#545957','d')
        for x,y,w in [(-18,t,7) for t in (-20,-3,14,35)]+[(2,-20,5),(18,-20,5),(18,-3,5)]:
            m.box(x-w/2,x+w/2,y+1,y+1.5,5.714,5.74,'roof_membrane','#565956','d')
    # The aerial shows a separate roof over the northern apron.
    m.box(-2.1,24,33.7,46.2,5.27,5.58,'metal_panel','#d2d1cc')
    for x in (-1.8,4.5,10.9,17.3,23.7):
        for y in (34.1,45.7):
            m.box(x-.13,x+.13,y-.13,y+.13,-.6,5.27,'metal',CAP)
        if not lod:m.box(x-.08,x+.08,33.7,46.2,5.58,5.65,'metal',CAP)


draw.angle=17.14
build=turned(draw)
