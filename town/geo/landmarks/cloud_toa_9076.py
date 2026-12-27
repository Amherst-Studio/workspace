"""East Drive, historic College Garage site.
MEASURED 2024 USGS 18TYM703693. Dished west deck, higher east shed,
lower rear projection and a separate little south link.
FOUND https://www.amherstiana.org/campus/garage.html (2001 and 2002).
INFERRED opening sizes and lane transitions. Designed north and east faces,
concealed south bays, lights, fittings and exact glazing. No tenant assumed.
"""
from math import atan2, dist, sin, cos, pi
from mesh import Mesh

NAME='East Drive garage'
IDS=['toa-9076']
BRICK='#a26456'
WING='#884e43'
STONE='#aaa08f'
SASH='#e4e4df'
CAP='#b7bdba'
DARK='#3a4243'
GLASS='#39454a'
DECK='#535c5f'


def panel(f,l,r,a,b,y,slot,col):
    f.poly([(l,y,a),(r,y,a),(r,y,b),(l,y,b)],slot,col)


def strip(f,l,r,a,b,d,col,slot='metal'):
    f.box(l,r,-d,0,a,b,slot,col,skip='b')


def threshold(f,l,r,z,profiles,span,reach):
    """Interpolate the two adjacent game-ground strips at actual stations."""
    def sample(row,x):
        t=x*(len(row)-1)/span
        i=int(t)
        return (row[i]+(row[i+1]-row[i])*(t-i))*.01
    def toe(x):
        a,b=[sample(row,x) for row in profiles]
        return a+(b-a)*reach/1.5
    stations=sorted({l,(l+r)/2,r,*[span*i/(len(profiles[0])-1)
                     for i in range(1,len(profiles[0])-1) if l<span*i/(len(profiles[0])-1)<r]})
    for x,w in zip(stations,stations[1:]):
        p,q=(x,-reach,toe(x)),(w,-reach,toe(w))
        a,b=(x,0,z),(w,0,z)
        f.poly([p,q,b],'concrete',STONE)
        f.poly([p,b,a],'concrete',STONE)
        for c,d in [(p,q)]+([(a,p)] if x==l else [])+([(q,b)] if w==r else []):
            f.poly([c[:2]+(-.77,),d[:2]+(-.77,),d,c],'concrete',STONE)


def light(f,x,z):
    strip(f,x-.1,x+.1,z-.14,z+.14,.095,DARK)
    f.tube((x,-.08,z),(x,-.36,z+.08),.029,n=6,slot='metal',color=DARK)
    f.tube((x,-.35,z-.045),(x,-.35,z+.09),.18,.08,n=10,slot='metal',color=DARK)
    f.tube((x,-.35,z-.11),(x,-.35,z-.04),.095,n=10,slot='glass',color='#fae6b5')


