"""Goodell Hall, UMass Amherst (toa-10702): the 1935 library on the east, the 1957-59 addition on the west.

KNOWN (record): outline and 22.9 m height.
READ (Lost UMass exhibit, UMass planning page): 1935 colonial revival / neoclassical brick library with a two-storey
 entry porch, white columns and arched first-floor windows; original 3 storeys (34,323 gsf); addition of 6 storeys
 (95,442 gsf); renovated 2025 with an entrance on Hicks Way; an east pediment window is mentioned.
INFERRED: which part of the ring is which (the floor areas fit a 37 x 42 m west block and a 22 x 51 m east block);
 the porch is the east projection of the ring that faces the Old Chapel.
INVENTED: every dimension of windows, roof forms, the addition's facade and piers, penthouse, chimneys, doors, colours.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME='old_campus_goodell'
IDS=['toa-10702']
A=18
OLD='#96503f';NEW='#9d5b47';PIER='#8d4e3d';CAST='#b4ad9d'

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A)
    add=[R[8],R[1],R[2],R[3],R[4],R[5],R[6],R[7]]
    old=[R[8],R[9],R[10],R[11],R[12],R[13],R[16],R[17],R[18],R[19],R[0],R[1]]
    # ------------- 1935 block
    def ops(i,L):
        if i==11 or L<2.4:return []
        n=max(1,int(L/3.6+.35));o=[]
        for k,x in enumerate(bays(L,n,.25 if n>2 else 0)):
            w=min(1.9,L/n-.9)
            door=i==5 and k==n//2
            if door:o+=[W(x,2.6,1.15,5.9,door=True,arch=True,stonearch=True,frame=FRAME,leaf='#3f3a34')]
            else:o+=[W(x,w,1.9,5.7,arch=True,bars=(2,3)),W(x,.95 if w<1.5 else 1.5,.2,.95,bars=(1,0),sill=False,head=None)]
            if i==5:
                if door:o+=[W(x,2.2,6.8,9.2,bars=(3,2),head='key')]
                else:o+=[W(x,1.4,6.8,9.2,bars=(2,3),head='key')]
                continue
            o+=[W(x,w*.85,6.8,9.3,bars=(2,3),head='key'),W(x,w*.85,10.3,12.0,bars=(2,1))]
        return o
    walls(m,old,-1.2,13.2,OLD,ops,lod,skip={11})
    cornice(m,old,1.2,1.5,.1,skip={11},ops=ops)
    if not lod:cornice(m,old,6.15,6.35,.07,STONE2,skip={11})
    cornice(m,old,12.3,12.65,.14,FRAME,'wood',skip={11})
    cornice(m,old,12.95,13.2,.5,FRAME,'wood',skip={11})
    if not lod:                                           # dentils on the street front
        for i in range(1,9):
            def fn(f,L):
                x=.3
                while x<L-.3:bx(f,x,x+.18,.14,.32,12.66,12.94,FRAME,'wood','bu');x+=.62
            face(m,old[i],old[(i+1)%len(old)],fn)
    pitched(m,5.3,27.0,-25.6,25.4,13.2,24,'v',hip=True,color=SLATE,lod=lod)
    pitched(m,15.5,29.8,-14.5,14.3,13.22,17,'u',color=SLATE2,gable=OLD,lod=lod,ends=(False,True))
    for x,y in ((10,-18),(10,18),(21,-21),(21,21)):chimney(m,x,y,14,18.9,1.6,.9,lod)
    # pediment window and raking moulding
    def fn(f,L):
        c=L/2;h=c*math.tan(math.radians(17))
        if lod:return
        A10=[(c+1.3*math.cos(math.pi*2*i/12),14.9+1.0*math.sin(math.pi*2*i/12)) for i in range(12)]
        f.poly([(x,-.02,z) for x,z in A10],'glass',GLASS)
        G=[(c+1.6*math.cos(math.pi*2*i/12),14.9+1.3*math.sin(math.pi*2*i/12)) for i in range(12)]
        for i in range(12):
            j=(i+1)%12;f.poly([(G[i][0],-.05,G[i][1]),(G[j][0],-.05,G[j][1]),(A10[j][0],-.05,A10[j][1]),(A10[i][0],-.05,A10[i][1])],'stone',STONE)
        for k in (-.45,.45):q(f,c+k-.03,c+k+.03,14.0,15.8,.04,FRAME,'wood')
    face(m,(29.8,-14.5),(29.8,14.3),fn)
    # ------------- two-storey porch on the east face
    u0=29.8;v0,v1=R[14][1],R[15][1];D=R[14][0]-u0
    def porch(f,L):
        if lod:
            bx(f,0,L,0,D,-.3,1.15,STONE2)
            for i in range(4):x=.6+i*(L-1.2)/3;bx(f,x-.33,x+.33,D-.85,D-.2,1.15,9.6,FRAME)
        else:
            bx(f,0,L,0,D,-.3,1.15,STONE2,'stone','bd')
            steps(f,1.2,L-1.2,1.15,D,.34)
            for i in range(4):column(f,.65+i*(L-1.3)/3,D-.55,1.15,9.6,.4)
            for x in (.3,L-.3):bx(f,x-.28,x+.28,0,.16,1.15,9.6,FRAME,'stone','bd')
            for x in (L/2-2.0,L/2+2.0):lamp(f,x,3.9)
            bench(f,-2.2,.4);bench(f,L+2.2,.4);bikes(f,L+4.0,5,1.0);bin_(f,-.5,D+.9)
        bx(f,0,L,0,D,9.6,10.35,FRAME,'stone','b')
        bx(f,-.25,L+.25,0,D+.25,10.35,10.65,FRAME,'stone','b')
        c=L/2;top=12.9
        f.poly([(.1,-D+.02,10.65),(L-.1,-D+.02,10.65),(c,-D+.02,top)],'stone',STONE)
        f.poly([(-.3,-D-.3,10.66),(c,-D-.3,top+.25),(c,0,top+.25),(-.3,0,10.66)],'roof_slate',SLATE)
        f.poly([(c,-D-.3,top+.25),(L+.3,-D-.3,10.66),(L+.3,0,10.66),(c,0,top+.25)],'roof_slate',SLATE)
        for p in ([(-.3,10.66),(c,top+.25)],[(c,top+.25),(L+.3,10.66)]):
            (xa,za),(xb,zb)=p
            f.poly([(xa,-D-.3,za-.3),(xb,-D-.3,zb-.3),(xb,-D-.3,zb),(xa,-D-.3,za)],'wood',FRAME)
            f.poly([(xa,0,za-.3),(xb,0,zb-.3),(xb,-D-.3,zb-.3),(xa,-D-.3,za-.3)],'wood',FRAME)
    face(m,(u0,v0),(u0,v1),porch)
    # ------------- 1957-59 addition: six floors of narrow windows between brick piers
    TOP=20.6;FL=3.15
    def bayn(L):return max(1,round(L/3.0))
    def aops(i,L):
        o=[]
        if L<4:return o
        n=bayn(L)
        for k,x in enumerate(bays(L,n,.3)):
            end=n>=6 and k in(0,n-1);mid=i==2 and abs(x-L/2)<4.1
            for s in range(6):
                z=1.45+s*FL
                if mid and s<5:continue
                if i==0 and z+2.2<13.4:continue
                if s==5:                                   # attic storey: squat paired lights
                    o+=[W(x,.7 if end else min(1.9,L/n-.9),z+.15,z+1.75,bars=(1 if end else 2,0),head=None,frame=METAL,depth=.25)]
                else:
                    o+=[W(x,.65 if end else min(1.4,L/n-1.1),z,z+2.15,bars=(0,1) if end else (1,1),head='flat',frame=METAL,depth=.3,sill=s in(0,4))]
        if i==2:
                x=L/2
                o+=[W(x,4.4,.45,4.0,door=True,frame=METAL,leaf='#4c5052',depth=.6),
                    W(x,5.2,5.1,15.9,bars=(4,8),head=None,frame=METAL,depth=.5,sill=False)]
        return o
    def split(lo):return lambda i,L:[o for o in aops(i,L) if (o['z0']<4.4)==lo]
    walls(m,add,-1.2,4.45,CAST,split(True),lod,low={0:13.0},slot='stone')     # cast-stone ground storey
    walls(m,add,4.45,TOP,NEW,split(False),lod,low={0:13.0})
    cornice(m,add,.7,.95,.1,STONE2,skip={0},ops=aops)
    cornice(m,add,4.25,4.55,.18,skip={0},ops=aops)
    cornice(m,add,16.45,16.9,.3,skip={0})
    cornice(m,add,19.55,19.85,.22)
    flat_roof(m,add,19.7,TOP,lod=lod)
    if not lod:
        for i in (1,2,3,7):
            def fn(f,L):
                n=bayn(L)
                if L<4:return
                w=(L-.6)/n
                for k in range(n+1):
                    if i==2 and abs(.3+k*w-L/2)<3.9:continue
                    if n>=6 and k in(1,n-1):continue
                    x=.3+k*w;wd=.55 if k in(0,n) else .28
                    bx(f,x-wd,x+wd,0,.22,4.55,16.45,PIER,'brick','bud')
            face(m,add[i],add[(i+1)%len(add)],fn)
    def frontis(f,L):                                       # limestone frame of the stair window
        x=L/2
        for s in (-1,1):bx(f,x+s*3.0-.4,x+s*3.0+.4,0,.34,4.55,17.4,STONE)
        bx(f,x-3.5,x+3.5,0,.42,15.95,16.45,STONE);bx(f,x-3.5,x+3.5,0,.46,16.9,17.15,STONE)
        if lod:return
        for z in (8.1,11.25,14.4):bx(f,x-2.6,x+2.6,-.42,.02,z-.35,z+.1,'#6f7577','metal_panel')
    face(m,add[2],add[3],frontis)
    def entry(f,L):                                        # Hicks Way door
        x=L/2
        bx(f,x-3.2,x+3.2,0,1.9,4.05,4.4,STONE)
        if lod:return
        for s in (-1,1):
            bx(f,x+s*2.55-.25,x+s*2.55+.25,0,.28,.45,4.05,STONE);lamp(f,x+s*3.1,2.7)
            f.tube((x+s*3.0,-1.75,.4),(x+s*3.0,-1.75,4.05),.09,n=8,slot='metal',color=DARK,caps=False)
        bx(f,x-3.2,x+3.2,0,2.0,-.3,.45,STONE2,'stone','bd');steps(f,x-2.8,x+2.8,.45,2.0,.34,False)
        bikes(f,x+4.2,8,1.2);bench(f,x-5.6,.5);bin_(f,x-3.9,.7)
    face(m,add[2],add[3],entry)
    # penthouse, plant, and the stair head on the south bump
    ph=[(-24,-9),(-6,-9),(-6,10),(-24,10)]
    walls(m,ph,19.7,22.7,'#8e4f40',lambda i,L:[W(x,1.6,20.5,21.8,bars=(3,0),sill=False,head=None,frame=METAL) for x in bays(L,3)] if i%2==0 else [],lod)
    cornice(m,ph,22.6,22.9,.2);m.poly([(x,y,22.9) for x,y in ph],'roof_membrane',MEMB)
    for x,y,w,d,h in ((-27,15,3.4,2.6,1.6),(-12,16,4,2.4,1.5),(-2,-13,3,3,1.8),(-27,-14,2.6,2.6,1.3)):plant(m,x,y,19.7,w,d,h,lod)
    def rear(f,L):
        if lod:return
        for x in (L*.18,L*.82):louvre(f,x,2.0,.1,1.0)
    face(m,add[1],add[2],rear)
    def svc(f,L):
        if lod:return
        x=L/2;q(f,x-.55,x+.55,0,2.2,.02,'#59615f','metal');bx(f,x-.9,x+.9,0,.7,2.35,2.5,METAL,'metal');lamp(f,x+1.0,1.9)
        downpipe(f,.3,19.5);downpipe(f,L-.3,19.5)
    face(m,add[4],add[5],svc)
draw.angle=A
build=turned(draw)
