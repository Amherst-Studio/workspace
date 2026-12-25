"""Gordon Hall, an office building of 2003 on North Pleasant Street beside the UMass campus, toa-10495 (the record only says professional building).

READ (text only: university news, the institute's and the architect's entries): built in 2003 for a research institute, architect Sigrid Miller
 Pollin; about 20,000 square feet; offices on the ground, second and third floors; angled lines; stepping down a gentle slope; the architect speaks of
 plain farm buildings of the region. Crotty Hall was built beside it in 2016 as a separate building with zinc siding meant to go with this one.
 The name follows from year, use, size and place; the record itself has none. No page read names the materials.
MEASURED (2015 public laser scan): one long tilted gable whose ridge climbs from 10.6 to 15.5 m, slope .33 on the north and .25 on the south
 side; the steep counter slope (.935) on the north-east corner; the lower wing's roof, shallow to the south (.327) and steep to the north (.95), ridge
 11.67 m; the terrace at 6.55 m with a parapet to 7.65 m; the tower with a flat roof at 11.1 m; the three-cornered roof at 6.1 m; the landing at
 0 m on the north-west; the ground, which rises 4.3 m from north-west to east, so the east court lies one floor up.
MEASURED (record): the outline with its two directions, 22.85 degrees apart, and the steps on the south side.
INFERRED: storeys of 3.35 m (terrace and small roof fit them); high windows where walls rise above the third floor; doors on the court, the
 landing, the terrace and at the recorded steps.
INVENTED: brown brick below, grey metal panels on the straight parts, cedar boards on the turned parts, a brick tower, the grey metal roof, window
 sizes, sun shades, canopies, rails, lamps, downspouts, colours. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file is 2.02 m lower and the record is raised 2.5, so the seat is .48.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_2 import *

NAME='cloud_umass_2_professional';IDS=['toa-10495'];A=0;SEAT={'toa-10495':.48}
G={0:[-2.71,-2.48],1:[-2.48,-2.53],2:[-2.53,-2.34],3:[-2.34,-2.34],4:[-2.34,-2.04,-1.88],5:[-1.88,-1.37,-0.7,-0.11,0.44],6:[0.44,0.96],7:[0.96,0.8],8:[0.8,0.8],9:[0.8,0.89],10:[0.89,1.0],11:[1.0,-0.6],12:[-0.6,-0.93,-1.31,-1.71,-2.04,-2.25,-3.19],13:[-3.19,-2.96],14:[-2.96,-3.49],15:[-3.49,-3.85],16:[-3.85,-3.05],17:[-3.05,-2.71]}
BRK='#8d6a55';BRK2='#6f5144';PAN='#a3aaa7';CED='#a8754a';RF='#838d90';TR='#5d676a';FR='#43494b';GL=('#34464f','#3d525b','#2d3c44');CON='#bdb7a8'
NP=lambda u,v:.129*u-.303*v+13.28
SP=lambda u,v:.132*u+.213*v+13.87
ES=lambda u,v:.327*v+12.48
EN=lambda u,v:9.3-.95*v
E0=(10.56,7.27);e_=(.9215,.3884);n_=(-.3884,.9215);at=lambda s,d:(E0[0]+s*e_[0]+d*n_[0],E0[1]+s*e_[1]+d*n_[1])
TT=lambda u,v:9.75+.935*((u-E0[0])*n_[0]+(v-E0[1])*n_[1])
rv=lambda u:-(.59+.003*u)/.516
TH=.28
F=(-.2,3.15,6.5);ZB=3.05

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,-2.02)
    def slab(parts,edge,zf,closed=False):
        """Roof plate: parts are flat convex pieces (u,v), edge the free outline, zf the height."""
        for p in parts:
            tow(m,[(u,v,zf(u,v)) for u,v in p],(0,0,1),'roof_seam',RF)
            if not lod:tow(m,[(u,v,zf(u,v)-TH) for u,v in p],(0,0,-1),'wood','#b08a63')
        for p,r in zip(edge,edge[1:]):
            nx,ny=r[1]-p[1],p[0]-r[0]
            m.poly([(*p,zf(*p)-TH),(*r,zf(*r)-TH),(*r,zf(*r)),(*p,zf(*p))],'metal',TR)
    # ---- roofs (outlines run counter-clockwise)
    nl=lambda u:1.85+(u+23.65)*.4215+.1
    C=at(0,2.128);X=at(5.6,2.128);NC=at(5.6,8.2);R0=(-23.65,rv(-23.65));R1=(15.05,rv(15.05));V=[R1,(14.25,-.5),(13.5,.8),(12.4,2.95),(10.95,7.35),C]
    K=(C[0],rv(C[0]));NK=(C[0],nl(C[0]))
    slab([[R0,(-18.4,rv(-18.4)),(-18.4,nl(-18.4)),(-23.65,nl(-23.65))],[(-18.4,rv(-18.4)),(-15.4,rv(-15.4)),(-15.4,4.05),(-18.4,2.8)],
          [(-15.4,rv(-15.4)),K,C,NK,(-15.4,nl(-15.4))],[C,X,NC,NK]]+[[K,a,c] for a,c in zip(V,V[1:])],V,NP)
    slab([],[X,NC,(-15.4,nl(-15.4)),(-15.4,4.05)],NP);slab([],[(-18.4,2.8),(-18.4,nl(-18.4)),(-23.65,nl(-23.65)),R0],NP)
    so=[R0,(-23.65,-3.8),(-16.46,-3.8),(-11.72,-14.48),(1.95,-8.46),(1.95,-3.8),(15.05,-3.8),R1]
    slab([[R0,so[1],so[2],(-16.46,rv(-16.46))],[(-16.46,rv(-16.46)),so[2],so[3],so[4],(1.95,rv(1.95))],[(1.95,rv(1.95)),so[5],so[6],R1]],so,SP)
    slab([[at(0,-.25),at(5.6,-.25),X,C]],[C,at(0,-.25),at(5.6,-.25),X],TT)
    rw=-2.49;slab([[(1.3,rw),(1.3,-8.9),(22.68,-8.9),(22.68,rw)]],[(1.3,-8.9),(22.68,-8.9),(22.68,rw)],ES)
    slab([[(14.0,rw),(22.68,rw),(22.68,-.48),(14.0,-.48)]],[(22.68,rw),(22.68,-.48),(14.0,-.48)],EN)
    main=lambda u,v:min(NP(u,v),SP(u,v));wing=lambda u,v:min(ES(u,v),EN(u,v));ne=lambda u,v:min(NP(u,v),TT(u,v))
    # ---- walls
    MATS=dict(pan=('metal_panel',PAN),ced=('clapboard',CED),brk=('brick',BRK2))
    win=lambda x,w,z0,z1,k=0:W(x,w,z0,z1,bars=(max(1,round(w/.85))-1,1 if z1-z0>1.9 else 0),head=None,frame=FR,glass=GL[k%3],depth=.14,sill=False)
    def high(f,x,w,z0,top):
        """Window whose head follows the roof."""
        z=lambda t:top(t)-.38
        for d,gap,col,slot in ((.03,0,FR,'wood'),(.05,.07,GL[1],'glass')):f.poly([(x-w/2+gap,-d,z0+gap),(x+w/2-gap,-d,z0+gap),(x+w/2-gap,-d,z(x+w/2-gap)-gap),(x-w/2+gap,-d,z(x-w/2+gap)-gap)],slot,col)
        n=max(1,round(w/.9))
        for i in range(1,n):t=x-w/2+w*i/n;q(f,t-.025,t+.025,z0+.06,min(z(t-.025),z(t+.025))-.06,.065,FR,'wood')
    def panel(p0,p1,top,mat,rows=1.0,ww=1.75,step=3.0,zlow=None,ops=(),extra=None,skipwin=(),mid=(),hi=None,floors=(0,1,2),split=ZB):
        """One wall: brick up to 3.05 m, boards or panels above it, a sloping head under the roof."""
        L=math.dist(p0,p1);ga=along(g,p0,p1);P=lambda x:(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L);zt=lambda x:top(*P(x))-TH+.01
        S=sorted({0,L,*mid});zr=min(zt(x) for x in S)-.01;low=min(ga(x) for x in (0,L/2,L)) if zlow is None else zlow
        X=bays(L,max(1,round(L/step)),.25);o=list(ops)
        for k,x in enumerate(X):
            w=min(ww,L/len(X)-.5)
            if w<.5:continue
            for fl in floors:
                z0,z1=F[fl]+.85,F[fl]+2.5
                if fl==2 and z1>zr-.15>z1-.5:z1=zr-.15
                if zlow is not None and z0<zlow+.3 or z1>zr-.12:continue
                z0=max(z0,ga(x-w/2)+.35,ga(x+w/2)+.35) if zlow is None else z0
                if z1-z0<.6 or any(a<=x<=c and fl in ff for a,c,ff in skipwin):continue
                if any(x+w/2+.15>q_['x0'] and x-w/2-.15<q_['x1'] and z1>q_['z0'] and z0<q_['z1'] for q_ in ops):continue
                o.append(win(x,w,z0,z1,k+fl))
        def fn(f,L):
            slot,col=MATS[mat];zb=low-.8 if zlow is None else zlow
            if zb<split-.4 and mat!='brk':
                wall(f,L,zb,split,BRK,[w for w in o if w['z0']<split-.05],lod);z=split
                if not lod:belt(f,L,[w for w in o if w['z1']>split-.1 and w['z0']<split+.05],split-.1,split+.08,.05,CON,'concrete')
            else:z=zb
            wall(f,L,z,zr,col,[w for w in o if w['z0']>=z-.06 or mat=='brk'],lod,slot)
            if max(zt(x) for x in S)>zr+.03:f.poly([(0,0,zr),(L,0,zr)]+[(x,0,max(zr,zt(x))) for x in S[::-1]],slot,col)
            if lod:return
            for x,w,z0 in hi or ():high(f,x,w,z0,zt)
            if extra:extra(f,L,ga,X,zt)
        face(m,p0,p1,fn)
    door=lambda x,w,z,h=2.35:W(x,w,z,z+h,door=True,head=None,frame=FR,leaf='#4a5356',depth=.2)
    def shades(f,X,zs,w=1.95):
        for x in X:
            for z in zs:
                for d in (.12,.3,.48):bx(f,x-w/2,x+w/2,d,d+.07,z,z+.03,TR,'metal','')
                for e in (-1,1):bx(f,x+e*(w/2-.1)-.02,x+e*(w/2-.1)+.02,0,.58,z-.05,z-.005,TR,'metal','b')
    # west and south-west
    panel((-23.37,1.65),(-23.37,-3.55),main,'pan',mid=(1.65-rv(-23.37),),extra=lambda f,L,ga,X,zt:spout(f,L-.25,ga(L)+.1,zt(L)-.1,TR))
    panel((-23.37,-3.55),(-18.72,-3.5),main,'pan',extra=lambda f,L,ga,X,zt:shades(f,X,(9.08,)))
    low=lambda u,v:7.65+TH-.01
    panel((-18.72,-3.5),(-18.83,-7.47),low,'brk',ww=1.5,floors=(0,1));panel((-18.83,-7.47),(-14.56,-7.41),low,'brk',ww=1.5,step=2.2,floors=(0,1))
    LB=[(-18.72,-3.5),(-18.83,-7.47),(-14.56,-7.41),(-16.2,-3.5)];tow(m,[(*p,6.55) for p in LB],(0,0,1),'roof_membrane','#a09a8c')
    for a,c in ((LB[1],LB[0]),(LB[2],LB[1])):face(m,a,c,lambda f,L:(q(f,0,L,6.55,7.65,-.22,BRK2,'brick'),lod or bx(f,0,L,-.26,.05,7.65,7.73,CON,'concrete','')))
    panel((-18.72,-3.5),(-16.2,-3.5),main,'pan',zlow=6.5,floors=(),ops=[win(1.25,1.7,7.2,8.95)])
    panel((-16.2,-3.5),(-14.56,-7.41),main,'ced',zlow=6.5,floors=(),ops=[door(1.3,1.0,6.6),win(3.0,1.5,7.2,8.95)],extra=lambda f,L,ga,X,zt:lamp(f,2.05,8.4))
    panel((-14.56,-7.41),(-11.64,-14.21),main,'ced',ww=1.5,step=2.3,extra=lambda f,L,ga,X,zt:spout(f,L-.2,ga(L)+.1,zt(L)-.05,TR))
    # turned south front with its rising head
    panel((-11.64,-14.21),(1.7,-8.35),main,'ced',ww=1.9,step=2.8,hi=[(9.6,1.9,9.75),(12.4,1.9,9.75)],extra=lambda f,L,ga,X,zt:shades(f,X,(5.75,9.08),2.05))
    panel((1.7,-8.35),(1.7,-3.5),main,'ced',zlow=9.2,floors=(),hi=[(1.3,1.6,10.45),(3.5,1.6,11.5)])
    panel((1.7,-3.5),(14.75,-3.5),main,'pan',zlow=11.0,floors=(),hi=[(x,1.7,11.75) for x in bays(13.05,6,.2)])
    # lower wing
    def side(f,L,ga,X,zt):
        z=ga(15.1)+.5;shades(f,[x for x in X if abs(x-15.1)>1.6],(5.75,9.08));shades(f,[x for x in X if abs(x-15.1)<=1.6],(9.08,))
        bx(f,14.2,16.0,0,.45,ga(14.2)-.6,z+2.7,BRK2,'brick','bd');bx(f,14.1,16.1,0,1.3,z+2.7,z+2.82,TR,'metal','b')
        q(f,14.52,15.68,z,z+2.4,.47,FR,'wood');q(f,14.6,15.6,z+.02,z+2.32,.49,'#4a5356','wood');q(f,14.78,15.42,z+.95,z+2.1,.505,GL[0],'glass');bx(f,15.47,15.52,.49,.55,z+.9,z+1.25,'#b9bdb8','metal','b')
        bx(f,14.2,16.0,.45,1.35,ga(15.1)-.6,z-.02,CON,'concrete','bd');stair(f,15.1,1.6,z-.02,ga(15.1),1.35,True,CON);lamp(f,16.25,z+1.8)
        for x in (.8,L-.3):spout(f,x,ga(x)+.1,zt(x)-.05,TR)
    panel((1.15,-8.64),(22.39,-8.66),wing,'pan',ww=1.9,step=3.0,skipwin=[(13.6,16.6,(0,1))],extra=side)
    panel((22.39,-8.66),(22.39,-.76),wing,'pan',mid=(8.66+rw,),ww=1.8,step=2.6,hi=[(5.6,1.5,9.6)])
    panel((22.39,-.76),(16.72,-.76),wing,'pan',ww=1.6,step=2.8,extra=lambda f,L,ga,X,zt:spout(f,.3,ga(.3)+.1,zt(0)-.05,TR))
    panel((16.72,-.76),(14.75,-.76),wing,'pan',zlow=6.0,floors=(2,),ww=1.1)
    # glazed corner on the court, the high walls above it
    def court(f,L,ga,X,zt):
        bx(f,L/2-1.5,L/2+1.5,0,1.5,5.62,5.8,TR,'metal','b');bx(f,L/2-1.4,L/2+1.4,0,1.6,2.4,ga(L/2)+.06,CON,'concrete','bd')
        for e in (-1,1):f.tube((L/2+e*1.35,-1.35,ga(L/2)+.06),(L/2+e*1.35,-1.35,5.62),.05,n=8,slot='metal',color=TR,caps=False);lamp(f,L/2+e*1.12,4.9)
    z8=along(g,(16.72,-.76),(12.43,2.83))(2.8)+.08;tr=lambda u,v:6.1+TH-.01
    panel((16.72,-.76),(12.43,2.83),tr,'pan',floors=(),split=z8,ops=[W(2.8,1.9,z8+.0,z8+2.35,door=True,head=None,frame=FR,leaf='#4a5356',depth=.2),win(.95,1.5,z8+.12,5.6),win(4.65,1.5,z8+.12,5.6)],extra=court)
    U=[(14.75,-1.05),(13.2,.75),(12.1,2.9)];tow(m,[(16.72,-.76,6.1),(12.43,2.83,6.1),(*U[2],6.1),(*U[1],6.1),(14.75,-.76,6.1)],(0,0,1),'roof_membrane','#a09a8c')
    face(m,(12.43,2.83),U[2],lambda f,L:q(f,0,L,2.0,6.1,0,PAN,'metal_panel'))
    face(m,(16.72,-.76),(12.43,2.83),lambda f,L:bx(f,-.05,L+.05,-.15,.1,6.1,6.24,TR,'metal',''))
    panel((14.75,-3.5),U[0],main,'pan',zlow=9.9,floors=(),mid=(3.5+rv(14.75),),hi=[(.95,1.5,12.2)])
    panel(U[0],U[1],main,'pan',zlow=6.0,floors=(2,),ww=1.5,hi=[(1.19,1.5,10.2)]);panel(U[1],U[2],main,'pan',zlow=6.0,floors=(2,),ww=1.5,hi=[(1.2,1.5,10.2)])
    panel(U[2],E0,main,'pan',ww=1.4,step=2.2,hi=[(1.35,1.4,10.2),(3.3,1.4,10.2)])
    m.poly([(*at(0,.2),TT(*at(0,.2))),(*at(0,2.12),TT(*at(0,2.12))),(*at(0,0),NP(*E0)-TH),(*at(0,0),9.45)],'clapboard',CED)
    # north-east wing: gable to the street
    panel(E0,(15.48,9.35),ne,'ced',ww=1.6,step=2.4)
    panel((15.48,9.35),(12.38,16.7),ne,'ced',mid=(2.128,),ww=1.9,step=2.6,hi=[(2.25,1.7,9.55),(4.3,1.5,9.55)],extra=lambda f,L,ga,X,zt:shades(f,X,(5.75,) if ga(4)<3.3 else ()))
    def back(f,L,ga,X,zt):
        for i in (1,4,7,9):
            if i<len(X):x=(X[i]+X[i-1])/2;spout(f,x,ga(x)+.1,zt(x)-.03,TR)
        x=X[-3];louvre(f,(X[-1]+L)/2+.4,.5,.4,1.2)
    panel((12.38,16.7),(-15.65,4.89),lambda u,v:NP(u,v),'ced',ww=1.8,step=3.0,extra=back)
    panel((-15.65,4.89),(-15.33,4.14),lambda u,v:NP(u,v),'ced',floors=());panel((-18.15,2.95),(-18.46,3.7),lambda u,v:NP(u,v),'pan',floors=())
    panel((-18.46,3.7),(-23.37,1.65),lambda u,v:NP(u,v),'pan',extra=lambda f,L,ga,X,zt:spout(f,L-.25,ga(L)+.1,zt(L)-.03,TR))
    # tower with stairs behind glass
    T=[(-15.2,4.23),(-18.3,2.92),(-17.1,.1),(-14.0,1.41)];tp=lambda u,v:11.42+TH-.01
    panel(T[0],T[1],tp,'brk',floors=(),ops=[door(1.68,1.5,.05),win(1.68,1.9,3.4,6.0),win(1.68,1.9,6.3,9.0),win(1.68,1.9,9.3,10.7)],extra=lambda f,L,ga,X,zt:(bx(f,.5,2.86,0,1.2,2.62,2.78,TR,'metal','b'),lamp(f,2.95,1.95)))
    for i in (1,2,3):
        a,c=T[i],T[(i+1)%4];face(m,a,c,lambda f,L:q(f,0,L,9.0,11.42,0,BRK2,'brick'))
    for i in range(4):
        a,c=T[i],T[(i+1)%4];face(m,a,c,lambda f,L:(q(f,.2,L-.2,0,0,0,BRK2),lod or bx(f,0 if i%2 else -.05,L if i%2 else L+.05,-.2,.05,11.42,11.5,CON,'concrete','')))
        face(m,c,a,lambda f,L:q(f,.2,L-.2,11.1,11.42,-.2,BRK2,'brick'))
    tow(m,[(*p,11.1) for p in T],(0,0,1),'roof_membrane','#a09a8c')
    # landing on the north-west
    def walk(f,L):
        ga=along(g,(-15.65,4.89),(-23.37,1.65));bx(f,.0,7.9,0,1.35,-1.9,.02,CON,'concrete','bd');bx(f,.36,3.05,-.74,0,-1.9,.02,CON,'concrete','bdlrf')
        if lod:return
        stair(f,1.75,2.2,.02,ga(1.75),1.35,True,CON)
        for x in (3.1,4.7,6.3,7.8):f.tube((x,-1.27,.02),(x,-1.27,1.05),.026,n=5,slot='metal',color=TR)
        for h in (.35,.7,1.05):f.tube((3.1,-1.27,h),(7.8,-1.27,h),.022,n=5,slot='metal',color=TR,caps=False)
        bench(f,6.0,.1,.02)
    face(m,(-15.65,4.89),(-23.37,1.65),walk)
    # ---- on the roof
    if lod:return
    for u,v in ((-8,2.5),(-2,5),(4,4),(-6,-5)):
        z=main(u,v);m.tube((u,v,z-.05),(u,v,z+.55),.09,n=8,slot='metal',color=METAL);m.tube((u,v,z+.55),(u,v,z+.62),.15,n=8,slot='metal',color=METAL)
    m.box(-16.9,-15.6,1.7,2.7,11.1,11.38,'metal','#b8bdb9','d')
    caps(m,(R0[0],R0[1],main(*R0)+.02),(R1[0],R1[1],main(*R1)+.02),'#6f797c',.07,'metal');caps(m,(15.1,rw,11.69),(22.68,rw,11.69),'#6f797c',.06,'metal')
draw.angle=A
build=turned(draw)
