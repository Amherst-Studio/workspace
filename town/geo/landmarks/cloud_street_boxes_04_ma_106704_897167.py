"""Narrow pair off Center. MEASURED 2024 two short opposing blocks, separate
shallow falls, party break, diagonal rear and street angles.
FOUND https://www.openstreetmap.org/way/55661015 and Esri World Imagery:
separate slim structure between parking and church grounds, pale roofs.
INFERRED three and two storeys. MADE UP all elevations and fittings.
"""
NAME='cloud_street_boxes_04_ma_106704_897167'
IDS=['ma-106704_897167']
ANGLE=59
WALL='brick'
BODY='#994c35'
TRIM='#ccaf8f'
FRAME='#e2d7c2'
GLASS='#405056'
METAL='#275452'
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
        if panel==shop and not lod:
            # Recessed kick panel with brass edging under the display lights.
            w.box(2.48,5.6,.011,.148,.12,.56,'wood',METAL)
            w.box(2.49,5.59,.006,.058,.56,.602,'metal','#b69256')
            for x in (2.76,3.79,4.83):
                w.box(x,x+.51,.004,.035,.201,.474,'wood','#193e3d')
            for x in (1.24,6.81):
                w.box(x-.31,x+.31,.018,.095,2.01,2.07,'metal','#bb995d')
            for j in range(15):
                x=.28+j*.51
                w.box(x,x+.23,-.121,.04,9.52,9.74,'stone','#c0a68b')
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

    def storefront(w,L,x,X,label,band,ink,awning=False,z=3.27):
        # The sign letters sit in a recessed fascia. Only the hood projects.
        w.box(x,X,.041,.11,z+.025,z+.87,'paint',band)
        if label:
            h=min(.56,(X-x-.80)/width(label,1))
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
            w.box(x,x+.062,.012,.128,.16,2.66,'metal','#77766b')
            w.box(x-.075,x+.134,.004,.14,1.43,1.78,'metal',METAL)

    roof((-16,-6,-.46,6),lambda x,y:10.35-.068*x,'#e1ddd2',10.18)
    roof((-.46,-6,15,6),lambda x,y:8.27-.05*x,'#d5d4c9',7.45)
    end=site.intersection(box(-16,-6,-.46,6))
    low,high=sorted(p for p in list(end.exterior.coords)[:-1] if abs(p[0]+.46)<.001)
    shell.poly([(*low,7.45),(*high,7.45),(*high,10.18),(*low,10.18)],WALL,BODY)
    shell.box(-2.48,-1.23,1.67,2.25,10.39,11.68,'brick','#7c4432')
    shell.box(-2.54,-1.17,1.6,2.32,11.68,11.83,'stone',TRIM)

    def shop(w,L):
        storefront(w,L,.33,L-.33,'',METAL,TRIM,True)
        if not lod:
            for x in (1.11,L-1.06):
                w.box(x-.12,x+.12,.01,.09,3.41,3.88,'metal','#a48655')
                w.box(x-.09,x+.09,.003,.05,3.5,3.8,'lit_glass','#ffe4a6')

    for j,(p,r) in enumerate(zip(ring,ring[1:]+ring[:1])):
        L=math.dist(p,r)
        if j==3:
            facade(p,r,10.18,[(.1,3.27,[(.43,2.11,'door',1),(2.46,5.62,'shop',2),(5.91,L-.38,'door',0)]),
                               (4.46,6.39,bays(L,3,1.32)),(7.51,9.37,bays(L,3,1.32))],
                    cap=TRIM,panel=shop)
        elif j in (2,4):
            a=(-.46,p[1]+(-.46-p[0])*(r[1]-p[1])/(r[0]-p[0]))
            for u,v in ((p,a),(a,r)):
                high=(u[0]+v[0])<0
                l=math.dist(u,v)
                rows=[(1.25,2.82,bays(l,3,.91)),(4.46,6.39,bays(l,4 if high else 3,1.12))]
                if high:rows.append((7.51,9.37,bays(l,4,1.12)))
                facade(u,v,10.18 if high else 7.45,rows,BODY if high else '#80503e')
        elif j==0:
            facade(p,r,7.45,[(.11,2.76,[(.2,1.33,'shop',0),(2.39,3.66,'door',0),(L-1,L-.13,'shop',0)]),
                             (4.24,6.28,bays(L,2,1.37))],'#80503e',panel=service)
        else:
            facade(p,r,7.45,finish='#80503e')
    m.add(shell,yaw=angle)
