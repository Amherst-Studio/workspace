"""First Congregational Church, Main Street, Amherst (toa-9464). The record's "former church" is only an assessor's class.

READ (Digital Amherst, a building survey blog and a waymark page, text only): built 1867-68 in grey Monson granite, Gothic
 Revival; cross-shaped with cross-gabled roofs; a belfry tower on the north side near the middle with an entrance at
 ground level, louvred windows on its second and third levels and a tall pyramid roof.
MEASURED (2015 public laser scan): a nave ridge at 17.15 m running east-west, cross ridges of the same height at both
 ends, steep hips with lower gables (14.1 m) in front of them, a flatter aisle roof beside the tower, a flat 12.45 m
 block south-west of the nave, a stack to 19.5 m; tower walls to 22.4 m and a spire to 41.9 m; flat parish rooms at
 3.3 and 2.4 m round a small court.
MEASURED (record): the outline, the court, steps at the south door and in the court.
INFERRED: the tower door faces Main Street on the north; the low flat rooms are 20th-century parish rooms.
INVENTED: number, size and tracery of all windows, buttresses, copings, string courses, spire windows, stone and slate
 colours, the brick of the parish rooms and all their windows and doors. No photograph was seen.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *
import common_east_parts as P
import common_east_church as C
from common_east_parts import lancet,rose,rect,bar

NAME='cloud_first_church';IDS=['toa-9464'];A=3.4
SEAT={'toa-9464':-.75}         # the model keeps the heights of the scan; the game ground here is that much lower
FOOT=-3.0
GR=['#8f918e','#878985','#979893','#8b8a84','#8d9092','#93918a','#82847f'];T=P.tones(GR,23);DR='#b4afa2';DR2='#a19b8e'
SL='#474c54';SL2='#4f545b';WD='#7a7468';BRK='#94705e';ALU='#b7bab8';CONC='#c2beb2'
G0={0:[1.70,1.63],1:[1.63,1.56,1.53,2.07,2.08,1.64,1.19,.63],2:[.63,-.32,-.69,-.73,-.68],3:[-.68,-.55,-.39],4:[-.39,-.55],5:[-.55,-.57],6:[-.57,-.59],
 7:[-.59,-.65],8:[-.65,-.65],9:[-.65,-.80],10:[-.80,-.82],11:[-.82,-.86],12:[-.86,-.89],13:[-.89,-.86],14:[-.86,-.92],15:[-.92,-.83],
 16:[-.83,-.94],17:[-.94,-.83],18:[-.83,-1.04],19:[-1.04,-1.01],20:[-1.01,-.94],21:[-.94,-.96],22:[-.96,-1.30],23:[-1.30,-1.35],
 24:[-1.35,-.88,-.91,-.87],25:[-.87,-.93,-.85],26:[-.85,-.07],27:[-.07,.86],28:[.86,1.38],29:[1.38,1.39],30:[1.39,1.58,1.61],31:[1.61,1.70]}
HOLE=[(-1.95,.15),(7.1,.15),(7.1,-8.55),(-.45,-8.55),(-.45,-2.45),(-1.95,-2.45)];COURT=.65

RZ,GZ,GS=17.15,14.15,1.3       # main ridge, ridge of the lower gables, their slope

def stonewall(m,p0,p1,ops,eave,lod,gab=(),low=FOOT,plinth=None,band=None):
    """Church wall with real openings, going up into gables: gab = [(centre along the wall, apex height)]."""
    def fn(f,L):
        top=lambda x:max([eave]+[a-GS*abs(x-c) for c,a in gab])
        br=sorted({x for c,a in gab for x in (c-(a-eave)/GS,c,c+(a-eave)/GS)})
        if lod:
            X=[0]+br+[L];f.poly([(0,0,low),(L,0,low)]+[(x,0,top(x)) for x in reversed(X)],'stone',GR[0])
            for o in ops:
                if o['x1']-o['x0']>.75:f.poly([(x,-.03,z) for x,z in P.outline(o)],'wood' if o.get('kind')=='door' else 'glass',C.OAK if o.get('kind')=='door' else '#333d44')
            return
        cuts=sorted({0,L,*br,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
        cuts=sorted(set(cuts)|{a+(b-a)*i/max(1,round((b-a)/2.1)) for a,b in zip(cuts,cuts[1:]) for i in range(1,max(1,round((b-a)/2.1)))})
        for a,b in zip(cuts,cuts[1:]):
            if b-a<.002:continue
            z=low;lim=min(top(a),top(b));segs=[]
            for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
                if o['z0']>z+.002:segs.append((z,o['z0']))
                z=o['z1']
            if lim>z+.002:segs.append((z,lim))
            t=max(lim,z)
            if abs(top(a)-top(b))>.01:
                p=[(a,0,t),(b,0,t)]+([(b,0,top(b))] if top(b)>t+.005 else [])+([(a,0,top(a))] if top(a)>t+.005 else [])
                f.poly(p,'stone',T(a,t))
            for s0,s1 in segs:
                zz=s0
                while zz<s1-.002:
                    nz=min(s1,(math.floor(zz/.72+1e-6)+1)*.72)
                    if s1-nz<.25:nz=s1
                    P.q(f,a,b,zz,nz,0,T(a,zz),'stone');zz=nz
        for o in ops:
            x0,x1,a0,a1=o['x0'],o['x1'],o['z0'],o['z1'];col=T(x0,a0)
            if o['shape']=='lancet':
                A_=P.arch_pts(o);h=len(A_)//2
                f.poly([(x0,0,a1)]+[(x,0,z) for x,z in A_[:h+1]],'stone',col);f.poly([(x,0,z) for x,z in A_[h:]]+[(x1,0,a1)],'stone',col)
            elif o['shape']=='round':
                Q=P.outline(o)
                for k,(px,pz) in enumerate(((x1,a1),(x0,a1),(x0,a0),(x1,a0))):f.poly([(px,0,pz)]+[(x,0,z) for x,z in reversed([Q[(k*5+i)%20] for i in range(6)])],'stone',col)
            C.opening(f,o)
        for zb,h,d in ([(plinth,.2,.12)] if plinth else [])+([(band,.2,.09)] if band else []):
            a=.05
            for g0,g1 in sorted((w['x0']-.3,w['x1']+.3) for w in ops if w['z0']<zb+h+.17 and w['z1']>zb-.3)+[(L-.05,L)]:
                if g0-a>.05:P.bx(f,a,g0,0,d,zb,zb+h,DR2,'stone','b')
                a=max(a,g1)
    face(m,p0,p1,fn)

def roof(m,u0,u1,v0,v1,ze,axis,c,r0,r1,lod,skip='',gab={},zr=RZ,over=.42):
    """Hipped roof from an eave rectangle to a ridge along axis at c, from r0 to r1. skip: sides not drawn (WESN).
    gab: {side: centre} of the lower gables; the roof and its eave open there, along the valleys."""
    a,b=((c,r0),(c,r1)) if axis=='v' else ((r0,c),(r1,c));K=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    top={'S':(a,a) if axis=='v' else (b,a),'N':(b,b) if axis=='v' else (a,b),'E':(b,a) if axis=='v' else (b,b),'W':(a,b) if axis=='v' else (a,a)}
    mix=lambda p,q_,t:tuple(x+(y-x)*t for x,y in zip(p,q_))
    for i,s in enumerate('SENW'):
        if s in skip:continue
        p,q_=(*K[i],ze),(*K[(i+1)%4],ze);tq,tp=[(*x,zr) for x in top[s]];col=SL if s in'SW' else SL2;L=math.dist(p,q_)
        d=((q_[0]-p[0])/L,(q_[1]-p[1])/L);inn=(-d[1],d[0]);k_=0 if s in'SN' else 1
        if s in gab:
            t=abs(gab[s]-p[k_])/L;h=(GZ-ze)/GS/L;n1,n2=mix(p,q_,t-h),mix(p,q_,t+h);r=abs((tp[0]-p[0])*inn[0]+(tp[1]-p[1])*inn[1])*(GZ-ze)/(zr-ze)
            o=mix(p,q_,t);no=(o[0]+inn[0]*r,o[1]+inn[1]*r,GZ)
            if tp==tq:P_=[[p,n1,no,tp],[n2,q_,tq,no]]
            else:tm=mix(tp,tq,(gab[s]-tp[k_])/(tq[k_]-tp[k_]));P_=[[p,n1,no,tm,tp],[n2,q_,tq,tm,no]]
            E_=[(p,n1),(n2,q_)]
        else:P_=[[p,q_]+([tq] if tp==tq else [tq,tp])];E_=[(p,q_)]
        for x in P_:m.poly(x,'roof_slate',col)
        for x,y in E_:
            m.poly([(*x[:2],ze-.2),(*y[:2],ze-.2),y,x],'wood',WD)
            if not lod:m.poly([(*y[:2],ze-.2),(*x[:2],ze-.2),(x[0]+inn[0]*over,x[1]+inn[1]*over,ze-.2),(y[0]+inn[0]*over,y[1]+inn[1]*over,ze-.2)],'wood',WD)
    if lod:return
    if axis=='v':m.box(c-.09,c+.09,r0-.1,r1+.1,zr-.05,zr+.09,'metal','#33363b','d')
    else:m.box(r0-.1,r1+.1,c-.09,c+.09,zr-.05,zr+.07,'metal','#33363b','d')

def front(m,side_,c,wall_,back,lod):
    """Lower gable standing in front of a hip, with a stone coping. c: its centre; wall_: the wall plane; back: how deep."""
    n={'N':1,'E':1,'S':-1,'W':-1}[side_];hw=(GZ-7.75)/GS;o=wall_+n*.04
    at=(lambda s,d,z:(c+s,d,z)) if side_ in'NS' else (lambda s,d,z:(d,c+s,z))
    for sg in (-1,1):
        p=[at(sg*hw,o,7.75),at(sg*hw,back,7.75),at(0,back,GZ),at(0,o,GZ)]
        nx=(p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0])
        m.poly(p if nx>0 else p[::-1],'roof_slate',SL2)
    C.coping(m,at(-hw,wall_+n*.02,7.95),at(0,wall_+n*.02,GZ+.02),at(hw,wall_+n*.02,7.95),lod,t=.42,up=.2)
    if not lod:C.cross(m,*at(0,wall_+n*.02,GZ+.2),axis='y' if side_ in'NS' else 'x')

TU0,TU1,TV0,TV1=2.7,7.8,13.85,19.45
def tower(m,lod):
    K=[(TU0,TV0),(TU1,TV0),(TU1,TV1),(TU0,TV1)]
    for i,s in enumerate('SENW'):
        a,b=K[i],K[(i+1)%4];L=math.dist(a,b);c=L/2;o=[]
        for z0,sp,w in ((11.4,13.3,.8),(16.7,19.6,.95)):
            for d in (-.68,.68):o.append(lancet(c+d,w,z0,sp,glass='#17191a',dp=.45,hood=.18,quoin=False))
        if s=='N':o+=[lancet(c,2.0,2.95,5.0,kind='door',dp=.6,hood=.34),lancet(c,.9,7.6,9.1)]
        stonewall(m,a,b,o,22.35,lod,low=FOOT if s=='N' else 5.5 if s!='S' else 9)
        def trim(f,L_,o=o,s=s):
            for w in o[:4]:
                z=w['z0']+.2
                while z<w['spring']+.35:
                    f.poly([(w['x0']+.02,.06,z),(w['x1']-.02,.06,z),(w['x1']-.02,.3,z+.2),(w['x0']+.02,.3,z+.2)],'wood','#5a5c55');z+=.36
            if s=='N':
                P.bx(f,c-1.7,c+1.7,0,1.3,2.0,2.94,DR2,'stone','bd');P.bx(f,c-1.9,c+1.9,1.3,1.7,2.0,2.8,DR2,'stone','bd')
                for t in (-1,1):lamp(f,c+t*1.75,4.9)
        if not lod:face(m,a,b,trim)
    if not lod:
        for z0,z1,p in ((6.9,7.15,.1),(10.6,10.85,.1),(15.6,15.85,.1),(21.9,22.35,.18)):m.box(TU0-p,TU1+p,TV0-p,TV1+p,z0,z1,'stone',DR,'')
    for p,n in (((TU0+.38,TV1),(0,1)),((TU1-.38,TV1),(0,1)),((TU0,TV1-.38),(-1,0)),((TU1,TV1-.38),(1,0))):C.buttress(m,p,n,15.2,.7,.5,lod)
    # spire: a flared foot, then one straight pyramid
    cu,cv=(TU0+TU1)/2,(TV0+TV1)/2;R=[(TU1-cu+.42,TV1-cv+.42,22.38),(2.33,2.4,23.6),(.05,.05,41.9)]
    q4=lambda r:[(cu-r[0],cv-r[1],r[2]),(cu+r[0],cv-r[1],r[2]),(cu+r[0],cv+r[1],r[2]),(cu-r[0],cv+r[1],r[2])]
    for a,b in zip(R,R[1:]):
        A_,B=q4(a),q4(b)
        for i in range(4):j=(i+1)%4;m.poly([A_[i],A_[j],B[j],B[i]],'roof_slate',SL if i in(0,3) else SL2)
    m.poly(q4(R[0])[::-1],'wood',WD)
    if lod:return
    for z,r in ((41.7,.16),(42.2,.1)):m.box(cu-r,cu+r,cv-r,cv+r,z,z+.12,'metal','#5b5f58','')
    m.tube((cu,cv,41.8),(cu,cv,43.3),.04,n=6,slot='metal',color='#5b5f58');m.box(cu-.35,cu+.35,cv-.03,cv+.03,42.75,42.83,'metal','#5b5f58','')
    for ux,uy in ((0,-1),(1,0),(0,1),(-1,0)):                    # small louvred windows on the spire
        f=Mesh();d=2.33*(41.9-26)/(41.9-23.6);w=.42
        for sg in (-1,1):
            p=[(sg*(w+.12),-d-.35,27.0),(sg*(w+.12),-d+.55,27.0),(0,-d+.55,28.0),(0,-d-.35,28.0)];f.poly(p if sg>0 else p[::-1],'roof_slate',SL)
            p=[(sg*w,-d-.22,25.7),(sg*w,-d+.4,25.7),(sg*w,-d+.4,27.1),(sg*w,-d-.22,27.1)];f.poly(p if sg>0 else p[::-1],'wood',WD)
        f.poly([(-w,-d-.22,25.7),(w,-d-.22,25.7),(w,-d-.22,27.1),(0,-d-.22,27.9),(-w,-d-.22,27.1)],'wood',WD)
        f.poly([(-.24,-d-.24,25.95),(.24,-d-.24,25.95),(.24,-d-.24,26.9),(0,-d-.24,27.3),(-.24,-d-.24,26.9)],'wood','#2b2c2a')
        m.add(f,at=(cu,cv,0),yaw=math.atan2(ux,-uy))

def parish(m,R,lod,g):
    Z=tile(Polygon(R,[HOLE]),[('church',(-19,-6.2,-4.5,20),50,dict(top=-150,roof=False)),('church',(-6.2,-1.95,-2.45,20),50,dict(top=-150,roof=False)),
        ('church',(-1.95,7.1,.15,20),50,dict(top=-150,roof=False)),('church',(7.1,21.3,-4.5,20),50,dict(top=-150,roof=False)),('church',(21,27,0,15),50,dict(top=-150,roof=False)),
        ('linkA',(-6.4,-1.95,-5.9,-2.45),4.1,dict(top=.2)),('linkB',(-6.4,-1.95,-9.1,-5.9),2.85,dict(top=.2)),('east',(-2.95,12.6,-29,.2),2.42,dict(top=.22)),
        ('edge',(-17.3,-11.2,-27,-24.2),2.42,dict(top=.22)),('edge',(-4.5,-2.9,-29,-26.35),2.42,dict(top=.22))],('main',3.33,dict(top=.25)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name']
        if n=='church' or (nb and nb['name']=='church'):return None
        o=[];ex=[];mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);court=nb is None and -1.96<mid[0]<7.2 and -8.6<mid[1]<.2;out=nb is None
        if out and L>1.7:
            hi=2.05 if n in('east','edge') else 2.45;k=max(1,round((L-.6)/3.4));w=(L-.6)/k
            for i,x in enumerate(bays(L,k,.3)):
                if n=='edge' and s=='S' and i==k-1 and p0[0]>-5 or (n=='edge' and L<2):continue
                o.append(W(x,min(2.4,w-.8),1.0 if court else .8,hi,bars=(1,0),head=None,frame=ALU,depth=.16))
            if n=='east' and s=='S' and p0[1]<-28:                                # south door, on the steps in the record
                x=1.45+.0;o=[W(L/2,1.8,0,2.15,door=True,frame=ALU,leaf='#4a5254')]
                ex.append(lambda f,L:(bx(f,L/2-1.5,L/2+1.5,0,1.5,2.24,2.4,CONC,'concrete','b'),None if lod else (bx(f,L/2-1.6,L/2+1.6,0,.9,-1.3,-.015,CONC,'concrete','bd'),stair(f,L/2,3.0,-.02,-.6,.9,True,CONC),lamp(f,L/2+1.25,1.75))))
            if n=='east' and s=='E' and L>6 and p0[0]>5:                          # east door
                x=2.2;o=[w for w in o if w['x0']>x+1.0]+[W(x,1.1,0,2.15,door=True,frame=ALU,leaf='#4a5254')]
                ex.append(lambda f,L,x=x:None if lod else (lamp(f,x+.95,1.75),stair(f,x,1.6,0,-.15,0,False,CONC)))
        if out:
            def trim(f,L):
                bx(f,f.ends[0]+.01,f.ends[1]-.01,0,.13,z['top']-.42,z['top']-.21,CONC,'concrete')
                if out and L>5 and not lod:downpipe(f,.5,z['top']-.5)
            ex.append(trim);o[:]=[w for w in o if w['z0']>COURT-.1] if court else clear(o,p0,p1,g)
        return dict(color=BRK,ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    mass(m,Z,lod,-1.6,look,cope=CONC,back='#86604f')
    if not lod:
        plant(m,-12,-17,3.33,2.0,1.5,.65)
        for u,v,z in ((-17,-14,3.33),(-8,-13,3.33),(-7,-22,3.33),(-16,-21,3.33),(-1,-18,2.42),(5,-10.5,2.42)):m.tube((u,v,z-.05),(u,v,z+.5),.17,n=8,slot='metal',color=METAL)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.75)
    U0,U1,V0,V1=-17.9,21.0,-4.5,19.2;E1,EV0,EV1=26.05,.5,14.4;WX,EX,NV=-12.0,14.0,7.65
    sw=lambda *a,**k:stonewall(m,*a,**k)
    # -------- north side: east transept, aisle, west transept
    big=lambda c,w=2.9,z0=5.0,sp=8.4:lancet(c,w,z0,sp,hood=.3)
    gl=lambda c,o:o+[lancet(c+d,.85,4.8,6.4) for d in (-3.1,3.1)]
    sw((U1,V1),(TU1,V1),gl(U1-EX,[big(U1-EX)]),8.0,lod,gab=[(U1-EX,GZ)],plinth=3.4)
    sw((TU0,V1),(-5.7,V1),[lancet(x,1.0,4.0,5.2) for x in (1.6,4.2,6.8)],6.45,lod,plinth=3.4)
    sw((-5.7,V1),(U0,V1),[lancet(-5.7+12+d,1.05,4.6,6.2) for d in (-3.2,3.2)]+[lancet(6.3,1.7,4.4,6.2)],7.75,lod,plinth=3.4)
    # -------- west front
    c=V1-NV;sw((U0,V1),(U0,V0),[big(c,3.2,4.4,8.2)]+[lancet(c+d,.95,4.0,6.0) for d in (-3.6,3.6,-8.6,8.6)]+[rect(x,1.0,1.0,1.75) for x in (c+3.4,c+6.0,c+8.6)],7.75,lod,gab=[(c,GZ)],plinth=2.6)
    # -------- south side: west transept, the block beside it, nave, east transept
    sw((U0,V0),(-6.2,V0),[lancet(x,1.05,3.9,6.0) for x in (2.6,5.7,8.8)]+[rect(x,1.0,1.0,1.75) for x in (2.6,5.7,8.8)],7.75,lod,plinth=2.6)
    sw((-6.2,V0),(-6.2,-2.45),[],7.7,lod,low=3.9)
    sw((-6.2,-2.45),(-1.95,-2.45),[lancet(2.1,.8,5.0,6.2)],7.6,lod,low=3.0)
    sw((-1.95,-2.45),(-1.95,.15),[],7.6,lod)
    door=lancet(7.35,1.2,1.35,3.0,kind='door',dp=.45)
    sw((-1.95,.15),(7.1,.15),[lancet(x,1.0,3.3,5.2) for x in (1.7,4.4)]+[door],6.85,lod)
    if not lod:face(m,(-1.95,.15),(7.1,.15),lambda f,L:(P.bx(f,6.0,L-.05,0,.75,.0,1.33,DR2,'stone','bd'),stair(f,7.4,2.6,1.34,COURT,.75,True,DR2),lamp(f,6.35,2.9)))
    sw((7.1,.15),(7.1,V0),[lancet(2.3,.8,4.2,6.0)],7.75,lod)
    c=EX-7.1;sw((7.1,V0),(U1,V0),[big(c)]+[lancet(c+d,.85,4.6,6.4) for d in (-3.1,3.1)]+[rect(x,1.0,1.2,1.95) for x in (6.9,9.6,12.2)],7.75,lod,gab=[(c,GZ)],low=-1.4,plinth=2.8)
    # -------- east arm
    sw((U1,V0),(U1,EV0),[lancet(2.5,.9,4.2,6.0)],7.75,lod,plinth=2.8)
    sw((U1,EV0),(E1,EV0),[lancet(2.6,1.0,4.2,6.0)],7.7,lod,plinth=2.8)
    c=7.45-EV0;sw((E1,EV0),(E1,EV1),[big(c,3.2,4.8,8.3)]+[lancet(c+d,.9,4.5,6.4) for d in (-3.6,3.6)],7.7,lod,gab=[(c,GZ)],plinth=3.0)
    sw((E1,EV1),(U1,EV1),[lancet(2.45,1.0,4.4,6.0)],7.7,lod,plinth=3.4)
    sw((U1,EV1),(U1,V1),[lancet(2.4,.9,4.6,6.2)],7.75,lod,plinth=3.4)
    # -------- buttresses at corners and between windows
    n_,e_,s_,w_=(0,1),(1,0),(0,-1),(-1,0)
    B=[((U1-.4,V1),n_,7),((9.1,V1),n_,7),((-.2,V1),n_,5.7),((-2.8,V1),n_,5.7),((-6.3,V1),n_,7),((-10.4,V1),n_,7),((-13.6,V1),n_,7),((U0+.4,V1),n_,7),((U0,V1-.4),w_,7),((U0,NV+2.6),w_,7.6),((U0,NV-2.6),w_,7.6),((U0,NV+6),w_,7),((U0,NV-6),w_,7),((U0,V0+.4),w_,7),
       ((U0+.4,V0),s_,7),((-13.8,V0),s_,7),((-10.6,V0),s_,7),((U1-.4,V0),s_,7),((U1,V0+.4),e_,7),((U1,V1-.4),e_,7),((E1,EV0+.4),e_,7),((E1,EV1-.4),e_,7),((E1,7.45+2.6),e_,7.6),((E1,7.45-2.6),e_,7.6),((E1-.4,EV0),s_,7),((E1-.4,EV1),n_,7),((1.1,.15),s_,6),((3.85,.15),s_,6)]
    for p,n,z in B:C.buttress(m,p,n,z,.62,.42,lod)
    # -------- roofs
    roof(m,-18.3,-5.55,-4.9,19.6,7.9,'v',WX,1.35,13.3,lod,gab=dict(W=NV))
    roof(m,6.78,21.4,-4.92,19.62,7.92,'v',EX,.9,14.5,lod,gab=dict(N=EX,S=EX))
    roof(m,EX,26.45,.1,14.8,7.84,'u',7.45,EX,20.7,lod,skip='W',gab=dict(E=7.45))
    e=-.25;ze=RZ-1.29*(NV-e);p=[(WX,e,ze),(EX,e,ze),(EX,NV,RZ),(WX,NV,RZ)];m.poly(p,'roof_slate',SL)
    m.poly([(-5.6,e,ze-.2),(6.9,e,ze-.2),(6.9,e,ze),(-5.6,e,ze)],'wood',WD)
    v1,v2=13.6,19.6;z1=RZ-1.22*(v1-NV);z2=z1-.575*(v2-v1)
    m.poly([(EX,v1,z1),(WX,v1,z1),(WX,NV,RZ),(EX,NV,RZ)],'roof_slate',SL2);m.poly([(8.5,v2,z2),(-7,v2,z2),(-7,v1,z1),(8.5,v1,z1)],'roof_slate',SL2)
    m.poly([(2.8,v2,z2-.2),(-5.7,v2,z2-.2),(-5.7,v2,z2),(2.8,v2,z2)],'wood',WD)
    if not lod:
        m.box(WX+.1,EX-.1,NV-.09,NV+.09,RZ-.05,RZ+.05,'metal','#33363b','d')
        m.poly([(-5.7,v2-.45,z2-.2),(2.8,v2-.45,z2-.2),(2.8,v2,z2-.2),(-5.7,v2,z2-.2)][::-1],'wood',WD)
    m.poly([(-5.72,15.5,6.2),(-5.72,V1,6.2),(-5.72,V1,7.85),(-5.72,15.5,7.85)],'stone',GR[3])      # transept wall above the aisle roof
    front(m,'N',EX,V1,15.6,lod);front(m,'S',EX,V0,-1.0,lod);front(m,'E',7.45,E1,22.0,lod);front(m,'W',NV,U0,-13.6,lod)
    # block south-west of the nave: a lean roof up to a flat 10.6 m, and the 12.45 m flat-topped part behind it
    a_,b_=-8.0,-1.65;m.poly([(a_,-2.75,7.6),(b_,-2.75,7.6),(b_,.25,10.6),(a_,.25,10.6)],'roof_slate',SL);m.poly([(a_,.25,10.6),(b_,.25,10.6),(b_,2.9,10.6),(a_,2.9,10.6)],'roof_membrane',MEMB)
    m.poly([(b_,-2.75,7.6),(b_,2.9,7.6),(b_,2.9,10.6),(b_,.25,10.6)],'stone',GR[2]);m.poly([(a_,-2.75,7.4),(b_,-2.75,7.4),(b_,-2.75,7.6),(a_,-2.75,7.6)],'wood',WD)
    if not lod:m.poly([(a_,-2.3,7.55),(b_,-2.3,7.55),(b_,-2.75,7.55),(a_,-2.75,7.55)],'wood',WD)
    m.box(-9.3,-4.4,-.35,4.2,8.6,12.3,'roof_slate',SL2,'du');m.box(-9.42,-4.28,-.47,4.32,12.3,12.47,'metal','#5a5e60','' if not lod else 'd')
    if not lod:
        face(m,(-9.3,-.35),(-4.4,-.35),lambda f,L:louvre(f,L/2+.9,1.8,11.0,12.0))
    m.box(-7.6,-6.1,6.5,8.0,15.5,19.3,'stone',GR[1],'du' if not lod else 'd')
    if not lod:m.box(-7.72,-5.98,6.38,8.12,19.3,19.52,'stone',DR,'');m.box(-7.7,-6.0,6.4,8.1,17.9,18.1,'stone',DR,'')
    tower(m,lod);parish(m,R,lod,g)
draw.angle=A
build=turned(draw)
