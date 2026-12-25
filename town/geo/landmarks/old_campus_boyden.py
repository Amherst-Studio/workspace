"""Boyden Gymnasium, UMass Amherst (toa-10598).

KNOWN (record): outline (a symmetric body with four corner projections and two side bays) and 20.7 m height.
READ (UMass RecWell and physical plant pages): opened 1964; basketball courts, pool, squash, bowling in one building.
INFERRED: corner projections are stair towers; a tall central court hall holds the 20.7 m top.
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

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A);TOP=12.4
    long={1,6,10,15,20,24}
    def span(L):return max(1,round(L/4.2))
    def ops(i,L):
        o=[]
        if i in long:
            n=span(L);w=(L-.9)/n
            for k in range(n):
                x=.45+w*(k+.5)
                if i==1 and k in(2,3,4,5):                # north side: service bays, high lights only
                    o+=[W(x,w-1.3,8.6,10.4,bars=(3,0),head=None,frame=METAL,depth=.3)];continue
                o+=[W(x,min(2.4,w-1.2),1.2,2.9,bars=(2,0),head=None,frame=METAL),
                    W(x-.6,.75,4.6,10.4,bars=(0,3),head=None,frame=METAL,depth=.3),W(x+.6,.75,4.6,10.4,bars=(0,3),head=None,frame=METAL,depth=.3)]
        elif i in(8,22):
            o+=[W(L/2,6.6,.12,3.3,door=True,frame=METAL,leaf='#484d50',depth=.6),W(L/2,6.6,4.6,10.4,bars=(5,3),head=None,frame=METAL,depth=.4)]
        elif L>9:
            o+=[W(L/2,2.0,.12,2.9,door=True,frame=METAL,leaf='#54595b'),W(L/2,1.2,4.4,13.2,bars=(1,7),head=None,frame=METAL,depth=.35)]
        return o
    walls(m,R,-1.2,TOP,BRICK,ops,lod)
    cornice(m,R,.55,.9,.1,CONC2,'concrete',ops=ops)
    cornice(m,R,3.6,3.95,.14,CONC,'concrete',skip={8,22})
    cornice(m,R,11.0,11.3,.1,CONC2,'concrete')
    flat_roof(m,R,11.8,TOP,lod=lod,cope=CONC)
    cornice(m,R,11.55,12.15,.3,CONC,'concrete')
    if not lod:
        for i in long:
            def fn(f,L):
                n=span(L);w=(L-.9)/n
                for k in range(n+1):
                    x=.45+w*k;bx(f,x-.33,x+.33,0,.34,.9,11.55,'#8d4938','brick','bud')
            face(m,R[i],R[(i+1)%len(R)],fn)
    # stair towers on the four corners (inner faces start at the roof)
    for u0,u1,v0,v1 in ((-27.05,-17.05,30.5,42.98),(16.75,26.75,30.5,42.95),(-29.3,-17.35,-42.1,-30),(14.65,28.5,-42.1,-30)):
        ring=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        front=2 if v1>40 else 0
        def tops(i,L,front=front):
            if i==front:return [W(x,.8,13.0,14.4,head=None,bars=(0,1),frame=METAL) for x in (L/2-1.3,L/2,L/2+1.3)]
            return []
        walls(m,offset(ring,-.01),TOP-.6,15.6,TOWER,tops,lod)
        cornice(m,ring,15.15,15.65,.25,CONC,'concrete');m.poly([(x,y,15.65) for x,y in ring],'roof_membrane',MEMB)
    # the court hall
    hall=[(-21,-29),(21.5,-29),(21.5,30),(-21,30)]
    def hops(i,L):
        n=round(L/4.4);return [W(x,3.0,13.6,15.9,bars=(3,1),head=None,frame=METAL,depth=.3) for x in bays(L,n,.6)]
    walls(m,hall,11.7,17.2,HALL,hops,lod)
    cornice(m,hall,16.65,17.2,.35,CONC,'concrete')
    if not lod:
        cornice(m,hall,13.2,13.45,.1,CONC2,'concrete')
        for i in range(4):
            def fn(f,L):
                n=round(L/4.4);w=(L-1.2)/n
                for k in range(n+1):
                    x=.6+w*k;bx(f,x-.3,x+.3,0,.45,11.8,16.65,CONC,'concrete','bud')
            face(m,hall[i],hall[(i+1)%4],fn)
    pitched(m,-21,21.5,-29,30,17.2,9,'v',over=.5,color='#6d7274',gable=HALL,lod=lod)
    if not lod:
        for s in (-1,1):                                     # standing seams
            for k in range(17):
                y=-28+k*3.6;x0=.25+s*22;x1=.25
                m.tube((x0,y,17.22),(x1,y,17.2+21.25*math.tan(math.radians(9))+.02),.05,n=4,slot='roof_seam',color='#7d8385',caps=False)
    for x,y,w,d,h in ((-27,-18,5,3.6,2.0),(-27,14,4,3,1.6),(27,-14,4.4,3.4,1.8),(27,19,3.4,3,1.4),(-6,33,5,3,1.6),(8,-33,4,3,1.5)):
        plant(m,x,y,11.8,w,d,h,lod)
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
        downpipe(f,.1,11.4);downpipe(f,L-.1,11.4)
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
        bx(f,x-.6,x+.6,0,.75,1.4,13.6,'#8d9092','metal_panel')
        if lod:return
        for z in (3.8,6.6,9.4,12.2):bx(f,x-.66,x+.66,0,.8,z,z+.1,DARK,'metal')
        louvre(f,X(5),2.4,1.2,3.6);louvre(f,X(2),2.0,.15,1.2)
        for j in range(4):bx(f,X(5)-1.2+j*.6,X(5)-.8+j*.6,0,.22,.5,1.0,'#9a9d9c','metal')
        steps(f,X(4)+2.0,X(4)+3.2,.93,0,.3,False)
        dumpster(f,X(0),1.0);dumpster(f,X(1)+.4,1.0)
    face(m,R[1],R[2],service)
    for s in (-1,1):                                       # boiler and pool flues above the north roof
        m.tube((s*3+8,33.5,11.8),(s*3+8,33.5,16.6),.42,n=10,slot='metal',color=METAL)
    def yard(f,L):
        if lod:return
        bikes(f,-7.5,8,1.1);bench(f,L+3,.5);bin_(f,-.8,2.8)
    face(m,R[8],R[9],yard);face(m,R[22],R[23],yard)
draw.angle=A
build=turned(draw)
