"""Goodell Hall, UMass Amherst (toa-10702): the 1935 library on the east, the 1957-59 addition on the west.

KNOWN (record): outline and 22.9 m height.
READ (Lost UMass exhibit, UMass planning page): 1935 colonial revival / neoclassical brick library with a two-storey
 entry porch, white columns and arched first-floor windows; original 3 storeys (34,323 gsf); addition of 6 storeys
 (95,442 gsf); renovated 2025 with an entrance on Hicks Way; an east pediment window is mentioned.
INFERRED: which part of the ring is which (the floor areas fit a 37 x 42 m west block and a 22 x 51 m east block);
 the porch is the east projection of the ring that faces the Old Chapel.
MEASURED (2015 public laser scan): the addition steps up 8.3 / 11.8 / 15.5 / 17.1 m; the 1935 block has a hip cut off
 flat near 15.3 m behind a 12.6 m eave, an east cross gable, a portico roof near 15.4 m and a slender lantern to 22.9 m.
INVENTED: every dimension of windows, roof forms, the addition's facade and piers, penthouse, chimneys, doors, colours.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME='old_campus_goodell'
IDS=['toa-10702']
A=18
EV,DK,POD=12.6,15.3,8.3          # old block eave and flat deck, addition's lowest roof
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
            o+=[W(x,w*.85,6.8,9.3,bars=(2,3),head='key'),W(x,w*.85,10.0,11.45,bars=(2,1))]
        return o
    walls(m,old,-1.2,EV,OLD,ops,lod,skip={11})
    walls(m,old,POD,EV,OLD,None,lod,skip=set(range(11)))   # west face of the old block over the addition's lowest roof
    cornice(m,old,1.2,1.5,.1,skip={11},ops=ops)
    if not lod:cornice(m,old,6.15,6.35,.07,STONE2,skip={11})
    cornice(m,old,11.7,12.0,.14,FRAME,'wood',skip={11})
    cornice(m,old,12.35,EV,.45,FRAME,'wood',skip={11})
    if not lod:                                           # dentils on the street front
        for i in range(1,9):
            def fn(f,L):
                x=.3
                while x<L-.3:bx(f,x,x+.18,.14,.32,12.05,12.34,FRAME,'wood','bu');x+=.62
            face(m,old[i],old[(i+1)%len(old)],fn)
    # main roof: hip slopes cut off by a flat deck, as the scan shows
    lo=[(5.0,-25.9),(27.5,-25.9),(27.5,25.8),(5.0,25.8)];hi=[(10.6,-20.6),(22.2,-20.6),(22.2,20.6),(10.6,20.6)]
    for i in range(4):
        j=(i+1)%4;m.poly([(*lo[i],EV),(*lo[j],EV),(*hi[j],DK),(*hi[i],DK)],'roof_slate',SLATE)
    m.poly([(x,y,DK) for x,y in hi],'roof_membrane',MEMB)
    pitched(m,22.3,29.8,-14.5,14.3,EV+.02,14,'u',color=SLATE2,gable=OLD,lod=lod)
    for x,y in ((11,-18),(11,18),(21,-19),(21,19)):chimney(m,x,y,13,16.6,1.6,.9,lod)
    # lantern tower over the crossing
    def octo(z0,z1,r,slot,col,top=True):
        P=[(18.7+r*math.cos(math.pi*(i+.5)/4),r*math.sin(math.pi*(i+.5)/4)) for i in range(8)]
        for i in range(8):m.poly([(*P[i],z0),(*P[(i+1)%8],z0),(*P[(i+1)%8],z1),(*P[i],z1)],slot,col)
        if top:m.poly([(x,y,z1) for x,y in P],slot,col)
    octo(15.0,18.4,2.3,'brick',OLD);octo(18.4,18.75,2.55,'wood',FRAME);octo(18.75,21.3,1.6,'wood',FRAME)
    if not lod:
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            r=1.6*math.cos(math.pi/8)+.012;px,py=-dy*.42,dx*.42;cx,cy=18.7+dx*r,dy*r
            m.poly([(cx-px,cy-py,19.2),(cx+px,cy+py,19.2),(cx+px,cy+py,20.7),(cx-px,cy-py,20.7)],'glass',GLASS)
    for i in range(8):
        a0,a1=(math.pi*(i+.5)/4,math.pi*(i+1.5)/4)
        m.poly([(18.7+1.75*math.cos(a0),1.75*math.sin(a0),21.3),(18.7+1.75*math.cos(a1),1.75*math.sin(a1),21.3),(18.7,0,22.9)],'metal',COPPER)
    # ------------- two-storey porch on the east face
    u0=29.8;v0,v1=R[14][1],R[15][1];D=R[14][0]-u0
    def porch(f,L):
        if lod:
            bx(f,0,L,0,D,-.3,1.15,STONE2)
            for i in range(4):x=.6+i*(L-1.2)/3;bx(f,x-.33,x+.33,D-.85,D-.2,1.15,11.6,FRAME)
        else:
            bx(f,0,L,0,D,-.3,1.15,STONE2,'stone','bd')
            steps(f,1.2,L-1.2,1.15,D,.34)
            for i in range(4):column(f,.65+i*(L-1.3)/3,D-.55,1.15,11.6,.46)
            for x in (.3,L-.3):bx(f,x-.28,x+.28,0,.16,1.15,11.6,FRAME,'stone','bd')
            for x in (L/2-2.0,L/2+2.0):lamp(f,x,3.9)
            bench(f,-2.2,.4);bench(f,L+2.2,.4);bikes(f,L+4.0,5,1.0);bin_(f,-.5,D+.9)
        bx(f,0,L,0,D,11.6,12.6,FRAME,'stone','b')
        bx(f,-.25,L+.25,0,D+.25,12.6,12.9,FRAME,'stone','b')
        c=L/2;top=15.45
        f.poly([(.1,-D+.02,12.9),(L-.1,-D+.02,12.9),(c,-D+.02,top)],'stone',STONE)
        if not lod:
            A10=[(c+.95*math.cos(math.pi*2*i/12),13.85+.65*math.sin(math.pi*2*i/12)) for i in range(12)]
            G=[(c+1.2*math.cos(math.pi*2*i/12),13.85+.85*math.sin(math.pi*2*i/12)) for i in range(12)]
            f.poly([(x,-D,z) for x,z in A10],'glass',GLASS)
            for i in range(12):
                j=(i+1)%12;f.poly([(G[i][0],-D-.02,G[i][1]),(G[j][0],-D-.02,G[j][1]),(A10[j][0],-D-.02,A10[j][1]),(A10[i][0],-D-.02,A10[i][1])],'stone',STONE2)
        f.poly([(-.3,-D-.3,12.91),(c,-D-.3,top+.25),(c,0,top+.25),(-.3,0,12.91)],'roof_slate',SLATE)
        f.poly([(c,-D-.3,top+.25),(L+.3,-D-.3,12.91),(L+.3,0,12.91),(c,0,top+.25)],'roof_slate',SLATE)
        for p in ([(-.3,12.91),(c,top+.25)],[(c,top+.25),(L+.3,12.91)]):
            (xa,za),(xb,zb)=p
            f.poly([(xa,-D-.3,za-.3),(xb,-D-.3,zb-.3),(xb,-D-.3,zb),(xa,-D-.3,za)],'wood',FRAME)
            f.poly([(xa,0,za-.3),(xb,0,zb-.3),(xb,-D-.3,zb-.3),(xa,-D-.3,za-.3)],'wood',FRAME)
    face(m,(u0,v0),(u0,v1),porch)
    # ------------- 1957-59 addition: stepped, two storeys at the edge, then three, then four
    TOP=POD+.45;FL=3.15
    def bayn(L):return max(1,round(L/3.0))
    def aops(i,L):
        o=[]
        if L<4:return o
        n=bayn(L)
        for k,x in enumerate(bays(L,n,.3)):
            end=n>=6 and k in(0,n-1);mid=i==2 and abs(x-L/2)<4.1
            for s_ in range(2):
                z=1.45+s_*FL
                if mid:continue
                o+=[W(x,.65 if end else min(1.4,L/n-1.1),z,z+2.15,bars=(0,1) if end else (1,1),head='flat',frame=METAL,depth=.3,sill=s_==0)]
        if i==2:
                x=L/2
                o+=[W(x,4.4,.45,4.0,door=True,frame=METAL,leaf='#4c5052',depth=.6),
                    W(x,5.2,5.0,7.7,bars=(4,1),head=None,frame=METAL,depth=.5,sill=False)]
        return o
    def split(lo):return lambda i,L:[o for o in aops(i,L) if (o['z0']<4.4)==lo]
    walls(m,add,-1.2,4.45,CAST,split(True),lod,skip={0},slot='stone')     # cast-stone ground storey
    walls(m,add,4.45,TOP,NEW,split(False),lod,skip={0})
    cornice(m,add,.7,.95,.1,STONE2,skip={0},ops=aops)
    cornice(m,add,4.25,4.55,.18,skip={0},ops=aops)
    flat_roof(m,add,POD,TOP,lod=lod,skip={0})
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
                    bx(f,x-wd,x+wd,0,.22,4.55,TOP-.3,PIER,'brick','bud')
            face(m,add[i],add[(i+1)%len(add)],fn)
    def tier(ring,z0,deck,sill,head,skip=()):
        top=deck+.45
        def ops(i,L):
            if L<4:return []
            n=bayn(L)
            return [W(x,min(1.9,L/n-.9),sill,head,bars=(2,0),head=None,frame=METAL,depth=.25) for x in bays(L,n,.3)]
        walls(m,ring,z0,top,NEW,ops,lod,skip=set(skip))
        flat_roof(m,ring,deck,top,lod=lod,skip=skip)
    tier([(-24.7,-19.0),(5.28,-19.0),(5.28,19.0),(-24.7,19.0)],POD,11.8,8.95,10.9,skip={1})
    tier([(-16.5,-12.7),(5.3,-12.7),(5.3,13.5),(-16.5,13.5)],11.8,15.5,12.55,14.5)
    tier([(-23.0,-5.5),(-16.52,-5.5),(-16.52,6.0),(-23.0,6.0)],11.8,15.6,12.55,14.5,skip={1})
    tier([(-12.0,-1.7),(1.5,-1.7),(1.5,1.7),(-12.0,1.7)],15.5,16.75,15.8,16.4)
    def frontis(f,L):                                       # limestone frame of the stair window
        x=L/2
        for s_ in (-1,1):bx(f,x+s_*3.0-.4,x+s_*3.0+.4,0,.34,4.55,8.5,STONE)
        bx(f,x-3.5,x+3.5,0,.42,7.75,8.25,STONE);bx(f,x-3.5,x+3.5,0,.46,8.5,8.76,STONE)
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
    for x,y,w,d,h in ((-29,13,3.0,2.4,.6),(-29,-13,2.6,2.4,.6)):plant(m,x,y,POD,w,d,h,lod)
    def rear(f,L):
        if lod:return
        for x in (L*.18,L*.82):louvre(f,x,2.0,.1,1.0)
    face(m,add[1],add[2],rear)
    def svc(f,L):
        if lod:return
        x=L/2;q(f,x-.55,x+.55,0,2.2,.02,'#59615f','metal');bx(f,x-.9,x+.9,0,.7,2.35,2.5,METAL,'metal');lamp(f,x+1.0,1.9)
        downpipe(f,.3,TOP-.4);downpipe(f,L-.3,TOP-.4)
    face(m,add[4],add[5],svc)
draw.angle=A
build=turned(draw)