def opening(f,l,r,z,h,kind,lod):
    mid=(l+r)/2
    depth={'bay':.48,'door':.22,'grille':.09}.get(kind,.155)
    # Inside faces of the masonry reveal and the threshold.
    for a,b in [((l,z),(r,z)),((r,z),(r,h)),((r,h),(l,h)),((l,h),(l,z))]:
        x,t=a
        u,v=b
        f.poly([(x,0,t),(u,0,v),(u,depth,v),(x,depth,t)],'concrete',STONE if t==v==z else '#68433a')
    if kind=='bay':
        panel(f,l,r,z,h,depth,'metal_panel','#c8cbca')
        for x in (l,r-.085):
            f.box(x,x+.085,.08,depth,z,h,'metal',DARK,skip='b')
        for side in [-1,0,1]:
            x=mid+side*.995
            # Two visible lights and a designed continuation behind parked vehicles.
            for radius,y,col in [(.112,depth-.034,DARK),(.076,depth-.045,'#263339')]:
                loop=[]
                for j,(u,v) in enumerate([(.265,.14),(-.265,.14),(-.265,-.14),(.265,-.14)]):
                    for k in range(4):
                        a=(j+k/3)*pi/2
                        loop.append((x+u+radius*cos(a),y,1.59+v+radius*sin(a)))
                f.poly(loop,'glass' if y<depth-.04 else 'metal',col)
        if not lod:
            # Inset outline in archive views, latch hardware designed.
            for x in (mid-.46,mid+.46):
                panel(f,x-.016,x+.016,z+.03,2.39,depth-.023,'metal','#777976')
            panel(f,mid-.48,mid+.48,2.39,2.44,depth-.023,'metal','#777976')
            f.box(mid+.27,mid+.41,depth-.095,depth,.95,1.055,'metal',DARK)
            for j in (1,2,4,5):
                a=z+(h-z)*j/6
                panel(f,l+.09,r-.09,a,a+.018,depth-.01,'metal','#928e86')
            panel(f,l+.09,r-.09,z,z+.05,depth-.015,'metal',DARK)
            for x in [l-.14,r+.14]:
                strip(f,x-.075,x+.075,z,z+1.12,.046,'#464947')
            light(f,mid,h+.51)
        return
    if kind=='door':
        panel(f,l,r,z,h,depth,'metal_panel','#d6d6cf')
        for x in [l,r-.07]:
            f.box(x,x+.07,.09,depth,z,h,'metal',DARK,skip='b')
        panel(f,l,r,h-.075,h,depth-.02,'metal',DARK)
        if not lod:
            panel(f,l+.07,r-.07,z,z+.26,depth-.015,'metal','#96958d')
            f.box(r-.23,r-.18,.115,.23,z+.87,z+1.16,'metal',DARK)
            f.box(l+.15,l+.38,.14,.24,h-.19,h-.1,'metal',DARK)
            light(f,mid,h+.26)
        return
    if kind=='grille':
        panel(f,l,r,z,h,depth,'metal',DARK)
        for j in range(2 if lod else 9):
            a=z+(h-z)*(j+.4)/(2 if lod else 9)
            f.box(l,r,.02,depth,a,a+.044,'metal','#737875',skip='b')
        return
    panel(f,l,r,z,h,depth,'glass',GLASS)
    strip(f,l-.065,r+.065,z-.094,z,.085,SASH,'stone')
    # The south windows have three steel lights, with a broad central sash.
    widths={'triple':[.24,.52,.24],'pair':[.5,.5],'high':[.34,.32,.34]}[kind]
    y=depth-.061
    for x in [l,r-.083]:
        f.box(x,x+.083,y,depth,z,h,'metal',SASH,skip='b')
    x=l
    for w in widths[:-1]:
        x+=w*(r-l)
        f.box(x-.045,x+.045,y,depth,z,h,'metal',SASH,skip='b')
    for a in (z,h-.078):
        panel(f,l,r,a,a+.078,y-.012,'metal',SASH)
    if lod:
        return
    x=l
    for w in widths:
        n=3 if w*(r-l)>.76 else 2
        for j in range(1,n):
            a=x+w*(r-l)*j/n
            panel(f,a-.016,a+.016,z,h,depth-.022,'metal',SASH)
        x+=w*(r-l)
    count=3 if kind=='high' else 8
    for j in range(1,count):
        a=z+(h-z)*j/count
        panel(f,l+.083,r-.083,a-.018,a+.018,depth-.032,'metal',SASH)


