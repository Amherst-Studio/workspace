"""Bowditch Greenhouse, UMass Amherst, toa-10818: a flat-roofed brick laboratory block, a low head house and one glass house.

The record is named after the greenhouse, but most of the outline is the laboratory block beside it (Bowditch Hall, inferred). No page read
 describes the outside; one lists a greenhouse addition of 2011.
MEASURED (2015 public laser scan): block roof 8.74 m, head house 3.24 m, glass house with ridge 5.5 m and eaves 2.1 m turned 40 degrees,
 the link with a small ridge at 2.65 m, the steps on the north side, one roof unit. MEASURED (record): the outline and the steps.
 The ground is 3.2 m higher on the east side of the block than on the west.
INFERRED: three low storeys, the lowest one buried on the east side; brick; glass on the greenhouse roof (the laser passes through it).
INVENTED: windows, doors, bands, louvres, glazing bars, roof vents, fans, water tank, lamps, colours.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .65 m lower, so the seat is -.65.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_north import *

NAME='cloud_umass_north_bowditch';IDS=['toa-10818'];A=-27;SEAT={'toa-10818':-.65}
G={0:[-0.3,0.75,1.18,1.45,1.41,1.28,0.18],1:[0.18,-0.39,-0.97],2:[-0.97,-1.19,-1.13,-1.22,-1.13,-1.2,-1.35],3:[-1.35,-0.67],4:[-0.67,-0.97],5:[-0.97,-0.8],6:[-0.8,-0.6],7:[-0.6,-0.72,-0.74,-0.81],
   8:[-0.81,-0.74,-0.67],9:[-0.67,-0.69,-0.75,-0.74,-0.75,-0.72,-0.57],10:[-0.57,-0.55,-0.4],11:[-0.4,-0.62,-0.51],12:[-0.51,-0.3]}
BRICK='#a2674f';BRICK2='#8b5643';LIME='#cfc8b8';FR='#d6d6cf';DK='#4a5255';GL=('#33474f','#3e545d','#2d4048');PANE=('#9db3b3','#a9bdbb','#93abac');BAR='#dfe3e1'
FLO=(0,2.95,5.85);TOP=8.72
X0,X1,Y0,Y1,YR,ZE,ZR=-20.21,11.53,-22.85,-9.95,-16.4,2.08,5.5        # the glass house in its own frame

def glasshouse(m,g,lod):
    P=lambda x,y:rot(40,[(x,y)])[0]
    pt=lambda x,y,z:(*P(x,y),z)
    n=36;xs=[X0+(X1-X0)*i/n for i in range(n+1)]
    for s,ye in ((-1,Y0),(1,Y1)):
        o=.18;ze=ZE-o*(ZR-ZE)/6.45;yo=ye+s*o
        ch=[(X0,X1)] if lod else [(xs[i],xs[i+4]) for i in range(0,n,4)]
        for k,(a,c) in enumerate(ch):
            q_=[pt(a,yo,ze),pt(c,yo,ze),pt(c,YR,ZR),pt(a,YR,ZR)];m.poly(q_ if s<0 else q_[::-1],'glass',PANE[(k*2+(s>0))%3])
        if lod:continue
        N=(ZR-ZE)/6.45;nl=math.hypot(1,N);h=.05                  # glazing bars standing on the glass
        for i,x in enumerate(xs):
            w=.05 if i%4==0 else .022;a,c=max(X0,x-w),min(X1,x+w);t=lambda y,z:(y+s*N/nl*h,z+h/nl)
            (y0,z0),(y1,z1)=t(yo,ze),t(YR+s*.1,ZR-.1*N)
            q_=[pt(a,y0,z0),pt(c,y0,z0),pt(c,y1,z1),pt(a,y1,z1)];m.poly(q_ if s<0 else q_[::-1],'metal',BAR)
            for xx,e in ((a,-1),(c,1)):
                q_=[pt(xx,yo,ze),pt(xx,YR+s*.1,ZR-.1*N),pt(xx,y1,z1),pt(xx,y0,z0)];m.poly(q_ if (e*s>0) else q_[::-1],'metal',BAR)
        for i in range(2,n-3,8):                                # opened ridge vents
            a,c=xs[i]+.03,xs[i+4]-.03;ya,za=YR+s*.12,ZR+.1;yb,zb=YR+s*1.25,ZR-1.25*N+.36
            q_=[pt(a,yb,zb),pt(c,yb,zb),pt(c,ya,za),pt(a,ya,za)];m.poly(q_ if s<0 else q_[::-1],'glass','#b4c6c4');q2=[(x,y,z-.05) for x,y,z in q_];m.poly(q2[::-1] if s<0 else q2,'metal',BAR)
            q_=[pt(a,yb,zb-.07),pt(c,yb,zb-.07),pt(c,yb,zb),pt(a,yb,zb)];m.poly([tuple(p) for p in (q_ if s<0 else q_[::-1])],'metal',BAR)
        # gutter
        p,q0=P(X0 if s<0 else X1,yo),P(X1 if s<0 else X0,yo);face(m,p,q0,lambda f,L:bx(f,0,L,-.02,.12,ze-.14,ze+.02,BAR,'metal',''))
    if not lod:
        for a,c,e in (((X0,YR-.12),(X1,YR-.12),0),((X1,YR+.12),(X0,YR+.12),0)):face(m,P(*a),P(*c),lambda f,L:q(f,0,L,ZR-.02,ZR+.1,0,BAR,'metal'))
        m.poly([pt(X0,YR-.12,ZR+.1),pt(X1,YR-.12,ZR+.1),pt(X1,YR+.12,ZR+.1),pt(X0,YR+.12,ZR+.1)],'metal',BAR)
    C=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]
    for i in range(4):
        a,c=C[i],C[(i+1)%4];end=i in(1,3)
        def fn(f,L):
            top=(lambda x:ZE+(ZR-ZE)*(1-abs(x-L/2)/(L/2))) if end else (lambda x:ZE)
            f.poly([(0,0,-.8),(L,0,-.8),(L,0,.6),(0,0,.6)],'concrete',LIME)
            k=(8 if end else n//2) if not lod else (2 if end else 1);xx=[L*j/k for j in range(k+1)]
            for j,(u,v) in enumerate(zip(xx,xx[1:])):
                r=[(u,0,.6),(v,0,.6),(v,0,top(v)-.02),(u,0,top(u)-.02)];f.poly([p for t,p in enumerate(r) if t==0 or math.dist(p,r[t-1])>.01],'glass',PANE[(j+i)%3])
            if lod:return
            for x in xx:
                w=.07 if x in(xx[0],xx[-1]) else .03;p,r=max(0,x-w),min(L,x+w);bx(f,p,r,0,.06,.6,min(top(p),top(r))-.03,BAR,'metal','bdu')
            bx(f,0,L,0,.09,.52,.64,'#b9b4a8','concrete','b')
            if end:
                bx(f,.1,L-.1,0,.07,ZE-.03,ZE+.05,BAR,'metal','b')
                x=L/2;g_=g(*P(a[0],YR));q(f,x-.9,x+.9,-.0,2.0,.08,BAR,'metal')
                for s in (-1,1):q(f,x+s*.44-.36,x+s*.44+.36,.75,1.92,.095,'#7f979b','glass');q(f,x+s*.44-.36,x+s*.44+.36,.1,.68,.095,'#c7ccca','metal_panel')
                bx(f,x-1.2,x+1.2,0,1.3,-.5,.05,'#b9b4a8','concrete','bd');lamp(f,x+1.15,1.7)
                for s in (-1,1):                                 # exhaust fans with louvres
                    louvre(f,x+s*3.1,1.05,1.0,2.0)
                louvre(f,x,.8,3.6,4.2)
        face(m,P(*a),P(*c),fn)

def draw(m,b,lod,pieces):
    ring=square(uv(b['ring'],A));r=ring;g=slope(uv(b['ring'],A),G,-.65)
    Z=tidy(tile(ring,[('house',[r[7],r[8],r[9],r[10],r[11],r[12]],2.0,dict(top=0,roof=False)),('corr',[r[6],r[7],r[12],r[0]],2.0,dict(top=0,roof=False)),
        ('hi',(-20,5,6.68,40),TOP,dict(top=.14))],('low',3.22,dict(top=.14))))
    w3=lambda x,w,z0,z1,k,n=1,rr=1,**o:W(x,w,z0,z1,head=None,frame=FR,glass=GL[k%3],bars=(n,rr),**o)
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];o=[];ex=[];at=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        if n in('house','corr') or L<.6:return None if n!='low' else dict(color=BRICK2)
        k_=max(1,round(L/2.7));X=bays(L,k_);out=nb is None
        if n=='hi':
            for fi,fz in enumerate(FLO):
                for k,x in enumerate(X):
                    if fz+.9<low+.35:continue
                    o.append(w3(x,1.75,fz+.92,fz+2.42,k+fi,1,1))
            if s=='N':
                x=8.1;zd=.78;o[:]=[w for w in o if w['x1']<x-1.15 or w['x0']>x+1.15 or w['z0']>zd+2.6]
                o.append(W(x,1.8,zd,zd+2.3,door=True,head=None,frame=DK,leaf='#46585a',depth=.3))
                o.append(w3(x,1.75,4.4,5.4,1,1,0)) if not any(abs((w['x0']+w['x1'])/2-x)<1.6 and 3.5<w['z0']<5 for w in o) else None
                ex.append(lambda f,L:(stair(f,x,2.4,zd,at(x),0,True,LIME),lamp(f,x+1.3,zd+1.9),hood(f,x,2.6,zd+2.42,1.5,'#d9d8cf')))
            if s=='E':
                x=X[2];doorway(o,ex,x,1.8,2.95,2.3,lod=lod,frame=DK,leaf='#46585a',cover=1.4,hoodcolor='#d9d8cf',step=.75)
                ex.append(lambda f,L:bx(f,x-1.6,x+1.6,1.5,1.85,2.1,2.68,'#c4bfb3','concrete','bd'))
            if s=='W':doorway(o,ex,X[-2],1.1,at(X[-2])+.75,2.15,lod=lod,frame=DK,leaf='#46585a',cover=1.1,hoodcolor='#d9d8cf',step=.9)
            def e(f,L):
                for fz in FLO:
                    if fz+.5>low:band(f,L,o,fz+.72,fz+.9,.06,LIME);band(f,L,o,fz+2.44,fz+2.6,.05,LIME) if fz<5 else None
                for i in range(1,k_):
                    x_=L*i/k_
                    for fz in FLO:                               # raised brick between the windows
                        if fz+.9>low+.35 and not any(w.get('door') and w['x0']-.5<x_<w['x1']+.5 and w['z0']<fz+2.4 for w in o):bx(f,x_-.36,x_+.36,0,.06,fz+.92,fz+2.42,BRICK2,'brick','b')
                fascia(f,L,8.3,8.64,.18,LIME)
                if out:[spout(f,L*i/k_,max(at(L*i/k_)-.1,-.9),8.3) for i in ((2,k_-2) if L>20 else ())]
                if L<20 and out:louvre(f,X[0],1.2,.2,.75) if at(X[0])<-.2 else None
                if s=='S':                                       # ladder from the low roof
                    x_=X[-1]+1.25
                    for t in (-.22,.22):f.tube((x_+t,-.2,3.4),(x_+t,-.2,9.5),.03,n=5,slot='metal',color=DK,caps=False)
                    for j in range(15):bx(f,x_-.22,x_+.22,.18,.22,3.7+j*.36,3.73+j*.36,DK,'metal','')
            ex.append(e)
        elif n=='low':
            for k,x in enumerate(X):
                if L>2:o.append(w3(x,min(1.75,L-.9),.95,2.45,k,1,1))
            if s=='W' and L>6:
                x=X[1];zg=at(x)+.1;o=[w for w in o if abs((w['x0']+w['x1'])/2-x)>1];ex.append(lambda f,L:(rollup(f,x,2.3,zg,zg+2.6),lamp(f,x+1.5,zg+2.2)))
            if s=='S' and L>6:doorway(o,ex,X[1],1.1,.08,2.2,lod=lod,frame=DK,leaf='#46585a',cover=1.1,hoodcolor='#d9d8cf',step=.8)
            if s=='E' and L>5:doorway(o,ex,X[-1],1.0,at(X[-1])+.05 if at(X[-1])>.0 else .05,2.1,lod=lod,frame=DK,leaf='#46585a',cover=0)
            def e(f,L):
                fascia(f,L,2.78,3.14,.2,LIME)
                if L>5:[spout(f,L-.5,max(at(L-.5)-.1,-.9),2.78)]
            ex.append(e)
        return dict(color=BRICK,ops=clear(o,p0,p1,g,.12) if out else o,extra=(lambda f,L:[e(f,L) for e in ex]) if not lod else None)
    mass(m,Z,lod,-1.4,look,deckcol='#8c8d8a',cope=LIME,back=BRICK2)
    # ---- the link: glass walls and a low ridge
    a,c,d,e_=[into(40,*p) for p in (r[6],r[7],r[12],r[0])];xw,xe=(a[0]+c[0])/2,(d[0]+e_[0])/2;y0=Y1+.02;P=lambda x,y,z:(*rot(40,[(x,y)])[0],z)
    ya,yb=a[1],e_[1];xm=(xw+xe)/2;ym=(ya+yb)/2;h0,h1=2.15,2.65
    m.poly([P(xw-.1,y0,h0),P(xm,y0,h1),P(xm,ym+.3,h1),P(xw-.1,ya+.05,h0)],'glass',PANE[0]);m.poly([P(xm,y0,h1),P(xe+.1,y0,h0),P(xe+.1,yb+.05,h0),P(xm,ym+.3,h1)],'glass',PANE[1])
    for q0,q1,L in ((P(xw,ya,0)[:2],P(xw,y0,0)[:2],ya-y0),(P(xe,y0,0)[:2],P(xe,yb,0)[:2],yb-y0)):
        def fn(f,L):
            f.poly([(0,0,-1),(L,0,-1),(L,0,.55),(0,0,.55)],'concrete',LIME);k=5 if not lod else 1
            for j in range(k):f.poly([(L*j/k,0,.55),(L*(j+1)/k,0,.55),(L*(j+1)/k,0,h0),(L*j/k,0,h0)],'glass',PANE[j%3])
            if lod:return
            for j in range(k+1):x=L*j/k;bx(f,max(0,x-.04),min(L,x+.04),0,.06,.55,h0-.12,BAR,'metal','bdu')
            bx(f,0,L,0,.13,h0-.12,h0+.02,BAR,'metal','b');bx(f,0,L,0,.09,.47,.6,'#b9b4a8','concrete','b')
        face(m,q0,q1,fn)
    if not lod:
        for j in range(8):
            y=y0+(min(ya,yb)-y0)*j/7
            for x_,s in ((xw-.1,-1),(xe+.1,1)):
                p=[P(x_,y-.02,h0+.03),P(x_,y+.02,h0+.03),P(xm,y+.02,h1+.03),P(xm,y-.02,h1+.03)];m.poly(p if s>0 else p[::-1],'metal',BAR)
    glasshouse(m,g,lod)
    # ---- roof things
    m.box(-10.2,-9.1,11.6,13.4,TOP,9.65,'metal_panel','#a3a8a6','d')
    if not lod:
        m.tube((-9.65,12.1,9.65),(-9.65,12.1,9.8),.38,n=10,slot='metal',color=METAL)
        for u,v in ((-3.4,9.5),(-3.4,20.5),(-10.4,26.5),(-6.9,16.5)):m.tube((u,v,TOP),(u,v,9.05),.2,n=8,slot='metal',color=METAL);m.tube((u,v,9.05),(u,v,9.2),.42,n=8,slot='metal',color=METAL)
        m.box(-7.5,-6.3,2.2,3.4,3.22,3.75,'metal_panel','#a3a8a6','d')
        q0=rot(40,[(-22.0,-13.0)])[0];zg=g(*q0);m.tube((*q0,zg-.2),(*q0,zg+1.7),.75,n=14,slot='metal',color='#5f6f63');m.tube((*q0,zg+1.7),(*q0,zg+1.95),.75,.12,n=14,slot='metal',color='#55655a')
draw.angle=A
build=turned(draw)
