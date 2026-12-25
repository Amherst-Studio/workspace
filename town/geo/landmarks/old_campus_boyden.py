"""Boyden Gymnasium, UMass Amherst (toa-10598).

KNOWN (record): outline (a symmetric body with four corner projections and two side bays) and 20.7 m height.
READ (UMass RecWell and physical plant pages): opened 1964; basketball courts, pool, squash, bowling in one building.
INFERRED: corner projections are stair towers; a tall central court hall holds the 20.7 m top.
MEASURED (2015 public laser scan): two barrel roofs side by side over the courts (16.4 m at the valley, 20.0 m
 crown), a 15.6 m deck round them, 14.8 m corner blocks and 11.3 m side bays.
INVENTED: everything else: brick piers, window slots, concrete bands, clerestory, roof form, entrances, colours.
 No description or photo of the outside was found.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME='old_campus_boyden'
IDS=['toa-10598']
A=17
BRICK='#9c5442';HALL='#945242';TOWER='#8c4a3b';CONC='#bab5a9';CONC2='#aaa59a'

def vault(v):
    """Height of the two barrel roofs over the courts, fitted to the scan (v across the building)."""
    a=abs(v-.3);return 20.05-3.7*((a-17.0)/17.4)**2

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A);TOP=16.1;DECK=15.6;LOW=15.25;BAY=11.8;n=len(R)
    proj={2,3,4,26,27,0,12,13,14,16,17,18};bay={7,8,9,21,22,23}
    body=[R[i] for i in (1,2,5,6,7,10,11,12,15,16,19,20,21,24,25,26)]
    height={i:LOW if i in proj else BAY if i in bay else TOP for i in range(n)}
    long={1,6,10,15,20,24}
    def span(L):return max(1,round(L/4.2))
    def ops(i,L):
        o=[]
        if i in long:
            k_=span(L);w=(L-.9)/k_
            for k in range(k_):
                x=.45+w*(k+.5)
                if i==1 and k in(2,3,4,5):                # north side: service bays, high lights only
                    o+=[W(x,w-1.3,10.4,13.2,bars=(3,0),head=None,frame=METAL,depth=.3)];continue
                o+=[W(x,min(2.4,w-1.2),1.2,2.9,bars=(2,0),head=None,frame=METAL),
                    W(x-.6,.75,4.6,13.4,bars=(0,4),head=None,frame=METAL,depth=.3),W(x+.6,.75,4.6,13.4,bars=(0,4),head=None,frame=METAL,depth=.3)]
        elif i in(8,22):
            o+=[W(L/2,6.6,.12,3.3,door=True,frame=METAL,leaf='#484d50',depth=.6),W(L/2,6.6,4.6,10.4,bars=(5,3),head=None,frame=METAL,depth=.4)]
        elif i in(3,13,17,27):                            # fronts of the four corner blocks
            o+=[W(L/2,2.0,.12,2.9,door=True,frame=METAL,leaf='#54595b'),W(L/2,1.2,4.4,11.2,bars=(1,6),head=None,frame=METAL,depth=.35)]
            o+=[W(x,.8,12.4,13.8,head=None,bars=(0,1),frame=METAL) for x in (L/2-1.3,L/2,L/2+1.3)]
        elif L>9:
            o+=[W(L/2,2.0,.12,2.9,door=True,frame=METAL,leaf='#54595b'),W(L/2,1.2,4.4,13.4,bars=(1,7),head=None,frame=METAL,depth=.35)]
        return o
    def tops(i):return height[i]
    for T,color in ((TOP,BRICK),(LOW,TOWER),(BAY,BRICK)):
        walls(m,R,-1.2,T,color,ops,lod,skip={i for i in range(n) if height[i]!=T})
    cornice(m,R,.55,.9,.1,CONC2,'concrete',ops=ops)
    cornice(m,R,3.6,3.95,.14,CONC,'concrete',skip={8,22})
    for T,z0,z1 in ((TOP,15.35,15.95),(LOW,14.45,15.05),(BAY,11.0,11.6)):
        cornice(m,R,z0,z1,.3,CONC,'concrete',skip={i for i in range(n) if height[i]!=T})
    cornice(m,R,14.1,14.4,.1,CONC2,'concrete',skip={i for i in range(n) if height[i]!=TOP},ops=ops)
    # roofs: the main deck, the four lower corner blocks, the two low side bays
    flat_roof(m,body,DECK,TOP,lod=lod,cope=CONC)
    for idx,deck,top,inner in (((2,3,4,5),DECK-.85,LOW,3),((26,27,0,1),DECK-.85,LOW,3),((12,13,14,15),DECK-.85,LOW,3),
                               ((16,17,18,19),DECK-.85,LOW,3),((7,8,9,10),BAY-.5,BAY,3),((21,22,23,24),BAY-.5,BAY,3)):
        ring=[R[i] for i in idx]
        flat_roof(m,ring,deck,top,lod=lod,cope=CONC,skip={3})
    if not lod:
        for i in long:
            def fn(f,L):
                k_=span(L);w=(L-.9)/k_
                for k in range(k_+1):
                    x=.45+w*k;bx(f,x-.33,x+.33,0,.34,.9,15.35,'#8d4938','brick','bud')
            face(m,R[i],R[(i+1)%n],fn)
    # brick walls where the main deck stands above the corner blocks and side bays
    for i,j,low in ((2,5,LOW),(26,1,LOW),(12,15,LOW),(16,19,LOW),(7,10,BAY),(21,24,BAY)):
        face(m,R[i],R[j],lambda f,L:wall(f,L,low-.55,TOP,BRICK,(),lod))
    # the two barrel roofs over the courts
    U0,U1=-20.4,21.6
    for v0,v1 in ((-34.7,.3),(.3,35.3)):
        k_=4 if lod else 12;V=[v0+(v1-v0)*j/k_ for j in range(k_+1)]
        for a_,b_ in zip(V,V[1:]):
            m.poly([(U0,a_,vault(a_)),(U1,a_,vault(a_)),(U1,b_,vault(b_)),(U0,b_,vault(b_))],'roof_seam','#6d7274')
            for u,sg in ((U0+.4,-1),(U1-.4,1)):               # brick tympanum under each arch
                P=[(u,a_,DECK),(u,b_,DECK),(u,b_,vault(b_)),(u,a_,vault(a_))]
                m.poly(P if sg>0 else P[::-1],'brick',HALL)
                e=u+sg*.4                                     # concrete verge
                Q=[(e,a_,vault(a_)-.35),(e,b_,vault(b_)-.35),(e,b_,vault(b_)),(e,a_,vault(a_))]
                m.poly(Q if sg>0 else Q[::-1],'concrete',CONC)
                S=[(u,a_,vault(a_)-.35),(u,b_,vault(b_)-.35),(e,b_,vault(b_)-.35),(e,a_,vault(a_)-.35)]
                m.poly(S[::-1] if sg>0 else S,'concrete',CONC2)
    for v,z in ((-34.7,vault(-34.7)),(35.3,vault(35.3))):    # low eave walls
        P=[(U0+.4,v,DECK),(U1-.4,v,DECK),(U1-.4,v,z),(U0+.4,v,z)]
        m.poly(P if v<0 else P[::-1],'concrete',CONC2)
    if not lod:
        for u,sg in ((U0+.4,-1),(U1-.4,1)):
            for vc in (.3-17.0,.3+17.0):                      # clerestory lights in the arch
                for k in (-2,-1,0,1,2):
                    v=vc+k*4.2;e=u+sg*.03
                    P=[(e,v-1.5,16.7),(e,v+1.5,16.7),(e,v+1.5,18.0),(e,v-1.5,18.0)]
                    m.poly(P if sg>0 else P[::-1],'glass',GLASS)
                    for dv in (-1.55,-.5,.5,1.55):m.tube((e+sg*.02,v+dv,16.65),(e+sg*.02,v+dv,18.05),.05,n=4,slot='metal',color=METAL,caps=False)
        for k in range(12):                                   # standing seams
            u=U0+1.0+k*3.65
            for v0,v1 in ((-34.7,.3),(.3,35.3)):
                V=[v0+(v1-v0)*j/8 for j in range(9)]
                for a_,b_ in zip(V,V[1:]):m.tube((u,a_,vault(a_)+.03),(u,b_,vault(b_)+.03),.05,n=4,slot='roof_seam',color='#7d8385',caps=False)
    for x,y,w,d,h in ((-27,-18,5,3.6,.7),(-27,14,4,3,.7),(27,-14,4.4,3.4,.7),(27,19,3.4,3,.7)):
        plant(m,x,y,DECK,w,d,h,lod)
    m.box(31.9,38.2,-1.2,1.8,BAY-.5,14.85,'metal_panel','#8d9092','l')   # raised duct housing on the east bay
    # entrances: deep concrete canopy, landing and steps west and east
    for i in (8,22):
        def fn(f,L):
            bx(f,-.3,L+.3,0,2.6,3.55,4.05,CONC,'concrete','b')
            if lod:return
            c=L/2
            for x in (.45,L-.45):bx(f,x-.22,x+.22,1.9,2.35,-.3,3.55,CONC2,'concrete','du');lamp(f,x+(.55 if x<c else -.55),2.5)
            bx(f,c-4.6,c+4.6,0,2.7,-.3,.12,STONE2,'concrete','bd')
            for x in (c-3.9,c+3.9):
                f.tube((x,-2.7,0),(x,-2.7,1.0),.05,n=6,slot='metal',color=IRON)
        face(m,R[i],R[i+1],fn)
    def dock(f,L):
        if lod:return
        downpipe(f,.1,15.2);downpipe(f,L-.1,15.2)
    face(m,R[1],R[2],dock);face(m,R[15],R[16],dock)
    def service(f,L):                                      # loading dock, ducts, meters on the north side
        n=span(L);w=(L-.9)/n;X=lambda k:.45+w*(k+.5)
        for k in (3,4):
            x=X(k);q(f,x-1.4,x+1.4,.9,4.0,.015,'#676c6e','metal')
            if lod:continue
            for j in range(1,11):q(f,x-1.38,x+1.38,.9+j*.28,.94+j*.28,.022,DARK,'metal')
            for s in (-1.55,1.55):bx(f,x+s-.15,x+s+.15,0,.3,.9,4.15,'#b59a2e','metal','bd')
        bx(f,X(3)-2.0,X(4)+2.0,0,1.6,4.2,4.4,METAL,'metal','')
        bx(f,X(3)-2.0,X(4)+2.0,0,2.2,-.3,.93,CONC2,'concrete','bd')
        x=X(2)
        bx(f,x-.6,x+.6,0,.75,1.4,15.2,'#8d9092','metal_panel')
        if lod:return
        for z in (3.8,6.6,9.4,12.2):bx(f,x-.66,x+.66,0,.8,z,z+.1,DARK,'metal')
        louvre(f,X(5),2.4,1.2,3.6);louvre(f,X(2),2.0,.15,1.2)
        for j in range(4):bx(f,X(5)-1.2+j*.6,X(5)-.8+j*.6,0,.22,.5,1.0,'#9a9d9c','metal')
        steps(f,X(4)+2.0,X(4)+3.2,.93,0,.3,False)
        dumpster(f,X(0),1.0);dumpster(f,X(1)+.4,1.0)
    face(m,R[1],R[2],service)
    def yard(f,L):
        if lod:return
        bikes(f,-7.5,8,1.1);bench(f,L+3,.5);bin_(f,-.8,2.8)
    face(m,R[8],R[9],yard);face(m,R[22],R[23],yard)
draw.angle=A
build=turned(draw)
