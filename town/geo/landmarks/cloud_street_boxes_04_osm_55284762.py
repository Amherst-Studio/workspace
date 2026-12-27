"""Paired Main Street shops.
MEASURED 2024 lower sloping roof south, higher north return, rear plant.
FOUND https://commons.wikimedia.org/wiki/File:First_Church,_Main_Street,_Northampton,_2011.jpg
cream fronts, dark awnings, four arched lights, dentils and painted brick.
Shop Therapy reports moving along the block https://www.shoptherapy.com/.
INFERRED separation of stores, allocation of upper lights.
MADE UP rear, south end, current blank panels and service hardware.
"""
NAME='cloud_street_boxes_04_osm_55284762'
IDS=['osm-55284762']
ANGLE=-34
WALL='brick'
BODY='#d5d1bf'
TRIM='#bfa887'
FRAME='#544b3e'
GLASS='#464644'
METAL='#363230'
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
                if min(a[0],d[0])>7.5:
                    base=13.29
                else:
                    base=10.68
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
                face(last,x,z,Z,'#d1c593' if panel==shops and last>10 else finish)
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
            w.box(.04,L-.04,-.16,.16,height-.075,height+.06,'stone',cap)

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
            w.box(x,x+.062,.012,.128,.1,4.04,'metal','#77766b')
            w.box(x-.075,x+.134,.004,.17,1.43,1.78,'metal',METAL)

    roof((-10,-10,10,1.71),lambda x,y:12.25+.154*x,'#59554d',10.68)
    roof((-10,1.71,-3.13,11),lambda x,y:12.94+.02*x,'#67615a',10.68)
    roof((-3.13,1.71,4,11),lambda x,y:14.52+.018*x,'#817d70',10.68)
    roof((4,1.71,10,11),lambda x,y:13.79,'#827a6a',10.68)
    plant(-7.28,6.11,12.78,2.91,1.78,2.67)
    plant(-7.13,-4.48,11.23,1.04,1.31,4.91)
    shell.box(-3.08,3.94,1.81,2.17,14.45,15.43,'metal_panel','#ada89c')
    shell.box(3.65,4.01,2.17,8.41,14.44,15.41,'metal_panel','#aca698')

    def shops(w,L):
        storefront(w,L,.23,4.39,'BUCCI','#494035','#f4eddc',True)
        storefront(w,L,4.58,10.08,'','#4b3022',TRIM,True)
        storefront(w,L,10.26,L-.19,'','#8a4c36',TRIM)
        for j in range(4):
            x=11.26+j*1.74
            w.extrude([(-.91,10.71),(.04,10.87),(.04,11.49),(-.91,10.88)],x-.68,x+.68,'metal','#3a443e')
            if lod:continue
            for k in range(10):
                def pt(i,r):
                    t=math.pi*i/10
                    return x+r*math.cos(t),.004,11.28+r*math.sin(t)
                A,B=pt(k,.595),pt(k+1,.595)
                w.poly([(A[0],.019,A[2]),(A[0],.019,11.92),(B[0],.019,11.92),(B[0],.019,B[2])],WALL,BODY)
                w.poly([pt(k,.47),pt(k,.586),pt(k+1,.586),pt(k+1,.47)],'stone',TRIM)
        if not lod:
            for j in range(9):
                x=.56+j*1.98
                w.box(x-.12,x+.12,-.182,.057,12.49,12.82,'stone','#c7b796')
            for j in range(33):
                x=.32+j*(L-.64)/32
                w.box(x-.084,x+.084,-.147,.017,12.83,13.17,'stone',TRIM)

    for j,(p,r) in enumerate(zip(ring,ring[1:]+ring[:1])):
        L=math.dist(p,r)
        if j==3:
            shopsills=[(.42,1.8,'door',1),(2.06,4.14,'shop',1),(4.73,7.53,'shop',2),
                       (7.83,9.64,'door',1),(10.59,12.4,'shop',1),(12.69,14.21,'door',1),(14.56,L-.45,'shop',2)]
            upper=bays(10.26,6,1.06)+[(10.66+k*1.74,11.86+k*1.74,'sash',0) for k in range(4)]
            facade(p,r,13.29,[(.09,3.27,shopsills),(4.96,7.62,upper),(8.85,11.93,upper)],cap=BODY,panel=shops)
        elif j==0:
            facade(p,r,10.68,[(h,h+2,bays(L,4,1.03)) for h in (1.1,4.61,7.95)])
        elif j==1:
            facade(p,r,10.68,[(.09,2.86,[(.21,1.23,'shop',0),(3,4.3,'door',0),(12,13.52,'door',0)]),
                               (4.6,6.38,bays(L,4)),(8,9.86,bays(L,5))],'#bda991',panel=service)
        else:
            facade(p,r,10.68,[(4.82,6.65,bays(L,3)),(8.1,9.9,bays(L,3))],'#c0ae93')
    m.add(shell,yaw=angle)
