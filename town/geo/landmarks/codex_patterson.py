"""Patterson House, UMass Southwest.
MEASURED ring, USGS 2015 deck 14.1, raised stair heads 15.25 and 16.7.
FOUND alternating lights, stepped concrete skirt, buff sills and brown brick
https://www.umass.edu/living/sites/default/files/2025-04/2023_P~2.JPG
Pale membrane and paths in MassGIS 2025.
INFERRED entry at northeast stair, repeating module and grades.
MADE UP unseen elevations, hardware, vents and flashing. See research.
"""
import math
from mesh import Mesh

NAME = 'codex_patterson'
IDS = ['toa-10268']
BRICK = ('#8d7a7c', '#8a777a', '#907d7f')
CAST = '#d3d3cf'
SILL = '#b59389'
FRAME = '#413a34'
GLASS = ('#263236', '#283639', '#1c282d', '#354044')
MEM = '#c6c6c4'
PATH = '#ecebe5'
DETAIL = True


def panel(m, a, b, z, h, slot, color, y=0):
    m.poly([(a,y,z),(b,y,z),(b,y,h),(a,y,h)], slot, color)


def light(m, x, width, z, h, k, lod, detail, sill=SILL, frame=FRAME):
    a,b = x-width/2,x+width/2
    color = GLASS[k%4]
    if lod:
        panel(m,a,b,z,h,'glass',color,-.025)
        return
    # Four reveals and a recessed sash. Only near-grade bars need returns.
    for pts in [[(a,0,z),(a,.18,z),(a,.18,h),(a,0,h)],
                [(b,.18,z),(b,0,z),(b,0,h),(b,.18,h)],
                [(a,0,h),(a,.18,h),(b,.18,h),(b,0,h)]]:
        m.poly(pts,'brick',BRICK[1])
    panel(m,a,b,z,h,'glass',color,.18)
    if detail:
        m.box(a-.03,b+.03,-.085,.18,z-.097,z,"stone",sill,skip="b")
    else:
        panel(m,a,b,z-.097,z,"stone",sill,-.06)
        m.poly([(a,-.06,z),(b,-.06,z),(b,.18,z),(a,.18,z)],"stone",sill)
    if detail:
        bars = [(a,a+.045,z,h),(b-.045,b,z,h),(a+.045,b-.045,h-.045,h),
                (a+.045,b-.045,z,z+.045)]
    else:
        bars = []
    if width>1:
        u = x+(.17 if k%2 else -.17)*width
        bars.append((u-.024,u+.024,z+.045,h-.045))
    for l,r,d,t in bars:
        if detail:
            m.box(l,r,.09,.175,d,t,'metal',frame,skip=("bdul" if l==a else "bdur" if r==b else "blru" if t==h else "blrd" if d==z else "bdu"))
        else:
            panel(m,l,r,d,t,'metal',frame,.13)
    if k%5 in (1,3,4):
        panel(m,a+.045,b-.045,h-(.23,.55,.76)[k%3],h-.045,'glass','#84918b',.16)
    if detail:
        m.box(a-.045,b+.045,-.025,.035,h,h+.062,'metal',frame,skip="bd")


def entry(m,x,z,lod,detail,main):
    a,b=x-1.55,x+1.55
    panel(m,a,b,z,z+2.68,'glass',GLASS[2],.28 if not lod else -.04)
    if lod:
        return
    m.box(a-.35,b+.35,-1.25,.31,z+2.68,z+2.91,'concrete',CAST,skip="b")
    m.box(a-.3,b+.3,-1.34,.3,z-.32,z,'concrete','#999789',skip="b")
    for l,r in [(a-.12,a),(b,b+.12)]:
        m.box(l,r,-.08,.31,z,z+2.68,'concrete',CAST,skip="b")
    for u in (a,x-.97,x,x+.97,b):
        m.box(u-.04,u+.04,.13,.27,z,z+2.1,'metal',FRAME,skip='bdu')
    m.box(a,b,.12,.27,z+2.1,z+2.2,'metal',FRAME,skip='blr')
    if detail:
        hardware(m,x,z,main)


