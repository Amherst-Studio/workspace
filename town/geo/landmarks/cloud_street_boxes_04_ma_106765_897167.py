"""Urban Outfitters. MEASURED split decks and inset from the 2024 survey.
FOUND https://www.openstreetmap.org/way/55284780 for shop and Commons
First Church, Main Street, Northampton, 2011 for the adjacent classical
facade with dentils, red side panels and tall arched opening.
INFERRED rear storeys. MADE UP lettering placement, glazing below the tree
canopy, service entries, skylight and mechanical details.
"""
NAME='cloud_street_boxes_04_ma_106765_897167'
IDS=['ma-106765_897167']
ANGLE=-35
WALL='stone'
BODY='#d6c3a2'
TRIM='#b79f79'
FRAME='#554c40'
GLASS='#353c3a'
METAL='#353732'
import math
from mesh import Mesh
from letters import sign, width
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient


def build(b, lod, m, pieces):
    angle = math.radians(ANGLE)
    c, s = math.cos(angle), math.sin(angle)
    ring = [(c*x+s*y, c*y-s*x) for x,y in b['ring']]
    site = Polygon(ring)
    shell = Mesh()

    def roof(bounds, height, color, base, material='roof_membrane'):
        # Clip each plane to the actual survey. Return the edges down to the
        # common wall head to close the change of height at adjoining roofs.
        shape = site.intersection(box(*bounds))
        for part in getattr(shape, 'geoms', [shape]):
            if part.geom_type != 'Polygon' or part.area < .001:
                continue
            path = list(orient(part).exterior.coords)
            top = [(x,y,height(x,y)) for x,y in path]
            shell.poly(top[:-1], material, color)
            for a,d in zip(top,top[1:]):
                shell.poly([(*a[:2],base),(*d[:2],base),d,a], WALL, BODY)

    def facade(p, r, height, rows=(), finish=BODY, cap=None, panel=None):
        L = math.dist(p,r)
        w = Mesh()

        def face(x,X,z,Z,color,slot=WALL,y=0):
            if X-x>.001 and Z-z>.001:
                w.poly([(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],slot,color)

        def row(z,Z,openings):
            last = 0
            for x,X,kind,bars in openings:
                face(last,x,z,Z,finish)
                last = X
                door = kind == 'door'
                frame = FRAME if kind=='sash' else METAL
                depth = .28 if door else .17
                glass = '#24373b' if door else GLASS
                face(x,X,z,Z,glass,'glass',depth if not lod else 0)
                if lod:
                    continue
                # Jamb reveals, head and sill, then recessed metalwork.
                for u,v in [((x,z),(X,z)),((X,z),(X,Z)),((X,Z),(x,Z)),((x,Z),(x,z))]:
                    w.poly([(u[0],0,u[1]),(v[0],0,v[1]),(v[0],depth,v[1]),
                            (u[0],depth,u[1])],'stone',TRIM)
                for u in (x,X-.085):
                    w.box(u,u+.085,.048,depth-.009,z,Z,'metal',frame,skip='ud')
                for h in (z,Z-.095):
                    w.box(x+.085,X-.085,.041,depth-.017,h,h+.095,'metal',frame,skip='lr')
                for j in range(1,bars+1):
                    u = x+(X-x)*j/(bars+1)
                    w.box(u-.031,u+.031,.067,depth-.026,z+.095,Z-.095,'metal',frame,skip='ud')
                transom = z+2.1 if door else z+(Z-z)*(.5 if kind=='sash' else .76)
                w.box(x+.086,X-.086,.032,depth-.03,transom-.04,transom+.04,'metal',frame,skip='lr')
                if door:
                    w.box(x-.06,X+.06,-.18,.25,z-.1,z-.008,'stone',TRIM)
                    for u in ((x+X)/2-.12,(x+X)/2+.12):
                        w.box(u-.021,u+.021,.058,depth+.01,.87,1.33,'metal','#ccb786')
                    w.box(x+.12,x+.42,.05,.15,2.02,2.11,'metal',frame)
                else:
                    w.box(x-.085,X+.085,-.092,.087,z-.105,z-.009,'stone',TRIM)
            face(last,L,z,Z,finish)

        prev = -1.2
        for z,Z,windows in rows:
            face(.041 if prev==3.27 else 0,L-.041 if prev==3.27 else L,prev,z,finish,y=.135 if prev==3.27 and panel else 0)
            if prev==3.27 and panel:
                w.poly([(0,0,z),(L,0,z),(L-.041,.135,z-.015),(.041,.135,z-.015)][::-1],WALL,finish)
                w.poly([(0,0,prev),(L,0,prev),(L-.041,.135,prev+.015),(.041,.135,prev+.015)],WALL,finish)
                for u in (.041,L-.041):
                    v=0 if u<1 else L
                    edge=[(v,0,prev),(u,.135,prev+.015),(u,.135,z-.015),(v,0,z)]
                    w.poly(edge if u<1 else edge[::-1],WALL,finish)
            row(z,Z,windows)
            prev = Z
        face(0,L,prev,height,finish,y=.135 if prev==3.27 and panel else 0)
        if cap:
            w.box(.04,L-.04,-.16,.16,height-.18,height+.06,'stone',cap)
            if not lod:
                w.box(.09,L-.09,-.09,.14,height-.42,height-.22,'stone',TRIM)
        if panel:
            panel(w,L)
        shell.add(w,(*p,0),math.atan2(r[1]-p[1],r[0]-p[0]))

    def bays(L,n,size=1.2,bars=0,margin=.45):
        step = (L-2*margin)/n
        a = min(size,step-.34)/2
        return [(margin+step*(j+.5)-a,margin+step*(j+.5)+a,'sash',bars) for j in range(n)]

    def plant(x,y,z,dx,dy,h):
        shell.box(x,x+dx,y,y+dy,z-.16,z+h,'metal_panel','#97968e')
        if not lod:
            for j in range(5):
                level = z+.12+j*h*.14
                shell.box(x+.1,x+dx-.1,y-.038,y+.02,level,level+.048,'metal','#494c4a')
            shell.box(x-.05,x+dx+.05,y-.05,y+dy+.05,z+h,z+h+.08,'metal','#c4c1b6')

    def storefront(w,L,x,X,label,band,ink,awning=False,z=3.27):
        # The sign letters sit in a recessed fascia. Only the hood projects.
        w.box(x,X,.041,.11,z+.025,z+.87,'paint',band)
        if label:
            h=min(.56,(X-x-.84)/width(label,1))
            sign(w,label,(x+X)/2,.038,z+.43-h/2,h,depth=.021,color=ink,lod=lod)
        if awning:
            w.extrude([(-1.04,z-.57),(.02,z-.05),(.02,z+.04),(-1.04,z-.39)],x+.04,X-.04,'metal',band)
        if not lod:
            for u in (x+.18,X-.18):
                w.box(u-.053,u+.053,.009,.091,z+.15,z+.68,'metal',METAL)
                w.box(u-.064,u+.064,.001,.097,z+.33,z+.58,'lit_glass','#eedbad')

    def service(w,L):
        if lod:return
        w.box(.24,1.19,.03,.11,1.03,1.97,'metal',METAL)
        for j in range(7):
            w.box(.28,1.15,.009,.055,1.1+j*.12,1.145+j*.12,'metal','#84817b')
        for x in (L-.35,L-.64):
            w.box(x,x+.062,.012,.128,.1,4.04,'metal','#77766b')
            w.box(x-.075,x+.134,.004,.17,1.43,1.78,'metal',METAL)

    roof((-31,-10,.42,9),lambda x,y:11.06,'#deddd8',10.78)
    roof((.42,-10,31,9),lambda x,y:13.76+.006*y,'#e5e1d8',13.34)
    cut=site.intersection(box(.42,-10,31,9))
    lo,hi=sorted(p for p in list(cut.exterior.coords)[:-1] if abs(p[0]-.42)<.001)
    shell.poly([(*hi,10.78),(*lo,10.78),(*lo,13.34),(*hi,13.34)],WALL,BODY)
    for x,y in [(3.77,-4.07),(10.09,-5.18),(-18.1,2.8)]:
        plant(x,y,13.77 if x>0 else 11.04,1.62,1.68,1.41)
    plant(-14.68,1.07,11.05,2.59,4.15,1.43)
    plant(-11.84,-5.53,11.05,2.09,2.4,1.12)
    plant(.57,2.67,13.77,1.9,2.41,1.84)
    plant(10.13,-3.36,13.76,1.84,3.07,1.53)
    plant(6.34,-3.88,13.76,1.52,2.47,1.22)
    shell.box(-28.48,-27.23,-7.46,7.27,11.01,12.02,"stone",TRIM)
    for x in (12.1,16.9,21.7):
        shell.box(x,x+2.7,-1.84,1.22,13.71,14.26,'metal',TRIM)
        shell.box(x+.08,x+2.62,-1.75,1.13,14.26,14.38,'glass','#778382')

    def portico(w,L):
        storefront(w,L,L/2-3.41,L/2+3.41,'URBAN OUTFITTERS','#413c34','#ebe4d7')
        for u in (1.73,L-1.73):
            w.box(u-.83,u+.83,.019,.174,.48,11.47,'brick','#864928')
            for x in (u-1.06,u+.86):
                w.box(x,x+.21,.004,.196,.35,11.79,'stone',TRIM)
        if not lod:
            for u in (5.06,10.18):
                for z in (.48,2.15):
                    w.box(u,u+.07,.021,.075,z,z+.54,"metal",METAL)
            for x in (6.64,8.5):
                w.box(x-.07,x+.07,.021,.13,2.4,2.91,"metal","#a98552")
        # Segmental head above the gridded glass.
        for j in range(16):
            def head(k):
                u=k/8-1
                return L/2+u*2.32,9.95+1.25*(1-u*u)
            x,z=head(j)
            X,Z=head(j+1)
            w.poly([(x,.016,z),(X,.016,Z),(X,.016,11.64),(x,.016,11.64)],WALL,BODY)
            w.poly([(x,.006,z),(X,.006,Z),(X,.006,Z+.18),(x,.006,z+.18)],WALL,TRIM)
        if not lod:
            for u in (5.39,6.48,7.63,8.77,9.86):
                w.box(u-.04,u+.04,.042,.12,5.1,9.91,'metal',METAL)
            for z in (6.49,7.85):
                w.box(5.33,9.88,.035,.13,z,z+.07,'metal',METAL)
            for j in range(26):
                x=.29+j*(L-.65)/25
                w.box(x-.114,x+.114,-.134,.04,12.84,13.14,'stone',TRIM)

    for j,(p,r) in enumerate(zip(ring,ring[1:]+ring[:1])):
        L=math.dist(p,r)
        if j==6:
            facade(p,r,13.34,[(.11,3.27,[(.69,2.77,'shop',0),(4.58,6.2,'shop',1),(6.46,8.73,'door',1),(9,10.64,'shop',1),(L-2.77,L-.69,'shop',0)]),
                    (5,11.67,[(.69,2.77,'shop',0),(L/2-2.32,L/2+2.32,'shop',3),(L-2.77,L-.69,'shop',0)])],cap=BODY,panel=portico)
        elif j in (5,7):
            a=(.42,p[1]+(.42-p[0])*(r[1]-p[1])/(r[0]-p[0]))
            for u,v in ((p,a),(a,r)):
                tall=(u[0]+v[0])>.84
                extent=math.dist(u,v)
                rows=[]
                if extent>4:
                    rows=[(z,z+1.87,bays(extent,n,1.35,1)) for n,z in
                          ([(6,1.04),(6,6.17)] if tall else [(7,1.32),(7,5.14),(7,8.22)])]
                facade(u,v,13.34 if tall else 10.78,rows,'#b9a585' if tall else '#92604a')
        elif j in (0,1,3):
            rows=[(h,h+1.79,bays(L,4 if j!=3 else 2)) for h in (4.46,7.75)]
            if j!=1:rows.insert(0,(.1,3,[(.21,1.23,'shop',0),(2,3.21,'door',0),(4.1,8.16,'shop',4)]))
            facade(p,r,10.78,rows,'#95654b',panel=service)
        else:
            facade(p,r,10.78,finish='#896249')
    m.add(shell,yaw=angle)
