"""St Brigid's. Measured nave, tower and annexes in a frame aligned to the ridge.
Commons views establish the portal, rose, belfry and north elevation.
South repeats the nave motif. West service fittings and colour values inferred.
"""
from math import cos, sin, pi
from mesh import Mesh

NAME = 'st_brigid'
IDS = ['toa-9808']
BRICK = '#87574a'
STONE = '#c6ab94'
DARK = '#534338'
TILE = '#984d40'


def build(b, lod, m, pieces):
    church = Mesh()
    box = church.box

    def strip(w, a, c, low, high, y=0, mat='brick', color=BRICK):
        if c > a and high > low:
            w.poly([(a,y,low),(c,y,low),(c,y,high),(a,y,high)], mat, color)

    def arch(w, x, z, r, width, y, color=STONE, n=None):
        n = n or (5 if lod else 16)
        for j in range(n):
            w.poly([(x+t*cos(k*pi/n),y,z+t*sin(k*pi/n))
                    for k,t in [(j,r),(j,r+width),(j+1,r+width),(j+1,r)]], 'stone',color)

    def arcade(w, left, right, low, high, bays, sill, spring, r, bell=False):
        last = left
        for x in bays:
            a,c = x-r,x+r
            strip(w,last,a,low,high)
            strip(w,a,c,low,sill)
            last = c
            depth = .44 if bell else .21
            if lod:
                strip(w,a,c,spring+r,high)
                strip(w,a,c,sill,spring+r,depth,'metal' if bell else 'glass','#273949')
                for u,v in ((a,c),(c,a)):
                    h = sill if u==a else spring+r
                    w.poly([(u,0,h),(v,0,h),(v,depth,h),(u,depth,h)],'stone',STONE)
                    w.poly([(u,0,sill),(u,depth,sill),(u,depth,spring+r),(u,0,spring+r)][::1 if u==a else -1],'stone',STONE)
                continue
            n = 14
            path = [(a,sill),(c,sill)] + [(x+r*cos(k*pi/n),spring+r*sin(k*pi/n)) for k in range(n+1)]
            w.poly([(u,depth,z) for u,z in path], 'metal' if bell else 'glass',
                   '#251f22' if bell else '#345065')
            for j, (u,z) in enumerate(path):
                v,h = path[(j+1)%len(path)]
                w.poly([(u,0,z),(v,0,h),(v,depth,h),(u,depth,z)],'stone',STONE)
                if j>=2 and j<len(path)-1:
                    w.poly([(v,0,h),(u,0,z),(u,0,high),(v,0,high)],'brick',BRICK)
            arch(w,x,spring,r,min(.12,r*.25),-.06,n=n)
            if not lod:
                w.box(a-.072,c+.072,-.16,.04,sill-.15,sill-.01,'stone',STONE)
                for u in (a,c) if bell or r<.45 else (a,x,c):
                    w.box(u-.055,u+.055,-.075,.17,sill,spring,'stone',STONE)
                if not bell and r>.45:
                    for u in (x-r/2,x+r/2):
                        arch(w,u,spring-r*.45,r*.5-.08,.07,-.09)
                    for h in (sill+.6,(spring+sill)/2):
                        w.box(a,c,.03,.16,h,h+.055,'metal',STONE)
        strip(w,last,right,low,high)

    def cross(w,x,z,size):
        w.box(x-.075,x+.075,-.09,.09,z,z+size,'stone',STONE)
        w.box(x-.33*size,x+.33*size,-.08,.08,z+.62*size,z+.62*size+.14,'stone',STONE)

    # Two pitches, with a raised masonry screen beyond the tile at the east end.
    for ya,yb,ha,hb in [(-7.34,-.18,11.7,17.76),(-.18,6.48,17.76,12.04)]:
        church.poly([(-17.78,ya,ha),(20.59,ya,ha),(20.59,yb,hb),(-17.78,yb,hb)],'roof_slate',TILE)
    box(-17.8,20.64,-.26,-.10,17.68,17.84,'metal','#955040')
    for north in (True,False):
        w=Mesh()
        h=12.04 if north else 11.7
        bays=[-13.5,-10,-6.5,-3, .5, 13.7,16.5] if north else [-15,-11,-7,-3,1,5,9,13]
        arcade(w,-17.78 if not north else -20.6,20.6 if not north else 17.78,-1.2,h,bays,1.65,6.18,1.04)
        for z,t in [(1,.24),(h-1.12,.27),(h-.23,.23)]:
            w.box(min(bays)-2,max(bays)+1.26,-.19,.01,z,z+t,'stone',STONE)
        if not lod:
            for x in bays:
                for j in range(-2,3):
                    arch(w,x+j*.51,h-1.78,.19,.08,-.08,n=6)
                w.box(x-1.72,x-1.42,-.24,.02,1.25,h-1.13,'brick','#926653')
            for x in (-8.24,2.25):
                w.tube((x,-.29,.22),(x,-.29,h),.077,slot='metal',color='#443932')
        church.add(w,(0,6.48 if north else -7.34,0),pi if north else 0)

    # West gable and shallow sacristy roofs.
    w=Mesh()
    arcade(w,-6.48,7.34,-1.2,11.7,[-2.1,.18,2.46],6.75,9.56,.7)
    w.poly([(-6.48,0,11.7),(7.34,0,11.7),(.18,0,17.76),(-6.48,0,12.04)],'brick',BRICK)
    church.add(w,(-17.78,0,0),-pi/2)
    for a,c,y,d,h in [(-16.65,-10,6.48,10.2,6.1),(-16.65,-8.3,-7.34,-10.55,5.97)]:
        box(a,c,y,d,-1.2,4.42,'brick',BRICK,skip='ufb')
        church.extrude([(y,4.42),(d,4.42),(d,4.55),(y,h)],a,c,'roof_slate',TILE)
        w=Mesh()
        arcade(w,0,c-a,-1.2,4.42,[1.3,3.25,5.2],1.05,2.55,.52)
        church.add(w,(c if d>0 else a,d,0),pi if d>0 else 0)
    box(-19.25,-17.74,-5.1,5.55,-1.2,4.36,'brick',BRICK)
    box(-19.4,-17.8,-5.23,5.68,4.36,4.51,'roof_membrane','#645952')
    for y in (-5,5):
        box(-15.2,-14.23,y-.55,y+.55,12,18.45,'brick',BRICK)
        box(-15.29,-14.14,y-.63,y+.63,18.45,18.65,'stone',STONE)
    if not lod:
        box(-19.4,-19.24,-.6,.6,.68,2.89,'wood',DARK)
        for j in range(3):
            box(-20.48+j*.32,-20.16+j*.32 if j<2 else -19.25,-.92,.92,-.24,.4+j*.14,'stone',STONE)
        for y in (-2.4,2.4):
            box(-19.48,-19.24,y-.36,y+.36,1.3,2.1,'metal','#594d42')
            for j in range(6):
                box(-19.52,-19.47,y-.34,y+.34,1.36+j*.12,1.4+j*.12,'metal',STONE)
        box(-19.42,-19.23,3.4,3.78,1.1,1.62,'metal','#777571')
        church.tube((-19.34,3.6,.15),(-19.34,3.6,4.3),.04,slot='metal',color=DARK)

    # Campanile. Three deep round-headed openings on each face.
    for j in range(4):
        w=Mesh()
        arcade(w,-2.88,2.88,-1.2,23.45,[-.68,.68],1.7,4,.48)
        arcade(w,-2.88,2.88,23.45,28.45,[-1.43,0,1.43],23.88,26.76,.59,True)
        for x in (-2.51,2.51):
            w.box(x-.32,x+.32,-.17,.01,6.6,28.39,'brick','#996e58')
        if not lod:
            for x in [-1.36,0,1.36]:
                for z in (8,12.6,17.2):
                    w.box(x-.145,x+.145,-.07,0,z,z+2.5,'stone',STONE)
                    strip(w,x-.09,x+.09,z+.09,z+2.41,-.085,'metal',DARK)
                arch(w,x,21.8,.56,.10,-.1)
        church.add(w,(-7.2+2.88*sin(j*pi/2),8.46-2.88*cos(j*pi/2),0),j*pi/2)
    for z,r in [(6.35,3),(23.35,3),(28.26,3.14)]:
        box(-7.2-r,-7.2+r,8.46-r,8.46+r,z,z+.26,'stone',STONE)
    for j in range(4):
        church.poly([(-7.2+3.14*x,8.46+3.14*y,28.51) for x,y in
                     ([(-1,-1),(1,-1),(1,1),(-1,1)]*2)[j:j+2]]+[(-7.2,8.46,30.32)],'roof_slate',TILE)
    w=Mesh()
    cross(w,0,30.2,2.05)
    church.add(w,(-7.2,8.46,0),pi/2)

    f=Mesh()
    strip(f,-7,7,0,1.54)
    for sign in (-1,1):
        a,c=sorted([sign*1.65,sign*7])
        arcade(f,a,c,1.54,5.2,sorted([sign*(2.1+j*.81) for j in range(5)]),2.3,4.11,.3)
        a,c=sorted([sign*3.14,sign*7])
        arcade(f,a,c,5.2,14.72,sorted([sign*3.8,sign*5]),9.45,11.46,.24)
        for j in range(3):
            x=sign*(3.2+1.25*j)
            f.box(x-.11,x+.11,-.18,.01,5.18,16.7-abs(x)*.43,'brick','#996b58')
    strip(f,-3.14,3.14,5.2,6.57)
    strip(f,-3.14,3.14,12.85,14.72)
    # Rose tracery and round reveal, cut through a square bay.
    n=16 if lod else 72
    def point(k,r,y):
        a=k*2*pi/n
        return (r*cos(a),y,9.71+r*sin(a))
    for j in range(n):
        def corner(k):
            a=k*2*pi/n
            return point(k,3.14/max(abs(cos(a)),abs(sin(a))),0)
        f.poly([point(j,2.66,0),corner(j),corner(j+1),point(j+1,2.66,0)],'brick',BRICK)
        for r,t,y,d in [(2.66,2.66,.28,-.26),(2.66,3.1,-.26,-.26),(3.1,3.1,-.26,0)]:
            f.poly([point(j,r,y),point(j,t,d),point(j+1,t,d),point(j+1,r,y)],'stone',STONE)
        f.poly([point(j,2.66,.28),point(j+1,2.66,.28),(0,.28,9.71)],'glass','#416186')
    for j in range(12):
        f.tube(point(j*n/12,.3,-.02),point(j*n/12,2.68,-.02),.085,.16,n=3 if lod else 5,slot='stone',color=STONE)
    f.tube((0,.15,9.71),(0,-.24,9.71),.45,n=8 if lod else 16,slot='stone',color=STONE)
    f.poly([(-7,0,14.72),(7,0,14.72),(0,0,18.45)],'brick',BRICK)
    for sign in (-1,1):
        for j in range(6):
            x=sign*(.54+j*1.05)
            arch(f,x,16.82-abs(x)*.5,.43,.14,-.24,n=2 if lod else 10)
        f.tube((0,-.08,18.38),(7*sign,-.08,14.65),.23,n=6,slot='stone',color=STONE)
        x=sign*6.4
        f.box(x-.61,x+.61,-.38,.1,-1.2,14.9,'brick','#885e4e')
        f.box(x-.73,x+.73,-.48,.25,14.9,15.21,'stone',STONE)
        cross(f,x,15.2,.84)
    cross(f,0,18.36,1.48)
    # Raised double doors, deep archivolt, landing and handrails.
    strip(f,-1.65,1.65,1.54,5.2,.31,'wood','#402c24')
    f.box(-1.65,1.65,-.43,.32,4.58,5.19,'stone',STONE)
    for sign in (-1,1):
        x=sign*1.43
        f.tube((x,-.16,1.52),(x,-.16,4.59),.23,n=6 if lod else 10,slot='stone',color=STONE)
        f.box(x-.28,x+.28,-.46,.3,4.24,4.56,'stone',STONE)
        if not lod:
            for z in (1.82,2.52,3.22):
                f.box(sign*.17,sign*.96,.21,.32,z,z+.55,'wood','#583b2d')
            f.tube((sign*.12,.12,2.46),(sign*.12,.12,2.88),.035,slot='metal',color='#bc9258')
            f.tube((x,-3.15,1.36),(x,-.65,2.45),.038,slot='metal',color=DARK)
            for y,z in [(-3.15,1.36),(-.65,2.45)]:
                f.tube((x,y,z-1.12),(x,y,z),.035,slot='metal',color=DARK)
    arch(f,0,5.12,1.29,.38,-.48)
    arch(f,0,5.12,1.24,.13,-.32,DARK)
    if not lod:
        for j in range(14):
            a=j*pi/14
            f.poly([(0,-.03,5.13)]+[(1.24*cos(t),-.03,5.13+1.24*sin(t)) for t in (a,a+pi/14)],'glass','#807352')
    for j in range(8):
        f.box(-1.62,1.62,-3.35+j*.34,-3.01+j*.34,-.48,.42+j*.16,'stone',STONE)
    f.box(-1.62,1.62,-.63,.33,-.45,1.54,'stone',STONE)
    for x in (-4.36,4.36):
        f.box(x-2.66,x+2.66,-.26,.04,1.04,1.29,'stone',STONE)
    for a in range(1,8):
        t=pi*a/8
        f.tube((0,-.08,5.14),(1.21*cos(t),-.08,5.14+1.21*sin(t)),.027,n=5,slot='metal',color=DARK)
    church.add(f,(20.76,-.36,0),pi/2)
    for side in (-1,1):
        church.poly([(20.76,-.36,18.45),(20.76,-.36+side*7,14.72),
                     (20.41,-.36+side*7,14.72),(20.41,-.36,18.45)][::side],'stone',STONE)
    for y in (-6.63,5.95):
        box(16,20.72,y-1.36,y+1.36,-1.15,14.74,'brick',BRICK,skip='br' if y>0 else 'fr')
        box(20.52,20.73,y+(.5 if y>0 else -1.36),y+(1.36 if y>0 else -.5),-1.05,14.66,'brick',BRICK,skip='fb')
        box(15.86,20.85,y-1.47,y+1.47,14.74,15.02,'stone',STONE)
        w=Mesh()
        arcade(w,-2.34,2.34,-1.2,14.7,[0],8.45,11.43,.9)
        church.add(w,(18.36,y+(1.38 if y>0 else -1.38),0),pi if y>0 else 0)
        box(16.1,20.47,y,y+(2.77 if y>0 else -2.95),-1.1,4.91,'brick',BRICK)
        box(15.96,20.66,y,y+(2.86 if y>0 else -3.04),4.91,5.27,'roof_slate',TILE)
    m.add(church,yaw=.035)
