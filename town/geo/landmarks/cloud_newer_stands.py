"""Shared by the two grandstands of Pratt Field (not a landmark itself). Building frame: x along the stand, the field on the -y side,
z=0 at the ground behind the stand; the track in front lies .9 m lower. All sizes are from the public laser scan of 14 May 2024:
front walk 1.1 m, nine rows of seats .59 m deep and .2 m high, a wall 1.3 m thick and 4.6 m high behind them, ramps round both ends,
floodlight masts 25 and 28 m high behind the stands."""
from cloud_newer_common import *
NAME,IDS='cloud_newer_stands',[]
CON='#b3afa5';CON2='#a19d93';BRK='#8c4a3a';CAP='#cfc8b8';ALU='#b9bdbf';RAIL='#2f3437';N=9;Y0,YF,YB,YE=-3.3,-5.75,2.0,3.35;ZW=1.12;RISE,TREAD=.2,(YB-Y0)/N

def sloped(m,P,foot,color=CON,slot='concrete'):
    """Ramp or landing: corners (x,y,z) counter-clockwise, closed down to foot."""
    m.poly(P,slot,color)
    for a,b in zip(P,P[1:]+P[:1]):m.poly([(a[0],a[1],foot),(b[0],b[1],foot),b,a],slot,shade(color,.9))

def bar(m,a,b,lod=0,h=1.05,pickets=True,color=RAIL,step=1.8,last=True):
    """Rail between two points (x,y,z of the floor) that may slope."""
    L=math.dist(a,b)
    if L<.2:return
    P=lambda t,d:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t+d)
    m.tube(P(0,h),P(1,h),.028,n=4 if lod else 6,slot='metal',color=color,caps=False)
    if lod:return
    m.tube(P(0,.12),P(1,.12),.018,n=4,slot='metal',color=color,caps=False);m.tube(P(0,h*.56),P(1,h*.56),.016,n=4,slot='metal',color=color,caps=False)
    k=max(1,round(L/step))
    for i in range(k+1 if last else k):m.tube(P(i/k,0),P(i/k,h),.024,n=4,slot='metal',color=color,caps=False)

