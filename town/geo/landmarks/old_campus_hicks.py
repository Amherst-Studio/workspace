"""Curry Hicks Cage, UMass Amherst (toa-10641): 1931 Physical Education Building and its 1984 south addition.

KNOWN (record): outline and 20.4 m height.
READ (search snippets of the UMass YouMass entry and Wikipedia; YouMass page itself not opened): built 1931,
 Clinton F. Goodwin; classical revival with an arch and broken pediment at the centre of the east front; the cage
 had a glass roof, since covered; the 1984 addition to the south has a central glass skylight that comes down to the
 entrance doors.
INFERRED: which parts of the ring are the hall (46 x 55 m west block), the east office front and the 1984 addition.
INVENTED: brick and limestone colours, window shapes and counts, roof pitch and ridge monitor, the pediment's
 design, doors, steps, plant. No photo was seen.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME='old_campus_hicks'
IDS=['toa-10641']
A=17
BRICK='#99503f';HALL='#92503f';NEW='#a05a47'

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A)
    cage=[(-32.2,33.9),(-32,3.4),(-31.8,-21.5),(14.5,-21.5),R[9],R[20],(14.5,33.9)]
    east=[R[i] for i in range(9,21)]
    south=[R[i] for i in range(0,8)]
    # ------------- the cage hall
    EAVE=13.4
    def hops(i,L):
        if L<9 or i in(3,4,5) and L<17:return []
        n=max(2,round(L/5.6));o=[]
        for k,x in enumerate(bays(L,n,.8)):
            if i==2:                                       # south side: high windows above the addition roof
                u=cage[2][0]+x
                if u<12 and not -14.5<u<-1.5:o+=[W(x,2.6,8.9,11.9,arch=True,bars=(2,1),depth=.3)]
                if u<12:continue
            o+=[W(x,2.6,4.6,11.6,arch=True,bars=(2,4),depth=.3),W(x,2.2,1.0,2.9,bars=(2,1),head='flat')]
        return o
    walls(m,cage,-1.2,EAVE,HALL,hops,lod)
    cornice(m,cage,.5,.8,.1,STONE2)
    cornice(m,cage,3.55,3.85,.08,skip={2},ops=hops)
    cornice(m,cage,12.55,12.8,.1)
    cornice(m,cage,13.1,13.4,.3)
    if not lod:
        for i in (0,1,6):
            def fn(f,L):
                n=max(2,round(L/5.6));w=(L-1.6)/n
                for k in range(n+1):
                    x=.8+k*w;bx(f,x-.45,x+.45,0,.28,.8,12.55,'#8a4737','brick','bd')
                    bx(f,x-.52,x+.52,0,.36,12.0,12.25,STONE)
            face(m,cage[i],cage[(i+1)%len(cage)],fn)
    u0,u1,v0,v1=-31.8,14.5,-21.5,33.9;cu=(u0+u1)/2
    ridge=pitched(m,u0,u1,v0,v1,EAVE,14.5,'v',color=SLATE,gable=HALL,lod=lod,over=.4)
    # covered glass roof: a raised monitor along the ridge
    w=4.0;t=math.tan(math.radians(14.5));zb=ridge-w*t-.1;zt=ridge+.55
    for s in (-1,1):
        x=cu+s*w;p=[(x,v0+4,zb),(x,v1-4,zb),(x,v1-4,zt),(x,v0+4,zt)]
        m.poly(p if s>0 else p[::-1],'metal_panel','#7d8587')
        if not lod:
            for k in range(15):
                y=v0+4.6+k*3.1;p=[(x+s*.012,y,zb+.45),(x+s*.012,y+2.4,zb+.45),(x+s*.012,y+2.4,zt-.2),(x+s*.012,y,zt-.2)]
                m.poly(p if s>0 else p[::-1],'glass',GLASS2)
    for y,d in ((v0+4,1),(v1-4,-1)):                       # close the ends of the monitor
        p=[(cu-w,y,zb),(cu,y,ridge),(cu+w,y,zb),(cu+w,y,zt),(cu-w,y,zt)]
        m.poly(p if d>0 else p[::-1],'metal_panel','#70787a')
    pitched(m,cu-w,cu+w,v0+4,v1-4,zt,11,'v',over=.25,color='#6c7476',gable='#7d8587',lod=lod)
    for v,a_,b_ in ((v1,(u1,v1),(u0,v1)),(v0,(u0,v0),(u1,v0))):   # gable lunettes and stone coping
        def fn(f,L):
            c=L/2;rz=EAVE+c*t
            r=3.2;A10=[(c+r*math.cos(math.pi-math.pi*i/10),14.2+r*math.sin(math.pi-math.pi*i/10)) for i in range(11)]
            f.poly([(x,-.02,z) for x,z in reversed(A10)],'glass',GLASS)
            if lod:return
            for s in (-1,1):                               # brick strips and blind arches on the gable
                for dx in (5.6,12.4):                     # arch crowns kept under the rake
                    x=c+s*dx;zt=min(16.2,EAVE+(c-dx-1.0)*t-1.45)
                    q(f,x-1.0,x+1.0,13.75,zt,.012,'#7c4236')
                    f.poly([(x+1.0*math.cos(math.pi*k/6),-.012,zt+1.0*math.sin(math.pi*k/6)) for k in range(7)],'brick','#7c4236')
                    bx(f,x-1.15,x+1.15,0,.09,13.6,13.75,STONE)
                    bx(f,x-.13,x+.13,0,.06,zt+.9,zt+1.25,STONE)
                for dx in (3.9,9.0,15.7,22.0):
                    x=c+s*dx;bx(f,x-.28,x+.28,0,.16,13.4,EAVE+(c-dx-.4)*t-.15,'#8a4737','brick','bd')
            G=[(c+(r+.35)*math.cos(math.pi-math.pi*i/10),14.2+(r+.35)*math.sin(math.pi-math.pi*i/10)) for i in range(11)]
            for a,bb,cc,d in zip(A10,A10[1:],G[1:],G):f.poly([(d[0],-.05,d[1]),(a[0],-.05,a[1]),(bb[0],-.05,bb[1]),(cc[0],-.05,cc[1])],'stone',STONE)
            bx(f,c-r-.4,c+r+.4,0,.14,13.95,14.2,STONE)
            for k in (-2,-1,0,1,2):
                x=c+k*1.05;q(f,x-.04,x+.04,14.2,14.2+math.sqrt(r*r-(k*1.05)**2)-.05,.035,FRAME,'wood')
        face(m,a_,b_,fn)
    # ------------- east front: offices with the classical centre
    def eops(i,L):
        if i==11 or L<2.4:return []
        o=[];n=max(1,int(L/3.4+.2))
        for k,x in enumerate(bays(L,n,.3 if n>2 else 0)):
            if i==5 and abs(x-L/2)<4:continue
            w=min(1.5,L/n-.8)
            o+=[W(x,w,.9,3.3,bars=(2,2),head='flat'),W(x,w,4.6,7.4,bars=(2,3),head='key'),W(x,w,8.7,10.9,bars=(2,2))]
        if i==5:
            o+=[W(L/2,3.4,.35,6.6,arch=True,stonearch=True,door=True,frame=FRAME,depth=.7),W(L/2,2.2,8.7,11.2,bars=(3,2))]
        return o
    walls(m,east,-1.2,12.0,BRICK,eops,lod,skip={11})
    cornice(m,east,3.8,4.1,.1,skip={11},ops=eops)
    cornice(m,east,11.3,11.55,.12,FRAME,'wood',skip={11})
    cornice(m,east,11.75,12.0,.42,FRAME,'wood',skip={11})
    pitched(m,19.2,34.3,-25.5,-2.4,12.0,27,'v',hip=True,color=SLATE,lod=lod)
    pitched(m,18.9,34.0,15.4,38.3,12.0,27,'v',hip=True,color=SLATE,lod=lod)
    pitched(m,19.2,36.6,-2.6,15.5,12.02,25,'u',color=SLATE2,gable=BRICK,lod=lod)
    m.poly([(14.5,-1.7,11.7),(19.3,-1.7,11.7),(19.3,14.2,11.7),(14.5,14.2,11.7)],'roof_membrane',MEMB)
    for x,y in ((27,-18),(27,31),(23,3)):chimney(m,x,y,13,17.4,1.5,.9,lod)
    def centre(f,L):
        c=L/2
        for s in (-1,1):                                   # limestone piers either side of the arch
            bx(f,c+s*3.0-.55,c+s*3.0+.55,0,.4,.3,7.57,STONE)
            if not lod:
                bx(f,c+s*3.0-.66,c+s*3.0+.66,0,.52,.33,1.0,STONE2)
                bx(f,c+s*3.0-.66,c+s*3.0+.66,0,.52,7.25,7.6,STONE2);lamp(f,c+s*4.6,3.2)
            bx(f,c+s*(L/2-.5)-.45,c+s*(L/2-.5)+.45,0,.18,.3,11.3,STONE)
        bx(f,c-4.0,c+4.0,0,.55,7.6,8.15,STONE)
        for s in (-1,1):                                   # broken pediment
            a=(c+s*4.1,8.15);bb=(c+s*1.35,9.35)
            P=[a,bb] if s<0 else [bb,a]
            (xa,za),(xb,zb)=P
            f.poly([(xa,-.6,za),(xb,-.6,zb),(xb,-.6,zb+.34),(xa,-.6,za+.34)],'stone',STONE)
            f.poly([(xa,-.6,za+.34),(xb,-.6,zb+.34),(xb,0,zb+.34),(xa,0,za+.34)],'stone',STONE2)
            f.poly([(xa,0,za),(xb,0,zb),(xb,-.6,zb),(xa,-.6,za)],'stone',STONE2)
            x=bb[0];p=[(x,-.6,9.35),(x,0,9.35),(x,0,9.69),(x,-.6,9.69)]
            f.poly(p if s<0 else p[::-1],'stone',STONE)
        if not lod:
            bx(f,c-.3,c+.3,0,.45,8.15,8.7,STONE,'stone','bd')
            f.tube((c,-.25,8.7),(c,-.25,9.0),.12,.3,8,'stone',STONE,False)
            f.tube((c,-.25,9.0),(c,-.25,9.6),.3,.06,8,'stone',STONE)
            bx(f,c-3.4,c+3.4,0,1.2,-.3,.35,STONE2,'stone','bd');steps(f,c-3.0,c+3.0,.35,1.2,.36,False)
    face(m,(36.6,-2.6),(36.6,15.5),centre)
    # ------------- 1984 south addition with the glass spine over the door
    TOP=8.4;g0,g1=-13.2,-3.0
    def sops(i,L):
        if i==7 or L<2.5:return []
        o=[];n=max(1,int(L/3.6))
        for k,x in enumerate(bays(L,n,.3)):
            if i==3 and g0-R[3][0]-1.2<x<g1-R[3][0]+1.2:continue
            o+=[W(x,1.7,1.0,3.0,bars=(1,0),frame=METAL,head=None),W(x,1.7,4.7,6.7,bars=(1,0),frame=METAL,head=None)]
        if i==3:
            o+=[W((g0+g1)/2-R[3][0],g1-g0-1.0,.12,7.7,door=True,frame=METAL,leaf='#44494c',depth=.5,glass=GLASS2)]
        return o
    walls(m,south,-1.2,TOP,NEW,sops,lod,skip={7})
    cornice(m,south,3.6,3.95,.1,STONE2,skip={7},ops=sops)
    cornice(m,south,.55,.85,.09,STONE2,skip={7},ops=sops)
    cornice(m,south,7.35,7.6,.12,skip={7},ops=sops)
    if not lod:
        for i in (0,1,2,4,5,6):
            def fn(f,L):
                if L<6:return
                n=max(1,int(L/3.6));w=(L-.6)/n
                for k in range(n+1):bx(f,.3+k*w-.25,.3+k*w+.25,0,.18,.85,7.35,'#8f4c3b','brick','bud')
            face(m,south[i],south[i+1],fn)
    flat_roof(m,south,7.7,TOP,lod=lod,skip={7})
    ya=R[3][1]-.35;yb=-21.6;cg=(g0+g1)/2
    za,zb,ea,eb=10.4,12.6,8.7,11.0                        # ridge and eaves, front and back
    m.poly([(g0,ya,ea),(cg,ya,za),(cg,yb,zb),(g0,yb,eb)],'glass',GLASS2)
    m.poly([(cg,ya,za),(g1,ya,ea),(g1,yb,eb),(cg,yb,zb)],'glass',GLASS2)
    m.poly([(g0,ya,7.7),(g1,ya,7.7),(g1,ya,ea),(cg,ya,za),(g0,ya,ea)],'glass',GLASS)
    m.poly([(g0,yb,7.7),(g0,ya,7.7),(g0,ya,ea),(g0,yb,eb)],'glass',GLASS)
    m.poly([(g1,ya,7.7),(g1,yb,7.7),(g1,yb,eb),(g1,ya,ea)],'glass',GLASS)
    if not lod:
        def bar(p,q_,r=.07):m.tube(p,q_,r,n=4,slot='metal',color=FRAME,caps=False)
        for k in range(8):
            t=k/7;y=ya+(yb-ya)*t;r=za+(zb-za)*t;e=ea+(eb-ea)*t
            bar((g0,y,e+.02),(cg,y,r+.02));bar((cg,y,r+.02),(g1,y,e+.02))
            bar((g0-.02,y,7.7),(g0-.02,y,e));bar((g1+.02,y,7.7),(g1+.02,y,e))
        bar((cg,ya,za+.04),(cg,yb,zb+.04),.11);bar((g0,ya,ea),(g0,yb,eb),.11);bar((g1,ya,ea),(g1,yb,eb),.11)
        for k in range(1,5):
            x=g0+(g1-g0)*k/5;bar((x,ya-.02,7.7),(x,ya-.02,ea+(za-ea)*(1-abs(x-cg)/(cg-g0))),.05)
    def door(f,L):
        x=cg-R[3][0]
        bx(f,x-5.6,x+5.6,0,1.5,3.7,4.1,STONE)
        if lod:return
        for s in (-1,1):
            f.tube((x+s*5.2,-1.35,0),(x+s*5.2,-1.35,3.7),.09,n=8,slot='metal',color=DARK,caps=False);lamp(f,x+s*5.5,2.6)
        bx(f,x-5.4,x+5.4,0,1.6,-.3,.12,STONE2,'concrete','bd')
        bikes(f,x+6.4,7,.9);bench(f,x-7.5,.45);bin_(f,x-5.9,1.2)
        for s in (-1,1):                                   # limestone jambs of the glazed entry
            bx(f,x+s*4.75-.35,x+s*4.75+.35,0,.3,-.3,8.44,STONE)
    face(m,R[3],R[4],door)
    for x,y in ((-23,-31),(6,-30)):plant(m,x,y,7.7,4,2.8,1.6,lod)
    def back(f,L):
        if lod:return
        for x in (6,L-6):downpipe(f,x,13)
        x=L/2;q(f,x-1.0,x+1.0,0,2.4,.02,'#59615f','metal');bx(f,x-1.4,x+1.4,0,.9,2.6,2.75,METAL,'metal')
    face(m,R[21],R[22],back)
draw.angle=A
build=turned(draw)
