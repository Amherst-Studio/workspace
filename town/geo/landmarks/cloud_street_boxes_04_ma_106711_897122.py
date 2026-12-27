"""Central Chambers and the adjoining lower block.
MEASURED 2024 roof break and paired drainage slopes.
FOUND https://commons.wikimedia.org/wiki/File:Iron_Horse_Music_Hall,_Northampton_MA.jpg
three shop divisions in an ivory frame, red brick, stone bands, dark sashes.
INFERRED extent of venue from OSM points and rhythm above it.
MADE UP rear and end bays, roof units, exact current sign treatment.
"""
NAME='cloud_street_boxes_04_ma_106711_897122'
IDS=['ma-106711_897122']
ANGLE=-22
WALL='brick'
BODY='#8c5041'
TRIM='#978268'
FRAME='#443c37'
GLASS='#475456'
METAL='#363b3b'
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
                face(last,x,z,Z,"#ebe5d8" if panel==club and last>17 and z<.2 else finish)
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
            face(last,L,z,Z,"#ebe5d8" if panel==club and z<.2 else finish)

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
        if panel in (club,lower):
            for z,Z in [(4.58,4.86),(height-.69,height-.49)]:
                w.box(.1,L-.1,.014,.131,z,Z,"stone",TRIM)
            if not lod:
                for j in range(int(L/.46)):
                    u=.19+.46*j
                    w.box(u,u+.16,-.12,.055,height-.44,height-.14,"stone",TRIM)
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
            h=min(.56,(X-x-.35)/width(label,1))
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

    roof((-30,-18,-8.47,16),lambda x,y:15.87+.047*x+.009*y,'#675f57',14.32)
    for x,X in [(-8.47,8),(8,28)]:
        roof((x,-16,X,15),lambda u,v:21.32+.036*abs(u-8),'#e5e1d7',20.81)
    # West-facing party wall exposed above the lower neighbour.
    transition=site.intersection(box(-8.47,-20,30,20))
    a,b=[p for p in list(orient(transition).exterior.coords)[:-1] if abs(p[0]+8.47)<.001]
    a,b=sorted((a,b),key=lambda p:-p[1])
    shell.poly([(*a,14.32),(*b,14.32),(*b,20.81),(*a,20.81)],WALL,BODY)
    for x,y in [(-18,3),(-15,-6),(8,-.3),(11,-3)]:
        plant(x,y,15.13 if x<0 else 21.35,1.38,1.41,1.06 if x<0 else 1.57)

    def club(w,L):
        storefront(w,L,.29,17.6,'CENTRAL CHAMBERS','#534435','#ddcdb0')
        storefront(w,L,17.8,L-.14,'IRON HORSE MUSIC HALL','#e5e1d5','#36516a')
        if not lod:
            for x in (18.06,L-.4):
                w.box(x-.115,x+.115,.006,.12,3.29,4.08,'stone','#e5e2d5')
            for j in range(6):
                x=18.54+j*.64
                w.box(x,x+.53,.13,.173,.56,1.36,'paint',('#955f4b','#407376','#af924a')[j%3])

    def lower(w,L):
        storefront(w,L,.17,8.25,'','#6a3937',TRIM,True)
        storefront(w,L,8.55,L-.17,'GREEN ROOM','#23463f','#dddbba',True)

    def street(p,r,tall):
        L=math.dist(p,r)
        if tall:
            windows=[(.48,5.6,'shop',3),(6,7.82,'door',1),(8.22,12.1,'shop',2),
                     (12.55,17.38,'shop',3),(18.3,22.94,'shop',3),(23.6,24.98,'shop',0),
                     (25.22,26.94,'door',1),(27.14,28.2,'shop',0),(28.87,L-.74,'shop',3)]
        else:
            windows=[(.48,2.43,'door',1),(2.8,7.8,'shop',3),(8.91,12.26,'shop',2),
                     (12.6,14.15,'door',1),(14.47,L-.38,'shop',0)]
        rows=[(.105,3.27,windows)]
        for j in range(4 if tall else 2):
            z=5.28+j*3.95
            rows.append((z,z+2.35,bays(L,14 if tall else 6,1.37)))
        
        facade(p,r,20.81 if tall else 14.32,rows,BODY if tall else '#89432f',panel=club if tall else lower,cap=TRIM)

    for j,(p,r) in enumerate(zip(ring,ring[1:]+ring[:1])):
        if j in (0,2):
            a=(-8.47,p[1]+(r[1]-p[1])*(-8.47-p[0])/(r[0]-p[0]))
        if j==0:
            street(p,a,True)
            street(a,r,False)
        elif j==2:
            for u,v,n,h in [(p,a,4,14.32),(a,r,6,20.81)]:
                rows=[(.1,2.62,[(.21,1.23,'shop',0),(2.4,3.6,'door',0)])]
                rows.extend((z,z+1.87,bays(math.dist(u,v),n)) for z in (5,9,13,17) if z+2<h)
                facade(u,v,h,rows,panel=service)
        else:
            h=14.32 if j==1 else 20.81
            rows=[(z,z+2.01,bays(math.dist(p,r),6 if j==3 else 4,1.18)) for z in (1,5,9,13,17) if z+2<h]
            facade(p,r,h,rows,'#814739')
    m.add(shell,yaw=angle)
