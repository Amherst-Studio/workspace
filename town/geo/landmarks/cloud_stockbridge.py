"""Stockbridge Hall with Bowker Auditorium, UMass Amherst (toa-10805).

READ (UMass and Wikipedia pages, text only): built 1915 for the Department of Agriculture; people photographed on its
 front steps in 1922. The record's use field says "leased spa", which is wrong; the name fits the shape.
MEASURED (2015 public laser scan): main block with a hip roof rising 0.64 m per metre from an eave near 14.5 m to a
 level top at 18.25 m; a 17.1 m flat bulkhead on the middle of its west side; behind it an auditorium with a low gable
 (10.9 m at the eave, 13.4 m at the ridge) between 9.4 m side aisles, a 17.35 m stage house, a 12.65 m stair
 block and a sloping link (9.9 to 8.3 m) with two raised cross walls.
MEASURED (record): the outline, with its 0.4 m step at the middle of the east front; broad east steps 12.6 m wide and
 2.6 m deep, a platform on the south side of the stage and a small stair on its north side.
INFERRED: the steps mark the main door, about 1.4 m up over a raised basement, in a middle bay 14.6 m wide; three storeys.
INVENTED: brick and limestone colours, all windows and doors, the columned door front, arches, bands and vents. No
 photograph or description of the outside was found.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *

NAME='cloud_stockbridge';IDS=['toa-10805'];A=-26.2
BRICK='#97513f';BRICK2='#8d4a3a';LIME='#cdc6b4';LIME2='#beb7a5';EV=14.15
U0,U1,V0,V1=1.25,21.45,-26.1,25.9;P0,P1,PU=-7.4,7.2,21.8     # main block; middle bay of the east front
SILL=1.42

def three(x,w,low=True,**k):
    """One bay: basement light, then three storeys of paired sash."""
    o=[W(x,w*.8,.32,1.02,bars=(1,0),head=None,sill=False)] if low else []
    return o+[W(x,w,2.3,4.75,bars=(3,2),head='key',**k),W(x,w,6.35,8.75,bars=(3,2),head='flat',**k),W(x,w,10.2,12.35,bars=(3,2),head=None,**k)]

def draw(m,b,lod,pieces):
    # ---------------------------------------------------------------- main block
    main=[(U0,V0),(U1,V0),(U1,P0),(PU,P0),(PU,P1),(U1,P1),(U1,V1),(U0,V1)]
    def ops(i,L):
        if i==0 or i==6:                                  # short ends, five bays with a door in the north one
            o=[]
            for k,x in enumerate(bays(L,5,.5)):
                if i==6 and k==2:o+=[W(x,1.9,.12,2.75,door=True,head='key',frame=LIME)]+three(x,2.1,False)[1:]
                else:o+=three(x,2.1)
            return o
        if i in(1,5):return [w for x in bays(L,5,.35) for w in three(x,2.1)]
        if i==3:                                          # middle bay
            o=[]
            for x in (L/2-4.25,L/2,L/2+4.25):
                o+=[W(x,2.0,SILL,4.95,door=True,arch=True,stonearch=True,frame=LIME,leaf='#4a3429',depth=.55),
                    W(x,2.2,6.5,9.0,bars=(3,2),head=None,depth=.35),W(x,2.2,9.9,12.2,bars=(3,2),head=None,depth=.35)]
            return o
        return []
    walls(m,main,-1.2,EV,BRICK,ops,lod,skip={7})
    def west(f,L):                                        # west side: windows only where no wing stands in front
        o=[w for k,x in enumerate(bays(13.6,4,.3)) for y in (x,L-x) for w in three(y,1.9)]
        o+=[W(x,1.6,10.4,12.3,bars=(1,2),head=None) for x in (L/2-9.3,L/2+9.3)]
        wall(f,L,-1.2,EV,BRICK,o,lod)
    face(m,main[7],main[0],west)
    skip={2,4,7}
    cornice(m,main,1.2,1.42,.09,LIME2,skip=skip|{3},ops=ops)
    cornice(m,main,5.45,5.7,.08,LIME,skip=skip|{3})
    cornice(m,main,12.95,13.2,.1,LIME,skip={7})
    cornice(m,main,13.75,EV,.3,FRAME,'wood',skip={7})
    if not lod:
        for i in (0,1,5,6):                               # brackets under the eaves
            def fn(f,L):
                x=.35
                while x<L-.2:bx(f,x,x+.16,.0,.27,13.5,13.75,FRAME,'wood','bu');x+=.78
            face(m,main[i],main[(i+1)%8],fn)
    hip(m,U0,21.65,V0,V1,14.47,.645,18.25,.62,lod=lod)
    # flat bulkhead breaking the west eave
    B=[(U0-.04,-6.0),(7.6,-6.0),(7.6,5.65),(U0-.04,5.65)]
    def bulk(i,L):return [W(x,1.5,14.9,16.3,bars=(2,1),head=None) for x in bays(L,4,.6)] if i==3 else ()
    walls(m,B,9.5,17.35,BRICK2,bulk,lod,skip={0,1,2})
    walls(m,B,14.2,17.35,BRICK2,None,lod,skip={1,3})
    flat_roof(m,B,17.12,17.35,lod=lod,cope=LIME,skip={1})
    m.box(7.95,10.55,2.0,5.2,18.0,19.1,'metal_panel','#8f9291','d')
    if not lod:
        m.box(7.8,10.7,1.85,5.35,19.1,19.2,'metal','#6d7072','')
        for v in (-14,-7,11,16):m.tube((11.5,v,18.2),(11.5,v,18.85),.28,n=8,slot='metal',color=METAL)
        m.box(10.9,11.4,-.1,.4,18.2,18.95,'metal',DARK,'d')
    chimney(m,4.6,-13.5,15.2,20.1,1.7,.9,lod);chimney(m,4.6,13.3,15.2,20.1,1.7,.9,lod)
    # ---------------------------------------------------------------- east door front and its broad steps
    def front(f,L):
        c=L/2;X=(c-6.4,c-2.125,c+2.125,c+6.4)
        def band(z0,z1,d,col=LIME):bx(f,0,L,0,d,z0,z1,col,'stone','b')
        band(5.55,6.15,.32);band(12.45,12.9,.34)
        if not lod:band(6.15,6.3,.42,LIME2);band(5.4,5.55,.2,LIME2)
        for x in X:
            if lod:bx(f,x-.42,x+.42,0,.42,1.42,12.45,LIME,'stone','bd');continue
            bx(f,x-.62,x+.62,0,.3,1.42,5.4,LIME2,'stone','bd')
            for z in (2.1,2.8,3.5,4.2,4.9):bx(f,x-.625,x+.625,.3,.325,z,z+.05,'#a59e8d','stone','bu')
            bx(f,x-.5,x+.5,0,.52,6.3,6.6,LIME2,'stone','bd')
            f.tube((x,-.16,6.6),(x,-.16,11.95),.42,.36,14,'stone',LIME,False)
            bx(f,x-.5,x+.5,0,.56,11.95,12.12,LIME2,'stone','b');bx(f,x-.44,x+.44,0,.5,12.12,12.45,LIME,'stone','bu')
        if lod:return bx(f,c-6.3,c+6.3,0,2.4,-.5,.9,LIME2,'concrete','bd')
        for x in (c-4.25,c,c+4.25):
            q(f,x-1.1,x+1.1,9.12,9.78,.05,LIME2,'stone')
            for s in (-.55,.55):q(f,x+s-.35,x+s+.35,9.24,9.66,.07,LIME,'stone')
        stair(f,c,12.6,SILL,.05,.35,color=LIME2,tread=.28);bx(f,c-6.3,c+6.3,0,.35,-.4,SILL-.01,LIME2,'concrete','bd')
        for s in (-1,1):
            x=c+s*6.65;bx(f,x-.35,x+.35,0,2.6,-.5,1.55,LIME,'stone','bd')
            f.tube((x,-2.1,1.55),(x,-2.1,3.5),.07,n=6,slot='metal',color=IRON);bx(f,x-.2,x+.2,1.9,2.3,3.5,3.95,'#e8dcae','lit_glass','')
        for x in (c-2.1,c+2.1):lamp(f,x,3.9)
        bench(f,-3,.6);bench(f,L+3,.6);bikes(f,L+6,6,1.0);bin_(f,L+1.2,.8)
    face(m,main[3],main[4],front)
    if not lod:
        def nd(f,L):
            c=L/2;stair(f,c,2.6,.12,-.2,.0,False,LIME2);bx(f,c-1.6,c+1.6,0,.9,3.0,3.2,LIME,'stone','b')
            for s in (-1.45,1.45):bx(f,c+s-.13,c+s+.13,0,.75,2.4,3.0,LIME2,'stone','bu')
            lamp(f,c+1.6,2.2);downpipe(f,.2,13.6);downpipe(f,L-.2,13.6)
        face(m,main[6],main[7],nd)
        face(m,main[0],main[1],lambda f,L:(downpipe(f,.2,13.6),downpipe(f,L-.2,13.6)))
    # ---------------------------------------------------------------- Bowker Auditorium
    wing=[(-32.5,-11.4),(U0,-11.4),(U0,11.2),(-1.4,11.2),(-1.4,11.7),(-32.5,11.7)]
    Z=tile(wing,[('stage',(-33,-21.25,-8.0,8.25),17.35,{}),('stair',(-26.9,-18.4,-12,-8.0),12.65,{}),('strip',(-21.25,-18.4,-8.0,-1.0),12.7,dict(top=.15)),
        ('hall',(-21.25,-2.7,-9.45,9.45),10.9,dict(top=0,roof=False)),('link',(-2.7,2,-8.4,8.4),9.3,dict(top=0,roof=False)),('ends',(-2.7,2,-12,12),8.3,{}),
        ('low',(-33,-26.6,-12,12),9.05,dict(top=.3))],('aisle',9.35,dict(top=.3)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];o=[];ex=None;c=BRICK
        if n=='link' or (nb is None and s=='E' and p0[0]>1):return None      # the main block stands there
        if n=='stage':
            c=BRICK2
            if s=='W':
                mid=L/2
                o=[W(x,1.0,13.2,15.4,arch=True,bars=(1,2)) for x in (mid-4.6,mid,mid+4.6)]
                def ex(f,L):                              # blind arcade facing the street
                    for x in (.55,mid-2.3,mid+2.3,L-.55):bx(f,x-.45,x+.45,0,.22,1.42,16.1,'#9d5645','brick','bd')
                    bx(f,0,L,0,.26,16.1,16.5,LIME,'stone')
                    if lod:return
                    for x in (mid-4.6,mid,mid+4.6):
                        q(f,x-1.35,x+1.35,3.0,11.2,.02,'#87473a');bx(f,x-1.45,x+1.45,0,.1,2.8,3.0,LIME2);bx(f,x-1.45,x+1.45,0,.08,11.2,11.45,LIME)
            else:
                def ex(f,L):
                    bx(f,0,L,0,.12,16.1,16.5,LIME,'stone')
                    if not lod and s=='N':
                        x=L*.75;louvre(f,x,1.6,12.4,14.6)
        elif n=='stair':
            if nb is None:
                o=[W(x,1.1,z0,z0+1.9,bars=(1,2)) for x in (L*.28,L*.72) for z0 in (2.6,6.0,9.4)]+[W(L/2,1.3,.12,2.4,door=True,frame=LIME)]
                ex=lambda f,L:None if lod else (stair(f,L/2,1.8,.12,-.55,0,False),lamp(f,L/2+1.1,2.4))
        elif n in('aisle','low','ends') and nb is None:
            if s in'NS':
                k=max(1,round(L/3.7))
                for j,x in enumerate(bays(L,k,.2)):
                    if n=='low' or L<2:continue
                    if n=='ends':
                        o+=[W(x,1.5,.12,2.6,door=True,frame=LIME),W(x,1.4,4.2,6.6,bars=(1,2))];continue
                    o+=[W(x,1.75,2.7,7.6,arch=True,bars=(2,4)),W(x,1.3,.25,1.0,bars=(1,0),head=None,sill=False)]
                if n=='low' and L>4:o=[W(L*.45,1.6,.75,3.1,door=True,frame=LIME),W(L*.8,.9,4.8,6.4,bars=(1,1))]
            def ex(f,L):
                if n!='ends':bx(f,f.ends[0],f.ends[1],0,.1,8.45,8.75,LIME,'stone')
                if lod:return
                a=f.ends[0]                                 # base course, stopping at the doors
                for g0,g1 in sorted((w['x0'],w['x1']) for w in o if w['z0']<1.42)+[(f.ends[1],L)]:
                    if g0-a>.05:bx(f,a,g0,0,.09,1.2,1.42,LIME2)
                    a=max(a,g1)
                if n=='aisle' and s in'NS':
                    k=max(1,round(L/3.7));w=(L-.4)/k
                    for j in range(k+1):
                        x=min(L-.3,max(.3,.2+w*j));bx(f,x-.28,x+.28,0,.24,1.42,8.45,'#9d5645','brick','bdu')
                if n=='low' and s=='N':stair(f,L*.45,2.3,.75,-.45,0);lamp(f,L*.45+1.3,2.6)
                if n=='low' and s=='S':                     # platform on the south side of the stage
                    bx(f,.9,L-.1,0,3.05,-1.1,.72,'#a9a395','concrete','bd')
                    for x in (1.0,2.6,4.2,L-.25):f.tube((x,-2.95,.72),(x,-2.95,1.7),.03,n=5,slot='metal',color=IRON)
                    for z in (1.2,1.7):f.tube((1.0,-2.95,z),(L-.25,-2.95,z),.03,n=5,slot='metal',color=IRON)
                if n=='ends' and L>2:stair(f,L/2,2.2,.12,-.45,0,False)
        if nb is not None:o=[]
        return dict(color=c,ops=o,extra=ex)
    mass(m,Z,lod,-1.2,look,cope=LIME,copeslot='stone')
    # low gable over the hall
    u0,u1,h,e,r=-21.25,-2.7,9.45,10.88,13.45
    uu=[(u0,u1)]
    m.poly([(u0,-h-.12,e-.03),(u1+.1,-h-.12,e-.03),(u1+.1,0,r),(u0,0,r)],'roof_slate',SLATE2)
    m.poly([(u1+.1,h+.12,e-.03),(u0,h+.12,e-.03),(u0,0,r),(u1+.1,0,r)],'roof_slate',SLATE2)
    m.poly([(u1,-h,e),(u1,h,e),(u1,0,r-.05)],'brick',BRICK2)
    if not lod:
        for s in (-1,1):
            P=[(u0,s*(h+.12),e-.22),(u1+.1,s*(h+.12),e-.22),(u1+.1,s*(h+.12),e-.03),(u0,s*(h+.12),e-.03)]
            m.poly(P if s<0 else P[::-1],'wood',FRAME)
        for u in (-15.5,-9.5):
            for v in (-4.2,4.2):
                z=r-.272*4.2;m.tube((u,v,z-.2),(u,v,z+.75),.32,n=8,slot='metal',color='#7b8082');m.tube((u,v,z+.75),(u,v,z+1.0),.5,.12,8,'metal','#70757a')
    # sloping link roof with its two raised cross walls
    f0=lambda u:9.05-.41*(u+.1)
    m.poly([(-2.7,-8.4,f0(-2.7)),(U0,-8.4,f0(U0)),(U0,8.4,f0(U0)),(-2.7,8.4,f0(-2.7))],'roof_membrane',MEMB)
    for v in (-5.7,5.3):
        a,b_=f0(-2.7)+1.0,f0(U0)+1.0;P=[(-2.7,8.8),(U0,8.0),(U0,b_),(-2.7,a)]
        m.poly([(u,v-.35,z) for u,z in P],'brick',BRICK2);m.poly([(u,v+.35,z) for u,z in reversed(P)],'brick',BRICK2)
        m.poly([(-2.7,v-.35,a),(U0,v-.35,b_),(U0,v+.35,b_),(-2.7,v+.35,a)],'stone',LIME2)
    for v,s in ((-8.4,1),(8.4,-1)):                           # ends of the link above the flat strips beside it
        P=[(-2.7,v,8.2),(U0,v,8.2),(U0,v,f0(U0)),(-2.7,v,f0(-2.7))]
        m.poly(P if s>0 else P[::-1],'brick',BRICK2)
    m.box(-28.3,-24.9,-3.6,1.3,17.35,17.78,'metal_panel','#8f9291','d')
    if not lod:
        plant(m,-23.4,4.5,17.35,1.6,1.6,.6);m.tube((-30.5,5.5,17.3),(-30.5,5.5,18.1),.25,n=8,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