def elevation(f,L,i,H,lod):
    # Stations are local to each recorded edge in its original direction.
    ops=[]
    bay_floor=.009
    def add(c,w,a,b,k):
        ops.append((c-w/2,c+w/2,a,b,k))
    if i==10:
        for x in [1.58,4.00,L-4.00,L-1.58]:
            add(x,1.63,.87,3.66,'pair')
        add(L/2,3.52,bay_floor,3.52,'bay')
        threshold(f,L/2-1.94,L/2+1.94,bay_floor,
                  ([-34,-21,-13,-7,-1,6,12,18,21],[-48,-35,-25,-16,-8,-1,6,13,17]),L,1.48)
    elif i==11:
        for x in [1.86,4.79,7.75,10.68]:
            add(x,2.12,.83,3.65,'triple')
    elif i==1:
        add(1.66,1.04,-.215,1.935,'door')
        threshold(f,1.015,2.305,-.215,([-21,-29,-36],[-21,-29,-36]),L,1.31)
    elif i==2:
        add(2.62,1.65,1.71,2.5,'grille')
    elif i==3:
        for x in [2.04,5.35,8.64]:
            add(x,2.16,2.9,4.36,'high')
    elif i==4:
        for x in [1.98,5.1,8.22]:
            add(x,2.04,1.23,4.06,'triple')
    elif i==5:
        add(1.36,1.38,2.69,4.19,'high')
        add(3.47,1.05,1.46,2.52,'grille')
    elif i==6:
        add(1.5,1.46,.95,1.87,'pair')
    elif i==7:
        add(1.62,1.64,1.06,1.96,'grille')
        for x in [4.48,7.54]:
            add(x,2.15,1.17,2.01,'high')
    elif i==8:
        add(2.03,1.34,1.12,2.03,'grille')
    elif i==9:
        for x in [2.15,5.12,9.96]:
            add(x,1.9,1.13,3.59,'pair')
        add(7.61,1.06,2.56,3.56,'grille')
    color=BRICK if i in (0,9,10,11) else WING
    base=.41 if i in (10,11) else .12
    def pier(a,b):
        panel(f,a,b,-.84,base,0,'concrete',STONE)
        panel(f,a,b,base,H,0,'brick',color)
    last=0
    for l,r,z,h,k in sorted(ops):
        pier(last,l)
        if z>base:
            panel(f,l,r,base,z,0,'brick',color)
        panel(f,l,r,-.84,min(z,base),0,'concrete',STONE)
        panel(f,l,r,h,H,0,'brick',color)
        opening(f,l,r,z,h,k,lod)
        if not lod:
            strip(f,l-.1,r+.1,h,h+.13,.021,'#713d35','brick')
        last=r
    pier(last,L)
    if i==10:
        # The track and lower seal follow the pavement crossfall.
        # Only the sill level moves. The surveyed apron toe stays fixed.
        for j,(x,y,z) in enumerate(f.v):
            if y>=-.05 and bay_floor-.001<=z<=bay_floor+.051:
                f.v[j]=(x,y,z+.032*(x-L/2))
        if not lod:
            strip(f,.17,.56,1.29,1.78,.18,CAP)
            strip(f,.16,.57,1.78,1.825,.2,SASH)
            f.tube((.38,-.055,-.42),(.38,-.055,1.3),.026,n=6,slot='metal',color=DARK)
            strip(f,L/2+1.93,L/2+2.31,1.49,1.84,.025,'#8b8178')
    if i in (3,4,9) and not lod:
        x={3:3.74,4:6.74,9:8.46}[i]
        f.tube((x,-.063,-.61),(x,-.063,H),.063,n=8,slot='metal',color='#68615a')
        for z in [.52,2.17,H-.56]:
            strip(f,x-.085,x+.085,z,z+.045,.139,DARK)
    if i==9 and not lod:
        for x in [6.75,7.33]:
            strip(f,x-.22,x+.22,.72,1.43,.18,'#747c79')
            f.tube((x,-.075,-.5),(x,-.075,.74),.034,n=6,slot='metal',color=DARK)
    if i in (3,4,7) and not lod:
        light(f,{3:7.04,4:3.53,7:3.09}[i],2.46 if i!=7 else 2.23)


def edge(m,a,b,lo,hi,slot,col):
    """Outside faces right of the directed segment."""
    m.poly([(*a,lo(a)),(*b,lo(b)),(*b,hi(b)),(*a,hi(a))],slot,col)