def grand(m,x0,x1,aisles,lod,gap=None,back=None,ramps=(8.6,8.6)):
    """gap: (from, to) where a building takes the place of the back wall; back(f, L): what is on the back of the wall."""
    foot=-1.6;P=[(YF,foot),(YB,foot),(YB,ZW+RISE*(N-1))]
    for i in range(N-1,-1,-1):
        y=Y0+TREAD*i;P.append((y,ZW+RISE*i));
        if i:P.append((y,ZW+RISE*(i-1)))
    P=[p for i,p in enumerate(P) if i==0 or p!=P[i-1]]
    if lod:P=[(YF,foot),(YB,foot),(YB,ZW+RISE*(N-1)+.2),(Y0,ZW+.2),(Y0,ZW),(YF,ZW)]
    else:P.append((YF,ZW))
    m.extrude(P,x0,x1,'concrete',CON)
    seg=[];x=x0+.15
    for a in list(aisles)+[x1+.45]:seg.append((x,a-.6));x=a+.6
    if not lod:
        for i in range(N):
            y=Y0+TREAD*i;z=ZW+RISE*i
            for a,b in seg:
                if b-a<.5:continue
                m.box(a,b,y+.12,y+.40,z+.38,z+.43,'metal',ALU,'')
                k=max(1,round((b-a)/2.4))
                for j in range(k+1):c=min(max(a+(b-a)*j/k,a+.2),b-.2);m.box(c-.03,c+.03,y+.2,y+.34,z,z+.38,'metal','#8f9496','du')
        for a in aisles:
            for i in range(1,N):y=Y0+TREAD*i;m.box(a-.5,a+.5,y-.3,y,ZW+RISE*(i-1),ZW+RISE*(i-.5),'concrete',CAP,'d')     # half steps in the aisles
            for k in (1,4.2):bar(m,(a,Y0+TREAD*(k+.1),ZW+RISE*k),(a,Y0+TREAD*(k+2.6),ZW+RISE*(k+2.5)),step=1.2,h=.95)
    else:
        for i in range(0,N,2):y=Y0+TREAD*i;m.poly([(x0,y,ZW+RISE*i+.44),(x1,y,ZW+RISE*i+.44),(x1,y+.4,ZW+RISE*i+.44),(x0,y+.4,ZW+RISE*i+.44)],'metal',ALU)
    # front of the walk: joints and a drip edge, then the rail
    if not lod:
        for i in range(int((x1-x0)/4.6)+1):m.box(x0+.1+i*4.6,x0+.16+i*4.6,YF-.03,YF,foot,ZW-.22,'concrete',CON2,'bdu')
        m.box(x0,x1,YF-.07,YF,ZW-.2,ZW+.01,'concrete',CAP,'b')
        for a in aisles[1:-1:2]:                                       # a way down to the track
            for i in range(9):m.box(a-1.2,a+1.2,YF-.08-(i+1)*.28,YF-.08-i*.28,foot,ZW-.02-(i+1)*.2,'concrete',CON if i%2 else CON2,'bd')
            for s in (-1.15,1.15):bar(m,(a+s,YF-.1,ZW),(a+s,YF-2.5,ZW-1.75),step=1.2)
    cuts=[x0]+([c for a in aisles[1:-1:2] for c in (a-1.2,a+1.2)] if not lod else [])+[x1]
    for a,b in zip(cuts[::2],cuts[1::2]):bar(m,(a+.05,YF+.08,ZW),(b-.05,YF+.08,ZW),lod)
    # wall behind the rows
    H=4.45
    for a,b in ([(x0,x1)] if not gap else [(x0,gap[0]),(gap[1],x1)]):
        face(m,(b,YE),(a,YE),lambda f,L:(back or plain)(f,L,H,lod,b))
        m.poly([(a,YB,ZW+RISE*(N-1)),(b,YB,ZW+RISE*(N-1)),(b,YB,H),(a,YB,H)],'brick',BRK)
        for x,s in ((a,-1),(b,1)):
            q_=[(x,YE,foot),(x,YB,foot),(x,YB,H),(x,YE,H)];m.poly(q_ if s<0 else q_[::-1],'brick',shade(BRK,.95))
        m.box(a-.06,b+.06,YB-.07,YE+.09,H,H+.16,'stone',CAP,'')
        if not lod:
            for i in range(int((b-a)/3.6)+1):x=a+.25+i*((b-a-.5)/max(1,int((b-a)/3.6)));m.box(x-.22,x+.22,YB-.09,YB,ZW+RISE*(N-1),H,'brick',shade(BRK,.92),'bdu')
    # ramps: up behind the wall, round the corner, along the end to the front walk
    for s,x,n in ((-1,x0,ramps[0]),(1,x1,ramps[1])):
        w=1.75;X=lambda d:x+s*d;e=YE+.15+1.65;zc=.62
        A=[(X(-n),YE+.15,.03),(X(0),YE+.15,zc),(X(0),e,zc),(X(-n),e,.03)];B=[(X(0),YE+.15,zc),(X(w),YE+.15,zc),(X(w),e,zc),(X(0),e,zc)]
        C=[(X(0),YF+1.7,ZW),(X(w),YF+1.7,ZW),(X(w),YE+.15,zc),(X(0),YE+.15,zc)];D=[(X(0),YF,ZW),(X(w),YF,ZW),(X(w),YF+1.7,ZW),(X(0),YF+1.7,ZW)]
        for q_ in (A,B,C,D):sloped(m,q_ if s>0 else q_[::-1],foot,CON2 if q_ is A or q_ is C else CON)
        Q=[(X(-n),e-.08,.03),(X(0),e-.08,zc),(X(w-.08),e-.08,zc),(X(w-.08),YF+1.7,ZW),(X(w-.08),YF+.08,ZW),(X(.12),YF+.08,ZW)]
        for a,b in zip(Q,Q[1:]):bar(m,a,b,lod,last=b is Q[-1])
        bar(m,(X(-.1),Y0,ZW+.1),(X(-.1),YB-.1,ZW+RISE*(N-1)+.1),lod)