def facade(m, ring, i, roof, lod, rows, door=None, concrete=False, detail=False,
           brick=BRICK, cast=CAST, sill=SILL, frame=FRAME, grade=0):
    """Rows are (band bottom, band top, [(centre,width,sill,head)], plinth width).
    Positive local Y is inside. Keep a single uninterrupted plane at distance.
    """
    a,b=ring[i],ring[(i+1)%len(ring)]
    L=math.dist(a,b)
    f=Mesh()
    skin='concrete' if concrete else 'brick'
    tint=cast if concrete else brick[i%3]
    if lod:
        panel(f,0,L,-1.2,roof,skin,tint)
    for j,(z,h,ops,base) in enumerate(rows):
        if not lod and base:
            panel(f,0,base,z,h,'concrete',cast)
        prev=base
        for k,(x,w,d,t) in enumerate(ops):
            l,r=x-w/2,x+w/2
            assert l>=prev-.001 and r<=L+.001 and z<=d<t<=h+.001,(i,j,x,w,d,t,L,z,h)
            if not lod:
                for u,v,g,q in [(prev,l,z,h),(l,r,z,d),(l,r,t,h)]:
                    if v-u>.002 and q-g>.002:
                        panel(f,u,v,g,q,skin,tint)
            prev=r
            if door and abs(d-door[0])<.01 and w==3.1:
                entry(f,x,d,lod,detail,door[1])
            else:
                light(f,x,w,d,t,k+3*j+i,lod,detail and d<4+grade,sill,frame)
        if not lod and L-prev>.002 and i==45 and j<3:
            panel(f,prev,L,z,h,"concrete","#87867b")
        elif not lod and L-prev>.002:
            panel(f,prev,L,z,h,skin,tint)
    if not lod:
        f.box(0,L,-.035,.14,roof,roof+.105,'metal','#aaa79d',skip='lrd')
    if not lod and detail and door and door[1]:
        zdoor=door[0]
        # Lower approach beside the level landing. Pair of handrails.
        for j in range(4):
            y=-1.34-j*.31
            f.box(L/2-1.43,L/2+1.43,y-.31,y,zdoor-.94,zdoor-.15*(j+1),'concrete','#a9a69c',skip='bd')
        for x in (L/2-1.31,L/2+1.31):
            for y,g in [(-1.12,0),(-2.46,-.6)]:
                f.tube((x,y,zdoor+g),(x,y,zdoor+g+.92),.032,n=8,slot='metal',color=FRAME)
            f.tube((x,-1.12,zdoor+.92),(x,-2.46,zdoor+.32),.036,n=8,slot='metal',color=FRAME)
    if not lod and detail and concrete and not door and L>5:
        grille(f,L*.5,grade+.46)
    m.add(f,(*a,0),math.atan2(b[1]-a[1],b[0]-a[0]))


def path(m,a,b,z):
    u=Mesh()
    u.poly([(0,-.47,z),(math.dist(a,b),-.47,z),(math.dist(a,b),.47,z),(0,.47,z)],'roof_membrane',PATH)
    m.add(u,(*a,0),math.atan2(b[1]-a[1],b[0]-a[0]))


def vent(m,x,y,z):
    m.box(x-.54,x+.54,y-.48,y+.48,z-.07,z+.16,'metal_panel','#969892',skip='d')
    m.tube((x,y,z+.16),(x,y,z+.58),.28,n=8,slot='metal',color='#706e66')
    m.tube((x,y,z+.58),(x,y,z+.83),.49,.39,n=8,slot='metal',color=PATH)