def roof(m,R,lod):
    # Split the ring at the two abutments. The high shed drains north,
    # independently of the shallow west sump and the south connector.
    # Intersection of the extended west return and the shed's south line.
    dx,dy=(R[1][k]-R[0][k] for k in range(2))
    ex,ey=(R[4][k]-R[3][k] for k in range(2))
    t=((R[3][1]-R[1][1])*ex-(R[3][0]-R[1][0])*ey)/(dy*ex-dx*ey)
    a=(R[1][0]+dx*t,R[1][1]+dy*t)
    def east(p):
        return 5.505-.0327*(p[1]+.0235*p[0])-.0013*p[0]
    def link(p):
        return 3.68-.05*(p[1]+.0235*p[0])
    def north(p):
        return 2.758+.0036*p[1]
    def west(p):
        return 5.05-.004*p[0]
    shed=[a,R[3],R[4],R[5],R[6],R[9]]
    m.poly([(*p,east(p)) for p in shed],'roof_membrane',DECK)
    m.poly([(*p,link(p)) for p in [R[1],R[2],R[3],a]],'roof_membrane','#5d5c5b')
    # Uneven pale replacement sheets among the oxide-coloured strips.
    def sheet(t,p,q):
        return tuple((1-t)*x+t*y for x,y in zip(p,q))
    tones=['#e0d8c5','#cdb8a0','#ad806b','#b28e7a','#b29783',
           '#a88472','#c5af99','#b08975','#b29783','#ae8a7b',
           '#ceb8a2','#ba917d','#b29783','#dbd0bb','#e3dccd']
    for j,col in enumerate(tones):
        l,r=j/15,(j+1)/15
        pts=[sheet(l,R[9],R[6]),sheet(r,R[9],R[6]),
             sheet(r,R[8],R[7]),sheet(l,R[8],R[7])]
        m.poly([(*p,north(p)) for p in pts],'metal_panel',col)
    sump=(-3.09,-2.25,4.895)
    for j,k in [(0,1),(1,None),(None,9),(9,10),(10,11),(11,0)]:
        p=a if j is None else R[j]
        q=a if k is None else R[k]
        m.poly([(*p,west(p)),(*q,west(q)),sump],'roof_membrane','#555e60')
    for p,q,low,high in [(a,R[3],link,east),(R[6],R[9],north,east),
                         (R[9],a,west,east),(R[1],a,link,west)]:
        edge(m,p,q,low,high,'brick',WING)
    # Cast cornice on the older block, shallow metal coping on the wings.
    funcs=[west,link,link,east,east,east,north,north,north,west,west,west]
    for i,p in enumerate(R):
        q=R[(i+1)%12]
        fn=funcs[i]
        h=HEIGHTS[i]
        edge(m,p,q,lambda _:h,fn,'brick',BRICK if fn==west else WING)
        angle=atan2(q[1]-p[1],q[0]-p[0])
        def band(d,u,v,c,start=0,end=0):
            def point(t,r,s):
                x,y=t
                return (x+sin(angle)*r+cos(angle)*s,y-cos(angle)*r+sin(angle)*s)
            A=[point(p,d,-start),point(q,d,end),point(q,0,end),point(p,0,-start)]
            B=[(*x,fn(x)+u) for x in A]
            C=[(*x,fn(x)+v) for x in A]
            m.poly(C,'metal',c)
            m.poly(B[::-1],'metal',c)
            for j in ((0,1,2,3) if u>=0 or v>0 else (0,1,3)):
                k=(j+1)%4
                m.poly([B[j],B[k],C[k],C[j]],'metal',c)
        if fn==west:
            for d,u,v,c in [(.13,-.62,-.52,CAP),(.20,-.52,-.29,SASH),(.32,-.29,-.18,CAP),(.23,-.18,.015,SASH)]:
                band(d,u,v,c,d if i==10 else 0,d if i==10 else 0)
        elif fn==east:
            band(.24,-.19,.065,CAP)
            if i==4:
                band(.31,.065,.31,'#976d59')
                band(.34,.31,.37,CAP)
        else:
            band(.09,-.15,.025,CAP)
    # Finish the shed edge above the low north extension.
    p,q=R[6],R[9]
    ledge=Mesh()
    ledge.box(0,dist(p,q),-.24,0,5.15,5.36,'metal',CAP,skip='b')
    m.add(ledge,at=(*p,0),yaw=atan2(q[1]-p[1],q[0]-p[0]))
    # Two shallow vents in the high strip over the rear roof.
    if not lod:
        vents=Mesh()
        for x in (2.42,7.04):
            strip(vents,x-.74,x+.74,3.59,4.24,.045,DARK)
            for i in range(7):
                z=3.63+i*.087
                strip(vents,x-.71,x+.71,z,z+.034,.085,CAP)
        m.add(vents,at=(*p,0),yaw=atan2(q[1]-p[1],q[0]-p[0]))
    # Low weathered northern sheet, seams visible from above.
    if not lod:
        for j in range(1,15):
            u=j/15
            p=sheet(u,R[9],R[6])
            q=sheet(u,R[8],R[7])
            m.tube((*p,north(p)),(*q,north(q)),.024,n=5,slot='metal',color='#996855')
        m.box(-3.25,-2.93,-2.41,-2.09,4.88,4.92,'metal',DARK)


HEIGHTS=[4.3,3.61,3.61,5.1,5.1,5.1,2.55,2.55,2.55,4.3,4.3,4.3]


def build(b,lod,m,pieces):
    R=b['ring']
    for i,p in enumerate(R):
        q=R[(i+1)%len(R)]
        f=Mesh()
        elevation(f,dist(p,q),i,HEIGHTS[i],lod)
        m.add(f,at=(*p,0),yaw=atan2(q[1]-p[1],q[0]-p[0]))
    roof(m,R,lod)