def plain(f,L,H,lod,b):
    """Back of the wall: brick piers with sunk panels, a stone foot, store doors, louvres."""
    n=max(1,round(L/3.6));w=L/n;q(f,0,L,-1.6,H,0,BRK,'brick');D=[i for i in range(n) if i%6==4]
    if lod:return
    x=0
    for i in D+[n+9]:
        c=(i+.5)*w;e=min(L,c-1.25);bx(f,x,e,0,.14,-1.2,.45,'#9d978b','stone','bd');x=c+1.25
    for i in range(n+1):x=min(max(i*w,.22),L-.22);bx(f,x-.22,x+.22,0,.12,.45,H,shade(BRK,.93),'brick','bdu')
    for i in range(n):
        a,c=i*w+.22,(i+1)*w-.22;bx(f,a,c,0,.06,H-.55,H,shade(BRK,.93),'brick','bdu')
        for j in range(4):x=a+(c-a)*(j+.5)/4;bx(f,x-.1,x+.1,0,.1,H-.72,H-.55,shade(BRK,.88),'brick','b')
        c=(i+.5)*w
        if i in D:
            bx(f,c-1.25,c+1.25,0,.1,2.62,2.86,CAP,'stone');q(f,c-1.1,c+1.1,-.3,2.6,.03,'#3e4a44','metal_panel')
            for x in (c-1.1,c,c+1.06):bx(f,x,x+.04,.03,.06,-.02,2.6,'#2f3834','metal')
            bx(f,c-.16,c-.1,.03,.1,1.0,1.25,'#b9bdbf','metal');lamp(f,c+1.5,2.2);bx(f,c-1.25,c+1.25,.03,1.2,-.6,.02,'#a5a197','concrete','bd')
        elif min(c,L-c)>9 or L<30 and 9<min(L-c,99):
            bx(f,c-.65,c+.65,0,.05,2.3,2.95,CAP,'stone');q(f,c-.55,c+.55,2.38,2.87,.055,'#4a5254','metal')
            for k in range(4):bx(f,c-.52,c+.52,.055,.09,2.42+k*.12,2.46+k*.12,'#8d9294','metal')

def mast(m,x,y,h,lod,foot=-.6,n=6):
    """Floodlight mast: tapered steel, two racks of lamps that look at the field, two single lamps lower down (all in the scan)."""
    m.tube((x,y,foot),(x,y,.5),.42,n=6 if lod else 10,slot='concrete',color='#a5a197');m.tube((x,y,.5),(x,y,h),.24,.11,n=5 if lod else 9,slot='metal',color='#8d9294')
    for z,k in ((h-.25,n),(h-1.4,n)):
        m.box(x-3.1,x+3.1,y-.06,y+.06,z-.06,z+.06,'metal','#7d8284','')
        for i in range(k):
            if lod and i%2:continue
            c=x-2.85+5.7*i/(k-1);w=.27 if not lod else .5;m.poly([(c-w,y-.5,z-.12),(c+w,y-.5,z-.12),(c+w,y-.28,z+.36),(c-w,y-.28,z+.36)],'glass','#dfe6e8')
            m.poly([(c+w,y-.06,z-.12),(c-w,y-.06,z-.12),(c-w,y-.06,z+.36),(c+w,y-.06,z+.36)],'metal','#53585a')
            m.poly([(c-w,y-.06,z+.36),(c-w,y-.28,z+.36),(c+w,y-.28,z+.36),(c+w,y-.06,z+.36)],'metal','#53585a')
            for s in (-1,1):q_=[(c+s*w,y-.06,z-.12),(c+s*w,y-.5,z-.12),(c+s*w,y-.28,z+.36),(c+s*w,y-.06,z+.36)];m.poly(q_ if s<0 else q_[::-1],'metal','#53585a')
    if not lod:
        for z in (10.3,15.4):
            m.box(x-.7,x+.7,y-.05,y+.05,z-.05,z+.05,'metal','#7d8284','')
            for s in (-.6,.6):m.box(x+s-.2,x+s+.2,y-.4,y-.1,z-.05,z+.3,'metal','#53585a','');m.poly([(x+s-.17,y-.405,z),(x+s+.17,y-.405,z),(x+s+.17,y-.405,z+.26),(x+s-.17,y-.405,z+.26)],'glass','#dfe6e8')
        m.box(x-.2,x+.2,y+.24,y+.5,1.0,2.0,'metal','#7a8082','')
