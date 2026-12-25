"""Goessmann Laboratory, UMass Amherst (toa-3542): 1924 Georgian Revival block and the 1959 north addition.

KNOWN (record ring and 2015 laser roof): outline; addition flat at 11.56 m; east end gable eave 12.3-12.7 m,
 ridge 16.6 m, ridge running north-south in the plan; stair and landing positions at the front middle and ends.
READ (search snippet of the UMass YouMass entry, page itself not opened): 2 1/2 storey brick Georgian Revival,
 high basement, side-gabled centre between matching front-gabled ends, 15 bays by 6, slate roof, stone trim,
 entrance on the south front; architect James H. Ritchie; 1922-24. Rear addition late 1950s.
INFERRED: 4+7+4 bay split (60 m front / 15 = 4 m bays, which fits the ring); storey heights.
INVENTED: window sashes, door surround, dormers, chimney places, cupola absence, addition facade and roof plant,
 colours, service doors. No photo was seen.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME='old_campus_goessmann'
IDS=['toa-3542']
A=39
BRICK='#9a5241';BRICK2='#8f4b3c';NEW='#a15c48';BASEC='#85463a'

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A)
    old=[R[13],R[14],R[15],R[16],R[17],R[18],R[19],R[20],R[21],R[22],R[23],R[12]]
    # ---------------- 1924 block
    EAVE=12.3
    FRONT=R[14][1]
    def ops(i,L):
        o=[]
        if L<3:return o
        if i==10:return o                           # shared with the link
        n=max(1,round(L/4.03));C=bays(L,n,.15 if n>2 else 0)
        for k,x in enumerate(C):
            w=1.75 if L>6 else 1.2
            entry=i==1 and abs((R[14][0]+x)-(-3.6))<2.1
            o+=[W(x,w,.55,1.85,bars=(2,0),head=None)]
            if not entry:o+=[W(x,w,3.35,6.25,bars=(2,3),head='key')]
            o+=[W(x,w,7.7,10.35,bars=(2,3),head='flat')]
        return o
    walls(m,old,-1.2,EAVE,BRICK,ops,lod,low={10:11.3})
    cornice(m,old,2.3,2.62,.09,skip=(10,),ops=ops)
    if not lod:
        cornice(m,old,6.95,7.12,.05,STONE2,skip=(10,))
        cornice(m,old,11.15,11.35,.08,skip=(10,))
    cornice(m,old,11.75,12.02,.18,FRAME,'wood',skip=(10,))
    cornice(m,old,12.02,12.3,.42,FRAME,'wood',skip=(10,))
    # roofs: front gables at the ends, side gable between
    west=(R[14][0],-18.0);east=(10.0,R[17][0])
    pitched(m,west[0],west[1],FRONT,R[13][1],EAVE,29,'v',color=SLATE,gable=BRICK,lod=lod)
    pitched(m,9.8,26.9,R[17][1],R[18][1],EAVE,27,'v',color=SLATE,gable=BRICK,lod=lod)
    pitched(m,-25.8,18.2,FRONT+.05,-17.7,EAVE+.02,19,'u',color=SLATE2,lod=lod)
    # gable ornaments: pale raking trim and a lunette in each end gable
    for u0,u1,v in ((west[0],west[1],FRONT),(9.8,26.9,R[16][1])):
        if not lod:
            def fn(f,L,v=v):
                cxx=L/2
                A8=[(cxx+1.25*math.cos(math.pi-math.pi*i/8),12.75+1.25*math.sin(math.pi-math.pi*i/8)) for i in range(9)]
                G=[(cxx+1.55*math.cos(math.pi-math.pi*i/8),12.75+1.55*math.sin(math.pi-math.pi*i/8)) for i in range(9)]
                f.poly([(x,-.02,z) for x,z in reversed(A8)],'glass',GLASS)
                for a,b_,c,d in zip(A8,A8[1:],G[1:],G):f.poly([(d[0],-.05,d[1]),(a[0],-.05,a[1]),(b_[0],-.05,b_[1]),(c[0],-.05,c[1])],'stone',STONE)
                bx(f,cxx-1.6,cxx+1.6,0,.12,12.55,12.75,STONE)
                for k in (-.55,0,.55):q(f,cxx+k-.03,cxx+k+.03,12.75,13.75,.035,FRAME,'wood')
            face(m,(u0,v),(u1,v),fn)
    # dormers on the side-gabled centre, front slope
    t=math.tan(math.radians(19))
    for x in (-13.5,-8.2,-3.6,1.0,6.3):
        y=FRONT+2.6;z=EAVE+2.6*t
        m.box(x-.75,x+.75,y,y+2.4,z-.15,z+1.35,'roof_slate',SLATE2,'dbf')
        m.poly([(x-.75,y,z-.15),(x+.75,y,z-.15),(x+.75,y,z+1.35),(x-.75,y,z+1.35)],'wood','#c9c5b8')
        if not lod:
            m.poly([(x-.5,y-.012,z+.15),(x+.5,y-.012,z+.15),(x+.5,y-.012,z+1.15),(x-.5,y-.012,z+1.15)],'glass',GLASS)
            m.box(x-.03,x+.03,y-.03,y-.012,z+.15,z+1.15,'wood',FRAME,'bd')
            m.box(x-.5,x+.5,y-.04,y-.02,z+.63,z+.69,'wood',FRAME,'b')
        pitched(m,x-.8,x+.8,y+.1,y+2.9,z+1.35,32,'v',over=.18,color=SLATE,lod=1)
        m.poly([(x-.8,y+.1,z+1.35),(x+.8,y+.1,z+1.35),(x,y+.1,z+1.35+.8*math.tan(math.radians(32)))],'wood',FRAME)
    for x,y,z in ((-18.2,-29.4,19.2),(10.4,-29.4,19.2),(-29,-22,18.0),(22,-18,18.4)):
        chimney(m,x,y,12.0,z-.4,1.8,.9,lod)
    # ---------------- front entrance: stone surround, pediment, landing and flights
    ex=-3.6
    def fn(f,L):
        x=ex-R[14][0]
        if lod:
            q(f,x-1.9,x+1.9,2.5,6.9,.08,STONE,'stone');q(f,x-1,x+1,2.6,5.3,.1,DOOR,'wood');return
        # surround stands proud of the wall around the doorway
        for s in (-1,1):
            bx(f,x+s*1.75-.3,x+s*1.75+.3,0,.3,2.625,5.95,STONE)
            bx(f,x+s*1.75-.38,x+s*1.75+.38,0,.38,2.64,3.0,STONE2)
            lamp(f,x+s*2.5,4.4)
        bx(f,x-2.2,x+2.2,0,.45,5.95,6.45,STONE);bx(f,x-2.4,x+2.4,0,.6,6.45,6.65,STONE)
        f.poly([(x-2.4,-.3,6.65),(x+2.4,-.3,6.65),(x,-.3,7.6)],'stone',STONE)
        for s in (-1,1):
            p=[(x+s*2.55,6.65),(x,7.68)];
            f.poly([(p[0][0],-.62,p[0][1]),(p[1][0],-.62,p[1][1]),(p[1][0],0,p[1][1]),(p[0][0],0,p[0][1])][::(1 if s>0 else -1)],'stone',STONE2)
            f.poly([(p[0][0],-.62,p[0][1]-.14),(p[1][0],-.62,p[1][1]-.14),(p[1][0],-.62,p[1][1]),(p[0][0],-.62,p[0][1])][::(-1 if s>0 else 1)],'stone',STONE)
        q(f,x-1.45,x+1.45,2.6,5.95,.02,'#d9d5c9','wood')
        for s in (-1,1):
            q(f,x+s*.55-.5,x+s*.55+.5,2.65,5.0,.06,DOOR,'wood')
            q(f,x+s*.55-.32,x+s*.55+.32,3.65,4.8,.07,GLASS,'glass')
            bx(f,x+s*.14-.025,x+s*.14+.025,.06,.13,3.6,3.95,'#b09a5e','metal')
        q(f,x-1.1,x+1.1,5.1,5.75,.06,GLASS,'glass')
        for k in (-.55,0,.55):q(f,x+k-.03,x+k+.03,5.1,5.75,.07,FRAME,'wood')
        # landing 2.6 m up with stone front, flight forward, iron rail
        bx(f,x-3.4,x+3.4,0,2.2,-.3,2.6,STONE2,'stone','bd')
        steps(f,x-2.1,x+2.1,2.6,2.2,.31)
        for s in (-1,1):
            for xx in (x+s*2.35,x+s*2.9,x+s*3.3):f.tube((xx,-2.1,2.6),(xx,-2.1,3.55),.035,n=5,slot='metal',color=IRON,caps=False)
            f.tube((x+s*2.3,-2.1,3.55),(x+s*3.35,-2.1,3.55),.045,n=6,slot='metal',color=IRON)
            f.tube((x+s*3.3,-.1,3.55),(x+s*3.3,-2.1,3.55),.045,n=6,slot='metal',color=IRON)
    face(m,(R[14][0],R[15][1]),(R[15][0],R[15][1]),fn)
    if not lod:
        for i in (1,3):
            def fn(f,L):
                downpipe(f,.35,11.7);downpipe(f,L-.35,11.7)
            face(m,old[i],old[i+1],fn)
    # ---------------- 1959 addition and the link
    add=[R[i] for i in (0,1,2,3,4,5,6,7,8,9,10,11,12,23,24,25,26,27,28)]
    TOP=12.35
    sk={12}                                          # edge 12->23 lies against the old block
    def aops(i,L):
        o=[]
        if L<2.6:return o
        n=max(1,int(L//3.3));C=bays(L,n,.3)
        for k,x in enumerate(C):
            if i==0 and k==n//2:
                o+=[W(x,2.2,.15,3.2,door=True,frame=METAL,leaf='#565b5e')]
                o+=[W(x,2.2,4.7,7.2,bars=(2,1),head=None,frame=METAL),W(x,2.2,8.3,10.8,bars=(2,1),head=None,frame=METAL)];continue
            w=min(2.3,L/n-1.0)
            if i==3 and k%7==3:continue              # blank bays for ducts at the back
            o+=[W(x,w,z,z+2.3,bars=(2,1),head='flat',frame=METAL) for z in (1.3,4.9,8.5)]
        return o
    walls(m,add,-1.2,TOP,NEW,aops,lod,skip=sk)
    cornice(m,add,.55,.85,.07,STONE2,skip=sk,ops=aops)
    cornice(m,add,4.0,4.2,.1,skip=sk,ops=aops)
    cornice(m,add,11.35,11.6,.2,skip=sk)
    if not lod:                                            # piers between the laboratory windows
        for i in range(len(add)):
            def fn(f,L):
                n=max(1,int(L//3.3))
                if i in sk or L<6:return
                w=(L-.6)/n
                for k in range(n+1):
                    x=.3+k*w;wd=.42 if k in(0,n) else .24
                    bx(f,x-wd,x+wd,0,.2,.85,11.35,BASEC,'brick','bud')
            face(m,add[i],add[(i+1)%len(add)],fn)
    def porch(f,L):                                        # stone door surround of the addition
        x=bays(L,max(1,int(L//3.3)),.3)[max(1,int(L//3.3))//2]
        for s in (-1,1):bx(f,x+s*1.45-.3,x+s*1.45+.3,0,.4,-.3,3.6,STONE)
        bx(f,x-2.1,x+2.1,0,1.5,3.6,3.95,STONE)
        if lod:return
        bx(f,x-2.0,x+2.0,0,1.6,-.3,.15,STONE2,'concrete','bd')
        for s in (-1,1):lamp(f,x+s*2.2,2.4)
        bikes(f,x+3.0,6,.8);bench(f,x-3.6,.4);bin_(f,x-2.4,.8)
    face(m,add[0],add[1],porch)
    flat_roof(m,add,11.56,TOP,lod=lod,skip=sk)
    def back(f,L):
        n=max(1,int(L//3.3));C=bays(L,n,.3)
        for k,x in enumerate(C):
            if k%7!=3:continue
            if lod:q(f,x-.8,x+.8,0,12.3,.05,METAL,'metal');continue
            bx(f,x-.7,x+.7,0,.55,1.2,13.0,'#8d9092','metal_panel')
            for z in (3.6,6.6,9.6,12.0):bx(f,x-.76,x+.76,0,.6,z,z+.1,DARK,'metal')
            louvre(f,x,1.2,.1,1.1)
        if not lod:
            for x in (C[1],C[-2]):downpipe(f,x+1.65,11.9)
    face(m,R[3],R[4],back)
    if not lod:
        def dock(f,L):
            x=L*.5
            q(f,x-1.6,x+1.6,0,3.1,.012,'#6a6e70','metal')
            for z in range(1,12):q(f,x-1.58,x+1.58,z*.26,z*.26+.04,.02,DARK,'metal')
            bx(f,x-2,x+2,0,.9,3.3,3.45,METAL,'metal');bx(f,x-1.9,x+1.9,0,.5,-.3,.35,STONE2,'concrete')
        face(m,R[5],R[6],dock)
    for x,y,w,d,h in ((-24,31,4,2.6,1.9),(-8,27,3,2.4,1.5),(9,22,5,3,2.2),(28,17,4,2.6,1.8),(40,8,3,3,1.6),(-15,-4,3.4,2.4,1.7)):
        plant(m,x,y,11.56,w,d,h,lod)
    m.box(14,22,8,16,11.56,15.2,'brick',NEW,'d')                                   # lift and stair head
    cornice(m,[(14,8),(22,8),(22,16),(14,16)],15.0,15.2,.12)
    if not lod:
        for i in range(14):
            x=-30+i*5.2;y=29-i*1.45
            m.tube((x,y,11.56),(x,y,12.8+.5*(i%3)),.22,n=8,slot='metal',color=METAL)
            m.tube((x,y,12.8+.5*(i%3)),(x,y,13.0+.5*(i%3)),.34,.18,8,'metal',DARK)
        m.box(-28,6,20.0,20.9,11.9,12.6,'metal_panel','#8d9092','')                 # duct run
        for x in (-27,-18,-9,0,5):m.box(x,x+.2,20.2,20.7,11.56,11.9,'metal',DARK,'du')
draw.angle=A
build=turned(draw)
