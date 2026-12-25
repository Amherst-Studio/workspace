"""Curry Hicks Cage, UMass Amherst (toa-10641): 1931 Physical Education Building and its 1984 south addition.

KNOWN (record): outline and 20.4 m height.
READ (search snippets of the UMass YouMass entry and Wikipedia; YouMass page itself not opened): built 1931,
 Clinton F. Goodwin; classical revival with an arch and broken pediment at the centre of the east front; the cage
 had a glass roof, since covered; the 1984 addition to the south has a central glass skylight that comes down to the
 entrance doors.
INFERRED: which parts of the ring are the hall (46 x 55 m west block), the east office front and the 1984 addition.
MEASURED (2015 public laser scan): the cage has one plain hip roof (eaves 6.5 m, ridge 19.8 m, 30 degrees); the
 east offices are flat at 11 m; the link 9.5 m; a flat 8.4 m band behind a one-storey (3.6 m) addition, whose glass
 gable spine peaks at 12.3 m.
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
    east=[R[i] for i in range(10,20)]
    south=[R[i] for i in range(0,8)]
    # ------------- the cage hall
    EAVE=6.45
    def hops(i,L):
        if L<9 or i in(3,4,5) and L<17:return []
        n=max(2,round(L/5.6));o=[]
        for k,x in enumerate(bays(L,n,.8)):
            if i==2:                                       # south side: most of it is behind the addition
                u=cage[2][0]+x
                if -28.6<u<11.1:continue
            o+=[W(x,2.6,1.0,5.6,arch=True,bars=(2,3),depth=.3)]
        return o
    walls(m,cage,-1.2,EAVE,HALL,hops,lod)
    cornice(m,cage,.5,.8,.1,STONE2,ops=hops)
    cornice(m,cage,5.95,6.15,.1,ops=hops)
    cornice(m,cage,6.2,EAVE,.3)
    if not lod:
        for i in (0,1,6):
            def fn(f,L):
                n=max(2,round(L/5.6));w=(L-1.6)/n
                for k in range(n+1):
                    x=.8+k*w;bx(f,x-.45,x+.45,0,.28,.8,5.95,'#8a4737','brick','bd')
                    bx(f,x-.52,x+.52,0,.36,5.4,5.65,STONE)
            face(m,cage[i],cage[(i+1)%len(cage)],fn)
    pitched(m,-31.9,14.5,-21.5,33.9,EAVE,29.9,'v',hip=True,color=SLATE,lod=lod,over=.4)
    # the two-storey band between the cage and the addition
    band_=[(-26.9,-24.7),(9.4,-24.7),(9.4,-16.0),(-26.9,-16.0)]
    def bops(i,L):
        if i!=0:return []
        return [W(x,1.7,4.7,6.7,bars=(1,0),frame=METAL,head=None) for x in bays(L,int(L/3.6),.6) if not 11.9<x<23.9]
    walls(m,band_,3.3,8.8,NEW,bops,lod)
    flat_roof(m,band_,8.35,8.8,lod=lod)
    # ------------- east front: offices with the classical centre
    def eops(i,L):
        if i==9 or L<2.4:return []
        o=[];n=max(1,int(L/3.4+.2))
        for k,x in enumerate(bays(L,n,.3 if n>2 else 0)):
            if i==4 and abs(x-L/2)<4:continue
            w=min(1.5,L/n-.8)
            o+=[W(x,w,.9,3.3,bars=(2,2),head='flat'),W(x,w,4.6,7.4,bars=(2,3),head='key'),W(x,w,8.6,10.6,bars=(2,2))]
        if i==4:
            o+=[W(L/2,3.4,.35,6.6,arch=True,stonearch=True,door=True,frame=FRAME,depth=.7),W(L/2,2.2,8.6,10.8,bars=(3,2))]
        return o
    walls(m,east,-1.2,11.5,BRICK,eops,lod,skip={9})
    face(m,east[9],east[0],lambda f,L:wall(f,L,9.7,11.5,BRICK,(),lod))
    cornice(m,east,3.8,4.1,.1,skip={9},ops=eops)
    cornice(m,east,10.95,11.15,.12,FRAME,'wood',ops=eops)
    cornice(m,east,11.18,11.27,.4,FRAME,'wood')
    flat_roof(m,east,10.95,11.5,lod=lod)
    link=[(14.5,-1.8),(19.2,-1.8),(19.2,14.1),(14.5,14.1)]
    def lops(i,L):
        if i not in(0,2):return []
        return [W(L/2,1.6,.9,3.3,bars=(2,2),head='flat'),W(L/2,1.6,4.6,7.4,bars=(2,3),head='flat')]
    walls(m,link,-1.2,10.0,BRICK,lops,lod,skip={1,3})
    face(m,link[3],link[0],lambda f,L:wall(f,L,6.0,10.0,BRICK,(),lod))
    flat_roof(m,link,9.5,10.0,lod=lod,skip={1})
    chimney(m,27,36,10.95,12.6,1.8,1.4,lod);chimney(m,20.4,.4,10.95,12.6,1.6,1.4,lod)
    def centre(f,L):
        c=L/2
        for s in (-1,1):                                   # limestone piers either side of the arch
            bx(f,c+s*3.0-.55,c+s*3.0+.55,0,.4,.3,7.57,STONE)
            if not lod:
                bx(f,c+s*3.0-.66,c+s*3.0+.66,0,.52,.33,1.0,STONE2)
                bx(f,c+s*3.0-.66,c+s*3.0+.66,0,.52,7.25,7.6,STONE2);lamp(f,c+s*4.6,3.2)
            bx(f,c+s*(L/2-.5)-.45,c+s*(L/2-.5)+.45,0,.18,.3,10.95,STONE)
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
    # ------------- 1984 south addition: one storey, with the glass spine over the door
    TOP=4.0;g0,g1=-14.6,-3.2
    def sops(i,L):
        if i==7 or L<2.5:return []
        o=[];n=max(1,int(L/3.6))
        for k,x in enumerate(bays(L,n,.3)):
            if i==3 and g0-R[3][0]-1.2<x<g1-R[3][0]+1.2:continue
            o+=[W(x,1.7,1.0,3.0,bars=(1,0),frame=METAL,head=None)]
        if i==3:
            o+=[W((g0+g1)/2-R[3][0],g1-g0-1.0,.12,3.2,door=True,frame=METAL,leaf='#44494c',depth=.5,glass=GLASS2)]
        return o
    walls(m,south,-1.2,TOP,NEW,sops,lod,skip={7})
    cornice(m,south,.55,.85,.09,STONE2,skip={7},ops=sops)
    if not lod:
        for i in (0,1,2,4,5,6):
            def fn(f,L):
                if L<6:return
                n=max(1,int(L/3.6));w=(L-.6)/n
                for k in range(n+1):bx(f,.3+k*w-.25,.3+k*w+.25,0,.18,.85,3.6,'#8f4c3b','brick','bud')
            face(m,south[i],south[i+1],fn)
    flat_roof(m,south,3.5,TOP,lod=lod,skip={7})
    ya=-36.0;yb=-24.7;cg=(g0+g1)/2;ea,za=8.2,12.3
    spine=[(g0,ya),(g1,ya),(g1,yb),(g0,yb)]
    def gops(i,L):
        if i==2:return []
        if i==0:return [W(L/2,L-1.0,4.2,7.7,bars=(5,2),head=None,frame=FRAME,glass=GLASS2)]
        return [W(x,1.7,4.7,6.7,bars=(1,0),frame=METAL,head=None) for x in bays(L,3,.4)]
    walls(m,spine,3.4,ea,NEW,gops,lod,skip={2})
    m.poly([(g0,ya,ea),(cg,ya,za),(cg,yb,za),(g0,yb,ea)],'glass',GLASS2)
    m.poly([(cg,ya,za),(g1,ya,ea),(g1,yb,ea),(cg,yb,za)],'glass',GLASS2)
    for y,d in ((ya,1),(yb,-1)):
        P=[(g0,y,ea),(g1,y,ea),(cg,y,za)]
        m.poly(P if d>0 else P[::-1],'glass',GLASS)
    if not lod:
        def bar(p,q_,r=.07):m.tube(p,q_,r,n=4,slot='metal',color=FRAME,caps=False)
        for k in range(8):
            y=ya+(yb-ya)*k/7;bar((g0,y,ea+.02),(cg,y,za+.02));bar((cg,y,za+.02),(g1,y,ea+.02))
        bar((cg,ya,za+.04),(cg,yb,za+.04),.11);bar((g0,ya,ea),(g0,yb,ea),.11);bar((g1,ya,ea),(g1,yb,ea),.11)
        for k in range(1,5):
            x=g0+(g1-g0)*k/5;bar((x,ya-.02,ea),(x,ya-.02,ea+(za-ea)*(1-abs(x-cg)/(cg-g0))),.05)
    def door(f,L):
        x=cg-R[3][0]
        bx(f,x-5.6,x+5.6,0,1.5,3.3,3.6,STONE)
        if lod:return
        for s_ in (-1,1):
            f.tube((x+s_*5.2,-1.35,0),(x+s_*5.2,-1.35,3.3),.09,n=8,slot='metal',color=DARK,caps=False);lamp(f,x+s_*5.5,2.6)
        bx(f,x-5.4,x+5.4,0,1.6,-.3,.12,STONE2,'concrete','bd')
        bikes(f,x+6.4,7,.9);bench(f,x-7.5,.45);bin_(f,x-5.9,1.2)
        for s_ in (-1,1):                                  # limestone jambs of the glazed entry
            bx(f,x+s_*5.0-.3,x+s_*5.0+.3,0,.3,-.3,4.05,STONE)
    face(m,R[3],R[4],door)
    for x,y in ((-23,-31),(6,-30)):plant(m,x,y,3.5,3.2,2.4,.6,lod)
    def back(f,L):
        if lod:return
        for x in (6,L-6):downpipe(f,x,6.0)
        x=L/2;q(f,x-1.0,x+1.0,0,2.4,.02,'#59615f','metal');bx(f,x-1.4,x+1.4,0,.9,2.6,2.75,METAL,'metal')
    face(m,R[21],R[22],back)
draw.angle=A
build=turned(draw)