def build(b,lod,m,pieces):
    ring=b['ring']
    m.poly([(x,y,14.1) for x,y in ring],'roof_membrane',MEM)
    for start,end,top in [(1,4,15.25),(23,26,15.25),(31,34,16.72),(53,56,16.72)]:
        pts=ring[start:end+1]
        m.poly([(x,y,top) for x,y in pts],'roof_membrane',MEM)
        a,c=pts[-1],pts[0]
        m.poly([(*a,14.1),(*c,14.1),(*c,top),(*a,top)],'concrete',CAST)
    if not lod:
        for a,c in [((7.8,-35),(3.1,44)),((-14,-36.3),(7.3,-35)),((-14,43),(2.65,44)),
                    ((-12,-36.7),(-11.7,-31)),((-13,43.5),(-13.3,48))]:
            path(m,a,c,14.13)
        for x,y in [(3,-33),(10,-9),(-2,41),(4,39),(-11,48)]:
            vent(m,x,y,14.1)
    # End wings run across the hillside. Narrow/wide pairs swap phase every floor.
    counts={11:6,15:1,21:6,28:16,35:7,39:1,45:14,51:2,58:16}
    entries={2:(5.04,True),24:(-.09,False),32:(-.08,False),54:(4.99,False)}
    for i,a in enumerate(ring):
        L=math.dist(a,ring[(i+1)%len(ring)])
        top=15.25 if i in (1,2,3,23,24,25) else 16.72 if i in (31,32,33,53,54,55) else 14.1
        rows=[]
        grade=4.8 if i in (8,48,51,58) else -.25
        door=entries.get(i)
        if door:
            d=door[0]
            rows=[(-1.2,d+3,[(L/2,3.1,d,d+2.68)],0)]
            last=d+3
            while top-last>3.0:
                rows.append((last,last+2.98,[(L/2,2.7,last+.42,last+2.45)],0))
                last+=2.98
            rows.append((last,top,[],0))
        elif i in counts:
            n=counts[i]
            for j in range(5):
                z=-1.2 if not j else -.93+j*3
                h=z+3 if j in (1,2,3) else (top if j==4 else 2.07)
                base=0
                if i==45 and j<3:
                    base=L*(4+4*j)/14
                elif i in (51,58) and j<2:
                    base=L
                ops=[]
                for k in range(n):
                    pitch=L/n
                    x=(k+.5)*pitch
                    if (i==45 and base and x>=base) or (i!=45 and x<base):continue
                    side=1 if (k+j)%2==0 else -1
                    for u,w in sorted([(x-side*pitch*.153,1.77),(x+side*pitch*.339,.57)]):
                        ops.append((u,w,.07+3*j,1.69+3*j))
                rows.append((z,h,ops,0))
                if i==45 and j<3:
                    # Recessed retaining bays under the stepped brick edge.
                    if not lod:
                        f=Mesh()
                        f.box(base,L-.045,-.68,.1,h-.28,h,"concrete",CAST,skip="b")
                        for u in (base+.68,base+3.99):
                            panel(f,u,u+2.61,h-1.28,h-.29,"glass",GLASS[2],-.03)
                            for dx in (.85,1.72):
                                f.box(u+dx,u+dx+.055,-.12,-.03,h-1.28,h-.29,"metal",FRAME,skip="bdu")
                        for u in (base+.35,base+3.65):
                            f.box(u,u+.28,-.62,.06,z,h-.28,"concrete",CAST,skip="bdu")
                        c=ring[i+1]
                        m.add(f,(*a,0),math.atan2(c[1]-a[1],c[0]-a[0]))
        else:
            rows=[(-1.2,top,[],0)]
        facade(m,ring,i,top,lod,rows,door,i not in counts,DETAIL,grade=grade)


def hardware(m,x,z,main):
    alloy='#bab8ac'
    dark='#373a39'
    for side in (-1,1):
        a,b=sorted([x+side*.045,x+side*.927])
        for bottom,top in [(.015,.19),(.82,.91),(2.01,2.095)]:
            m.box(a,b,.11,.26,z+bottom,z+top,'metal',alloy,skip='blr')
        u=x+side*.155
        for h in (.81,1.37):
            m.tube((u,.14,z+h),(u,.005,z+h),.021,n=6,slot='metal',color=alloy)
        m.tube((u,.005,z+.79),(u,.005,z+1.39),.022,n=8,slot='metal',color=alloy)
        m.box(a+.15,b-.15,.058,.11,z+1.94,z+2.04,'metal',dark)
        for u in [a,b]:
            m.box(u-.019,u+.019,.095,.133,z+.02,z+2.09,'metal',alloy,skip='b')
        m.box(x+side*.95-.025,x+side*.95+.025,.14,.26,z+2.2,z+2.68,'metal',alloy)
    m.box(x-1,x+1,-.14,.18,z,z+.027,'metal',alloy,skip='d')
    m.box(x+1.62,x+1.77,-.16,-.07,z+1,z+1.28,'metal',dark,skip='b')
    panel(m,x+1.64,x+1.75,z+1.18,z+1.23,'lit_glass','#7eac87',-.166)
    for u in (x-1.14,x+1.14):
        m.box(u-.19,u+.19,-.81,-.47,z+2.58,z+2.68,'metal',dark,skip='u')
        m.box(u-.15,u+.15,-.77,-.51,z+2.54,z+2.58,'lit_glass','#ffecca',skip='u')
    if main:
        m.box(x-1.91,x+1.91,-1.295,-1.24,z+2.67,z+2.92,'metal_panel',dark)
        for s in (-1,1):
            u=x+s*1.76
            m.box(u-.064,u+.064,-1.09,-.96,z,z+2.68,'metal',alloy,skip='du')
            m.box(u-.09,u+.09,-1.12,-.93,z,z+.19,'metal',dark,skip='d')


def grille(f,x,z):
    f.box(x-.48,x+.48,-.07,.01,z,z+.53,'metal','#343330',skip='b')
    for j in range(6):
        h=z+.06+j*.076
        f.box(x-.43,x+.43,-.12,-.07,h,h+.024,'metal','#908a7c',skip='b')
