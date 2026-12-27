"""Thornes Marketplace.
MEASURED T plan, two draining roof widths and lower western canopy in 2024.
FOUND Main Street grid lights, light signboard and dark awning (Commons Main
Street, Northampton MA and https://www.thornesmarketplace.com/).
INFERRED rear brick coursing from https://www.thornesmarketplace.com/plan-your-visit
and extent of solar arrays from Esri. MADE UP alley openings, service entries and vent details. No copied artwork.
"""
NAME='cloud_street_boxes_04_osm_55211212'
IDS=['osm-55211212']
ANGLE=46
WALL='brick'
BODY='#924f3b'
TRIM='#b89d7e'
FRAME='#423935'
GLASS='#394851'
METAL='#263539'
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
                if min(a[1],d[1])>36.89 and abs(d[0]-a[0])>.1:
                    continue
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
            face(0,L,prev,z,finish,y=.047 if p==ring[20] and z==6.4 else 0)
            row(z,Z,windows)
            prev = Z
        face(0,L,prev,height,finish)
        if cap:
            w.box(.04,L-.04,-.16,.16,height-.18,height+.06,'stone',cap)
            if not lod:
                w.box(.09,L-.09,-.09,.14,height-.42,height-.22,'stone',TRIM)
        if panel:
            panel(w,L)
        if p == ring[20]:
            # Split the storefront at the measured bend, including the
            # transom and sign. Distances here run along the frontage chord.
            a = math.atan2(r[1]-p[1],r[0]-p[0])
            dx,dy = ring[21][0]-p[0],ring[21][1]-p[1]
            hinge = dx*math.cos(a)+dy*math.sin(a)
            inset = dy*math.cos(a)-dx*math.sin(a)
            bent = Mesh()
            for indices,slot,col,smooth in w.f:
                pts = [w.v[i] for i in indices]
                for side in (-1,1):
                    path=[]
                    for A,B in zip(pts,pts[1:]+pts[:1]):
                        if side*(A[0]-hinge)>=0:
                            path.append(A)
                        if (A[0]-hinge)*(B[0]-hinge)<0:
                            t=(hinge-A[0])/(B[0]-A[0])
                            path.append(tuple(u+t*(v-u) for u,v in zip(A,B)))
                    if len(path)>2:
                        bent.poly([(x,y+inset*min(x/hinge,(L-x)/(L-hinge)),z)
                                   for x,y,z in path],slot,col)
            w=bent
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

    def marquee(w,L):
        w.box(.04,L-.04,.003,.09,6.28,6.392,'stone','#d9d4bf')
        w.box(.1,L-.1,-1.42,.05,3.21,3.43,'metal',METAL)
        sign(w,'THORNES',L/2,.043,3.71,1.76,depth=.023,color='#24272e',style='serif',lod=lod)
        if not lod:
            for u in (1.54,7.86,9.9,16.16):
                w.box(u,u+.07,.008,.095,.49,2.97,'metal',METAL)
            for z in (7.44,8.52,12.81,13.96):
                for x,X in ((.87,7.7),(9.5,L-.87)):
                    w.box(x+.09,X-.09,.02,.09,z,z+.066,'metal',METAL)
            for j in range(1,14):
                x=L*j/14
                w.box(x-.02,x+.02,-1.39,-.04,3.435,3.465,'metal','#455458')
            for x in (1.6,L/2,L-1.6):
                w.box(x-.28,x+.28,-1.12,-.9,3.17,3.22,'lit_glass','#ffedb6')

    # Two roof runs meet behind the public entrance. Low lean-to at the
    # return of the western wing faces the pedestrian passage.
    roof((-40,-25,30,-3.4),lambda x,y:17.99-.026*y-.004*x,'#d9d6cb',16.65)
    roof((-40,-3.4,-7.9,5),lambda x,y:4.74+.18*y,'#494848',4.09)
    roof((-7.9,-3.4,1.1,42),lambda x,y:18.12+.056*y,'#c4c1b6',16.65)
    roof((1.1,-3.4,15.5,42),lambda x,y:18.17+.055*y,'#dddcd5',16.65)
    roof((15.5,-3.4,30,0),lambda x,y:14.19,'#aaa699',13.72)
    for p,r in [((22.14,-3.4),(15.5,-3.4)),((15.5,-3.4),(15.5,-1.07))]:
        shell.poly([(*p,13.72),(*r,13.72),(*r,16.65),(*p,16.65)],WALL,BODY)
    # Windows above the low western passage.
    wall=Mesh()
    for h in (6.35,10.14,14.02):
        for j in range(7):
            u=1.36+j*3.06
            wall.box(u,u+1.15,-.04,.05,h,h+1.9,'glass',GLASS)
            if not lod:
                wall.box(u-.04,u+1.19,-.09,.03,h-.13,h,'stone',TRIM)
                wall.box(u+.02,u+1.13,-.069,.02,h+.91,h+.99,'metal',FRAME)
    shell.add(wall,(-7.9,-3.4,0),math.pi)
    for p,r in [((-30.46,-3.4),(-7.9,-3.4)),((-7.9,-3.4),(-7.9,-1.07))]:
        shell.poly([(*r,3.95),(*p,3.95),(*p,16.65),(*r,16.65)],WALL,BODY)
    plant(5.09,-3.88,17.95,4.49,3.98,3.83)
    plant(5.77,-6.95,18.12,2.88,3.02,3.12)
    plant(-3.93,6.48,18.47,2.07,6.23,1.08)
    plant(1.1,7.5,18.62,1.64,1.92,.94)
    plant(-7.31,-5.24,18.12,1.64,2.13,1.82)
    # Stone coping of the angled west end.
    p,r=ring[10],ring[12]
    coping=Mesh()
    coping.box(3.12,15.45,.02,1.07,18.14,19.65,'stone','#c6b7a5')
    shell.add(coping,(*p,0),math.atan2(r[1]-p[1],r[0]-p[0]))
    plant(19.14,-8.98,18.12,1.4,3.45,2.31)
    plant(-26.96,-9.75,18.28,1.67,1.86,1.02)
    plant(-27.04,-6.73,18.34,1.66,2.36,2.05)
    plant(10.1,-4.12,18.14,3.5,2.45,1.62)
    plant(10.31,-6.07,18.2,1.62,1.88,2.22)
    plant(-19.6,-15.36,18.43,2.1,3.17,1.82)
    plant(-10.4,-15.94,18.46,4.57,1.63,1.07)
    # Raised west strip along the party wall.
    roof((-2.30,18.45,-1.06,35),lambda x,y:17.28+.119*y,'#999794',19.1)
    plant(-2.15,16.1,19.02,.91,15.6,2.3)
    roof((-1.06,33.75,16,37.0),lambda x,y:20.82,'#dedacf',19.94)
    if not lod:
        for j in range(6):
            for k in range(4):
                x,y=2.4+j*1.8,22+k*2.55
                shell.poly([(u,v,18.32+.055*v) for u,v in
                            [(x,y),(x+1.69,y),(x+1.69,y+2.39),(x,y+2.39)]],
                           'glass','#39454b')

    def wing(p,r,n,door=False):
        L=math.dist(p,r)
        rows=[]
        if door:
            rows.append((.1,3.1,[(1,2.9,'door',1),(3.4,L-.6,'shop',max(1,n-2))]))
        else:
            rows.append((1,3.12,bays(L,n,1.14)))
        for z in (5.2,9.55,13.85):
            rows.append((z,z+2.21,bays(L,n,1.26)))
        facade(p,r,16.65,rows)
    for j,(p,r) in enumerate(zip(ring,ring[1:]+ring[:1])):
        if j==20:
            # Main Street, viewer's left. The facade wraps across edge 21.
            continue
        if j==21:
            L=math.dist(ring[20],ring[0])
            windows=[(.87,7.7,'shop',4),(9.5,L-.87,'shop',4)]
            facade(ring[20],ring[0],21.36,[
                (.09,3.15,[(.41,7.2,'shop',2),(7.45,9.8,'door',1),(10.05,L-.41,'shop',2)]),
                (6.4,10.86,windows),(11.73,16.52,windows)],
                '#ded8c3','#dad5c1',marquee)
        elif j in (8,9):
            facade(p,r,4.09,[(.1,3.1,[(1,3,'door',1),(3.4,19.8,'shop',7)])] if j==8 else [])
        elif j==16:
            a=(p[0]+(r[0]-p[0])*(-3.4-p[1])/(r[1]-p[1]),-3.4)
            wing(p,a,1)
            facade(a,r,13.72)
        elif j==17:
            a=(15.5,p[1]+(r[1]-p[1])*(15.5-p[0])/(r[0]-p[0]))
            facade(p,a,13.72,[(h,h+2,bays(math.dist(p,a),2)) for h in (1,5.2,9.55)])
            facade(a,r,16.65)
        elif j in (10,11):
            # Split the end wall where the high roof gives way to the canopy.
            if j==10:
                t=(-3.4-p[1])/(r[1]-p[1])
                a=(p[0]+t*(r[0]-p[0]),-3.4)
                facade(p,a,4.09)
                wing(a,r,2)
            else:
                wing(p,r,2)
        elif j in (0,2,7,12,13,14,15,18):
            wing(p,r,{0:5,2:2,7:2,12:4,13:7,14:4,15:3,18:6}[j],j in (12,14,15))
        else:
            facade(p,r,16.65)
    m.add(shell,yaw=angle)
