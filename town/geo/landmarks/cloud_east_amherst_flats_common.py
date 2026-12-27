"""The four flats blocks of East Amherst Village, toa-9824, 9807, 9878 and 9894 (not a landmark itself): one builder.

One design, set down two ways on a slope: a cross gable at each end (ridge across the block) and stepped sections with ridges along it,
8:12 roofs throughout. kind 'n' (9824, 9807: the taller form, entrances north, decks south) and kind 's' (9878, 9894: the lower form,
entrances and canopies south, patios north). Every cloud_east_amherst_flats_<x>.py gives the numbers fitted to its own scan.
MEASURED / FOUND / INFERRED / MADE UP: see each building file and out/research/toa-9824.md.
Frame: u along the block (the angle of the record's outline), v across it, z up.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME,IDS='cloud_east_amherst_flats_common',[]      # so that building every file in this folder stays harmless

# ------------------------------------------------------------ roof: groups of planes (a,b,c) with z=a*u+b*v+c
def along_u(v0,z,sm,sp):
    """Ridge along the block at v0: sm the slope on the -v side, sp on the +v side."""
    return [('s',(0.,sm,z-sm*v0)),('n',(0.,-sp,z+sp*v0))]
def across(u0,z,s):
    """Cross gable: ridge across the block at u0."""
    return [('w',(s,0.,z-s*u0)),('e',(-s,0.,z+s*u0))]

def gable_from(u1,uA,zA,sA,zB):
    """The next gable starts where its ridge meets the end roof's slope; started lower it stood proud as a little gablet."""
    zB=min(zB,zA-.01);return max(u1,uA+(zB-zA)/sA+.005),zB

def zones_of(P):
    """[(u0,u1,v0,v1, groups)], first wins."""
    p=P['fit'];c=P['cut'];B=99
    if P['kind']=='n':
        uA,zA,sA,vB,zB,bs,bn,vC,zC,sC,vD,zD,ds,dn,uE,zE,sE=p;u1,u2,u3,u4,u5,u6=c
        u1,zB=gable_from(u1,uA,zA,sA,zB)
        A=across(uA,zA,sA);D=along_u(vD,zD,ds,dn);E=across(uE,zE,sE)
        return [(-B,u1,-B,B,[A]),(u1,u2,-B,B,[A,along_u(vB,zB,bs,bn)]),(u2,-7.5,-B,-4.3,[A]),(u2,u3,-B,B,[along_u(vB,zB,0.,bn)]),
                (u3,u4,-B,B,[along_u(vC,zC,sC,sC)]),(u4,u5,-B,B,[D,E]),(u5,u6,-B,B,[E,D]),(u6,B,-B,B,[E])]
    uA,zA,sA,vB,zB,bs,bn,vC,zC,sC,vD,zD,ds,uE,zE,sE=p;u1,u2,u3,u4,u5=c
    u1,zB=gable_from(u1,uA,zA,sA,zB)
    A=across(uA,zA,sA);E=across(uE,zE,sE)
    return [(-B,u1,-B,B,[A]),(u1,u2,-B,B,[A,along_u(vB,zB,bs,bn)]),(u2,u3,-B,B,[along_u(vC,zC,sC,sC)]),
            (u3,u4,4.65,B,[E]),(u3,u4,-B,B,[along_u(vD,zD,ds,0.)]),(u4,u5,-B,B,[along_u(vD,zD,ds,ds),E]),(u5,B,-B,B,[E])]

def height(groups,u,v):return max(min(a*u+b*v+c for _,(a,b,c) in g) for g in groups)

# ------------------------------------------------------------ small things
def gwin(f,x,z0,w,h,P,lod,n=2):
    """A window set on a gable above the eave line (the wall is not cut there)."""
    tr=P['trim']
    if lod:q(f,x-w/2,x+w/2,z0,z0+h,.02,GLZ[1],'glass');return
    q(f,x-w/2-.09,x+w/2+.09,z0-.09,z0+h+.12,.018,tr,'paint');q(f,x-w/2,x+w/2,z0,z0+h,.03,GLZ[int(hsh(x,z0,P['seed'])*4)],'glass')
    if hsh(z0,x,P['seed']+2)<.5:q(f,x-w/2+.04,x+w/2-.04,z0+h*.55,z0+h-.04,.036,DRAPE[int(hsh(x,z0,P['seed']+4)*len(DRAPE))],'paint')
    for i in range(1,n):q(f,x+w*(i/n-.5)-.03,x+w*(i/n-.5)+.03,z0,z0+h,.042,tr,'paint')
    bx(f,x-w/2-.12,x+w/2+.12,0,.07,z0-.12,z0-.05,tr,'paint','b')

def louvre(f,x,z,P):
    q(f,x-.36,x+.36,z-.06,z+.5,.015,P['trim'],'paint');q(f,x-.28,x+.28,z,z+.44,.022,'#83868a','metal')
    for r in range(4):q(f,x-.28,x+.28,z+.02+r*.11,z+.06+r*.11,.03,'#c9c8c2','paint')

def meters(f,x,z,n):
    for i in range(n):
        bx(f,x+i*.3,x+i*.3+.22,0,.11,z,z+.34,'#8b8e8c','metal','b');q(f,x+i*.3+.05,x+i*.3+.17,z+.14,z+.28,.113,'#c3ccd0','glass')
    bx(f,x-.08,x+n*.3,0,.06,z-.14,z-.02,'#6f7270','metal','b');bx(f,x+.04,x+.1,0,.05,z-.6,z-.14,'#6f7270','metal','b')

def fence(m,p0,p1,z0,z1,c,lod):
    """Privacy screen between two patios: boards seen from both sides."""
    (ax,ay),(bx_,by)=p0,p1
    if lod:return
    L=math.dist(p0,p1);ux,uy=(bx_-ax)/L,(by-ay)/L;nx,ny=-uy*.03,ux*.03;n=int(L/.2)
    for i in range(n):
        s0,s1=i*L/n+.008,(i+1)*L/n-.008;col=shade(c,.93+.12*hsh(i,ax,ay))
        a=(ax+ux*s0,ay+uy*s0);b=(ax+ux*s1,ay+uy*s1)
        m.poly([(a[0]-nx,a[1]-ny,z0+.06),(b[0]-nx,b[1]-ny,z0+.06),(b[0]-nx,b[1]-ny,z1),(a[0]-nx,a[1]-ny,z1)],'wood',col)
        m.poly([(b[0]+nx,b[1]+ny,z0+.06),(a[0]+nx,a[1]+ny,z0+.06),(a[0]+nx,a[1]+ny,z1),(b[0]+nx,b[1]+ny,z1)],'wood',col)
    for t in (0,.5,1):
        x,y=ax+(bx_-ax)*t,ay+(by-ay)*t;m.box(x-.055,x+.055,y-.055,y+.055,z0-.4,z1+.08,'wood',shade(c,.82),'d')

def bin_(m,x,y,z,c):
    m.box(x-.3,x+.3,y-.34,y+.34,z,z+.95,'paint',c,'d');m.box(x-.33,x+.33,y-.37,y+.37,z+.95,z+1.03,'paint',shade(c,.8),'')

# ------------------------------------------------------------ one block
def build_block(m,b,lod,P):
    A=P['angle'];sd=P['seed'];tr=P['trim'];R0=uv(b['ring'],A);g=slope(R0,P['G']);Z=zones_of(P)
    W_=Polygon(square(R0)).buffer(0)
    for k in P.get('recess',()):W_=W_.difference(box(*k))
    W_=S.geometry.polygon.orient(max(parts(W_),key=lambda p:p.area).buffer(-.15,join_style=2).simplify(.05));C=list(W_.exterior.coords)[:-1]
    E_=W_.buffer(.36,join_style=2)
    left=E_;tiles=[]
    for u0,u1,v0,v1,G in Z:
        r=box(max(u0,-60),max(v0,-60),min(u1,60),min(v1,60));p=left.intersection(r);left=left.difference(r)
        for a in parts(p):tiles.append((S.geometry.polygon.orient(a.simplify(.02)),G))
    def zone(u,v):
        for u0,u1,v0,v1,G in Z:
            if u0<=u<u1 and v0<=v<v1:return G
        return Z[-1][4]
    # ---- roofs, eaves, and the walls at the steps between sections
    rimline=E_.exterior
    for t,G in tiles:
        F=crown(t,G)
        d=t.difference(S.union_all([g_ for *_,g_ in F]).buffer(.002))
        for h in getattr(d,'geoms',[d]):                        # crown() loses thin corners (parts() would skip them too)
            if h.area<=.002:continue
            p=min((f[1] for f in F),key=lambda p:max(abs(p[0]*u+p[1]*v+p[2]-height(G,u,v)) for u,v in h.exterior.coords))  # the slope it belongs to
            m.poly([(u,v,p[0]*u+p[1]*v+p[2]) for u,v in list(S.geometry.polygon.orient(h).exterior.coords)[:-1]],'roof_asphalt',P['shingle'])
        for _,p,g_ in F:                                        # not pitched(): it drops slivers under 14 cm, as at a ridge beside a cut
            C_=list(S.geometry.polygon.orient(g_).exterior.coords)[:-1]
            m.poly([(u,v,p[0]*u+p[1]*v+p[2]) for u,v in C_],'roof_membrane' if abs(p[0])+abs(p[1])<1e-9 else 'roof_asphalt',P['shingle'])
        zf=lambda u,v,G=G:height(G,u,v);E=list(t.exterior.coords)[:-1]
        for p0,p1 in zip(E,E[1:]+E[:1]):
            L=math.dist(p0,p1)
            if L<.03:continue
            mid=Point((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
            if rimline.distance(mid)<.05 or not E_.contains(Point(mid.x+uy*.07,mid.y-ux*.07)):                       # fascia, soffit and gutter
                T=line(zf,p0,p1)
                def fn(f,L):
                    for (a,za),(c,zc) in zip(T,T[1:]):
                        f.poly([(a,0,za-.2),(c,0,zc-.2),(c,0,zc),(a,0,za)],'paint',tr)
                        if lod:continue
                        f.poly([(a,.37,za-.2),(c,.37,zc-.2),(c,0,zc-.2),(a,0,za-.2)],'paint',shade(tr,.93))
                face(m,p0,p1,fn)
                continue
            n=max(1,int(L/(.6 if lod else .2)));seg=[]
            for i in range(n+1):
                s=L*i/n;u,v=p0[0]+ux*s,p0[1]+uy*s
                hi_=zf(u,v);H=zone(u+uy*.05,v-ux*.05);seg.append((s,u,v,hi_,height(H,u,v)))     # this tile is left of the edge
            for (s0,u0_,v0_,a0,b0),(s1,u1_,v1_,a1,b1) in zip(seg,seg[1:]):
                if a0-b0<.03 and a1-b1<.03:continue
                l0,l1=min(a0,b0),min(a1,b1)
                Q=[(u0_,v0_,l0),(u1_,v1_,l1),(u1_,v1_,a1),(u0_,v0_,a0)]
                if a0-l0<.01:Q=[Q[0],Q[1],Q[2]]
                elif a1-l1<.01:Q=[Q[0],Q[1],Q[3]]
                inside=W_.buffer(.05).contains(Point((u0_+u1_)/2,(v0_+v1_)/2))
                if inside:m.poly(Q,'clapboard',P['wall'])      # beyond the walls only the rake board: an eave has no side
                if not lod:                                     # rake board under the higher roof's edge
                    nx,ny=uy*.012,-ux*.012
                    m.poly([(u0_+nx,v0_+ny,max(a0-.2,l0)),(u1_+nx,v1_+ny,max(a1-.2,l1)),(u1_+nx,v1_+ny,a1),(u0_+nx,v0_+ny,a0)],'paint',tr)
    # ---- walls
    F=P['floors'];front=P['front'];layers_c=P['wall'];ch=W_.buffer(.1)
    def near(p):return Point(p).buffer(.2).difference(W_).area/(.04*math.pi)>.6
    edges=[]
    for i in range(len(C)):
        p0,p1=C[i],C[(i+1)%len(C)];L=math.dist(p0,p1);cuts=[0.,L]
        if abs(p1[0]-p0[0])>.1:
            for u0,u1,v0,v1,_ in Z:
                for x in (u0,u1):
                    s=(x-p0[0])/(p1[0]-p0[0])*L
                    if .05<s<L-.05 and v0<=p0[1]<v1:cuts.append(s)
        cuts=sorted(set(round(c,3) for c in cuts))
        for a,c in zip(cuts,cuts[1:]):
            q0=(p0[0]+(p1[0]-p0[0])*a/L,p0[1]+(p1[1]-p0[1])*a/L);q1=(p0[0]+(p1[0]-p0[0])*c/L,p0[1]+(p1[1]-p0[1])*c/L)
            edges.append((q0,q1))
    for i,(p0,p1) in enumerate(edges):
        L=math.dist(p0,p1)
        if L<.04:continue
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;s=side(p0,p1);mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
        G=zone(mid[0]-uy*.05,mid[1]+ux*.05);zf=lambda u,v,G=G:height(G,u,v);ga=along(g,p0,p1)
        T=[(x,z-.03) for x,z in line(zf,p0,p1)];tp=min(z for _,z in T);zmax=max(z for _,z in T)
        rh=lambda x:next((za+(zc-za)*(x-a)/(c-a) for (a,za),(c,zc) in zip(T,T[1:]) if a-1e-6<=x<=c+1e-6),tp)
        under=lambda a,c:min([rh(a),rh(c)]+[z for x,z in T if a<x<c])
        gmin=min(ga(L*k/6) for k in range(7));foot=gmin-.45
        ops=[];taken=[];gw=[];doors=[]
        X=lambda u:(u-p0[0])/ux if abs(ux)>.5 else 0
        def add(x,w,z0,h,kind='win',**k):
            if x-w/2<.14 or x+w/2>L-.14 or z0<ga(x)+(.12 if kind=='win' else -.3):return None
            if z0+h>under(x-w/2-.1,x+w/2+.1)-.16:return None
            if any(x-w/2<t1 and x+w/2>t0 and z0<t3 and z0+h>t2 for t0,t1,t2,t3 in taken):return None
            if kind=='win' and z0+h>tp-.02:                      # reaches above the eave line: boards() cannot cut it there
                gw.append((x,z0,w,h));taken.append((x-w/2-.1,x+w/2+.1,z0-.05,z0+h+.05));return True
            o=O(x,w,z0,z0+h,kind,**k);ops.append(o);taken.append((x-w/2-.1,x+w/2+.1,z0-.05,z0+h+.05));return o
        if s==front:
            for j,u in enumerate(P['doors']):
                x=X(u)
                if .9<x<L-.9:
                    o=add(x,1.02,F[0],2.12,'door',color=P['doorc'][j%len(P['doorc'])],gl=(.66,.9))
                    if o:
                        add(x+1.0,.42,F[0]+.9,1.15,'hall',n=1,id=j);doors.append((x,o,j));taken.append((x-1.0,x+1.35,F[0]-1,F[0]+2.85))
        if s==P['rear']:
            for j,u in enumerate(P['sliders']):
                x=X(u)
                if 1.1<x<L-1.1:add(x,1.85,F[0]+.02,2.05,'slide',n=2,id=j*7)
        # window columns
        if L>2.2:
            n=max(1,round((L-.5)/P.get('bay',3.15)))
            for k in range(n):
                x=(k+.5)*L/n+(hsh(k,i,7.)-.5)*.14
                big=(k+i)%3!=1 and L/n>2.4
                for j,z in enumerate(F):
                    w,h=(1.55,1.22) if big else (.92,1.22)
                    if s in 'EW' and k%2:w,h=.92,1.02
                    o=add(x,w,z+.92,h,'win',n=2 if w>1.2 else 1,id=i*9+k*2+j)
                    if o is None:
                        o=add(x,.92,z+.92,1.02,'win',n=1,id=i*9+k*2+j)
                if P['kind']=='n' and k%2==0:add(x,.95,max(ga(x-.5),ga(x+.5))+.2,.45,'hall',n=2,id=k)
        # windows and louvres in the gables
        pk=[t for t in T if .7<t[0]<L-.7 and t[1]>rh(t[0]-.6)+.15 and t[1]>rh(t[0]+.6)+.15]
        for x,z in pk[:1]:
            zs=F[1]+.92
            if z-tp>1.6 and zs>tp-.4:
                for dx in (-.95,.95):
                    xx=x+dx;w=.9;z0=max(zs,tp-.1);h=min(1.15,under(xx-w/2-.1,xx+w/2+.1)-.3-z0)
                    if h>.6 and .2<xx-w/2 and xx+w/2<L-.2 and not any(xx-w/2<t1 and xx+w/2>t0 and z0<t3 and z0+h>t2 for t0,t1,t2,t3 in taken):gw.append((xx,z0,w,h))
            if z-tp>1.3:gw.append((x,z-.85,None,None))
        foot_top=min(gmin+.45,F[0]-.02)
        layers=[(foot_top,'#8f8b83','concrete'),(99,layers_c,'clapboard')]
        def fn(f,L):
            boards(f,L,foot,T,layers,ops,lod,P,(P['gable'],'clapboard') if zmax>tp+.5 else (layers_c,'clapboard'))
            for x,z0,w,h in gw:
                if w:gwin(f,x,z0,w,h,P,lod)
                elif not lod and not any(o['x0']-.4<x<o['x1']+.4 and z0-.1<o['z1']+.2 for o in ops):louvre(f,x,z0,P)
            if lod:return
            for a,c,on in ((0,.12,near(p0)),(L-.12,L,near(p1))):
                if on:q(f,a,c,foot_top,rh(a+.06)-.01,.017,tr,'paint')
            for o in ops:
                x,w=(o['x0']+o['x1'])/2,o['x1']-o['x0']
                if o['kind']=='win':
                    bx(f,o['x0']-.11,o['x1']+.11,0,.07,o['z0']-.1,o['z0']-.035,tr,'paint','b')
                    if w<1.2 and o['z0']>ga(x)+1.2 and hsh(o['x0'],o['z0'],sd+3)<P['ac']:
                        bx(f,x-.3,x+.3,0,.33,o['z0']+.02,o['z0']+.38,'#cfcec6','metal_panel','b');q(f,x-.24,x+.24,o['z0']+.07,o['z0']+.33,.335,'#77797a','metal')
                        q(f,x-.2,x-.14,o['z0']-.55,o['z0']-.12,.012,shade(layers_c,.86),'paint')      # the streak it leaves
            for x,o,j in doors:
                z=F[0];gz=ga(x)
                bx(f,x-.85,x+1.3,0,1.25,gz-.5,z-.015,CONC,'concrete','bd')
                if z-gz>.2:stair(f,x+.15,1.6,z-.015,gz-.03,1.25,True,CONC)
                # gabled canopy on two brackets
                t=z+2.95;e=z+2.5;h=1.12;d=P.get('hood',1.15)
                for a,c,za,zc in ((-h,0,e,t),(0,h,t,e)):
                    f.poly([(x+a,-d,za),(x+c,-d,zc),(x+c,0,zc),(x+a,0,za)],'roof_asphalt',P['shingle'])
                    f.poly([(x+a,0,za-.12),(x+c,0,zc-.12),(x+c,-d,zc-.12),(x+a,-d,za-.12)],'paint',shade(tr,.9))
                    f.poly([(x+a,-d,za-.12),(x+c,-d,zc-.12),(x+c,-d,zc),(x+a,-d,za)],'paint',tr)
                for sg in (-1,1):
                    ed=[(x+sg*h,-d,e-.12),(x+sg*h,0,e-.12),(x+sg*h,0,e),(x+sg*h,-d,e)];f.poly(ed if sg>0 else ed[::-1],'paint',tr)
                    bx(f,x+sg*(h-.14)-.04,x+sg*(h-.14)+.04,0,.09,e-.95,e-.12,tr,'paint','b');f.tube((x+sg*(h-.14),-.07,e-.85),(x+sg*(h-.14),-d+.2,e-.15),.035,n=4,slot='paint',color=tr,caps=False)
                f.poly([(x-h,-d+.02,e-.12),(x+h,-d+.02,e-.12),(x,-d+.02,t-.12)],'clapboard',P['gable'])      # up to the soffit: no slit for the sun
                bx(f,x-.82,x-.66,0,.12,z+1.62,z+1.9,'#34373a','metal','b');q(f,x-.79,x-.69,z+1.66,z+1.86,.125,'#e8dcae','lit_glass')   # wall lamp
                for k in range(2):bx(f,x-1.45+k*.3,x-1.2+k*.3,0,.1,z+1.0,z+1.4,'#5b5e60','metal','b')                                   # mail boxes
                bx(f,x-.62,x-.5,0,.02,z+1.15,z+1.3,'#d5d5cf','paint','b')
            # downspouts, meters, taps, vents
            if L>5:
                for a in ([.3] if hsh(i,sd)<.6 else [L-.3]):
                    bx(f,a-.045,a+.045,.02,.1,ga(a)+.12,rh(a)-.18,shade(tr,.92),'metal','b');bx(f,a-.05,a+.05,.02,.45,ga(a)+.04,ga(a)+.13,shade(tr,.85),'metal')
            if s in 'EW' and L>6:
                x=L*P.get('meterx',.2);meters(f,x,ga(x)+.95,4)
            if L>4:
                x=L*(.25+.5*hsh(i,sd+1));bx(f,x,x+.1,0,.12,ga(x)+.45,ga(x)+.55,'#9a8a5a','metal','b')
                for k in range(int(L/6)):
                    x=(k+.5)*L/int(L/6)+1.3
                    if x<L-.4 and not any(o['x0']-.3<x<o['x1']+.3 and o['z0']<F[0]+.7 for o in ops):bx(f,x-.11,x+.11,0,.07,F[0]+.3,F[0]+.52,'#b8b8b2','metal','b')
            for k in range(int(L*P['patch']/3.)+(1 if hsh(i,sd+9)<P['patch'] else 0)):   # boards replaced, a shade off
                x=.3+(L-1.9)*hsh(k,i,sd+6);z=foot_top+.3+1.9*hsh(i,k,sd+8);w=.6+hsh(k,i,sd)
                if x+w<L-.3 and z+.3<tp-.2 and not any(o['x0']-.2<x+w and o['x1']+.2>x and o['z0']-.2<z+.3 and o['z1']+.3>z for o in ops):q(f,x,x+w,z,z+.3,.008,shade(layers_c,1.09 if k%2 else .91),'clapboard')
        face(m,p0,p1,fn)
    # ---- roof things
    if not lod:
        for u,v,kind in P['vents']:
            z=height(zone(u,v),u,v)
            if kind:m.tube((u,v,z-.08),(u,v,z+.45),.055,n=6,slot='metal',color='#4b4e50')
            else:m.box(u-.2,u+.2,v-.18,v+.18,z-.14,z+.14,'metal','#4f5254','d')
    deckz=F[0]-.08
    # ---- decks and their steps, from the record
    St=[uv(q_,A) for q_ in P.get('stairs',())]
    for D in P.get('decks',()):
        d=uv(D,A);u0,u1=min(c[0] for c in d),max(c[0] for c in d);z=deckz;wallv=C_at(W_,(u0+u1)/2,'S');vo=wallv-max(1.0,wallv-min(c[1] for c in d))
        m.box(u0,u1,vo,wallv,z-.2,z,'wood',P['deck'],'')
        for x in (u0+.08,(u0+u1)/2,u1-.08):m.box(x-.06,x+.06,vo+.02,vo+.14,g(x,vo)-.3,z-.2,'wood',shade(P['deck'],.8),'du')
        mine=[(min(c[0] for c in q_),max(c[0] for c in q_),min(c[1] for c in q_)) for q_ in St if u0-.5<sum(c[0] for c in q_)/len(q_)<u1+.5]
        x=u0
        for a,c,_ in sorted(mine)+[(u1,u1,0)]:
            if a-x>.3:railing(m,(x,vo+.04),(min(a,u1),vo+.04),z,lod,P['rail'],step=.3,back=False)
            x=max(x,c)
        for p0_,p1_ in (((u0+.04,wallv),(u0+.04,vo)),((u1-.04,vo),(u1-.04,wallv))):railing(m,p0_,p1_,z,lod,P['rail'],step=.3,back=False)
        if not lod:
            for a,c,ve in mine:
                ve=min(ve,vo-.9);gz=g((a+c)/2,ve);n=max(1,math.ceil((z-gz)/.18));h=(z-gz)/n;t=(vo-ve)/n
                for k in range(n):m.box(a+.05,c-.05,vo-(k+1)*t,vo-k*t,gz-.3,z-(k+.5)*h,'wood',shade(P['deck'],.92 if k%2 else 1.),'d')
                for x in (a+.09,c-.09):m.tube((x,vo,z+.9),(x,ve,gz+.9),.03,n=4,slot='wood',color=P['rail']);m.tube((x,ve+.05,gz-.1),(x,ve+.05,gz+.9),.035,n=4,slot='wood',color=P['rail'],caps=False)
    # ---- patios with screens (the lower form)
    for u0,u1 in P.get('patios',()):
        wallv=C_at(W_,(u0+u1)/2,P['rear']);sg=-1 if P['rear']=='S' else 1;y=wallv+sg*2.3
        if not lod:
            a,c=sorted((wallv,y));gz=max(g(u0,y),g(u1,y),g((u0+u1)/2,y));m.box(u0+.1,u1-.1,a,c,gz-.4,gz+.05,'concrete',CONC,'d')
            fence(m,(u0,wallv+sg*.05),(u0,wallv+sg*2.2),g(u0,y),g(u0,y)+1.75,P['fence'],lod)
    for u,v,kind,c in P['things']:
        if lod:break
        z=g(u,v)
        if kind=='bin':bin_(m,u,v,z-.02,c)
        elif kind=='bike':bike(m,u,v,z-.02,.1,c)
        elif kind=='ac':condenser(m,u,v,z,.36)
        elif kind=='chair':chair(m,u,v,deckz if P.get('decks') else z+.05,(math.pi if v<0 else 0)+.3,c)
        elif kind=='grill':grill(m,u,v,deckz if P.get('decks') else z+.05)
        elif kind=='pot':pot(m,u,v,z,int(u*7)%3)
        elif kind=='bench':
            for dz,dy in ((.45,0),(.75,.24)):m.box(u-.8,u+.8,v-.2+dy,v-.14+dy if dy else v+.24,z+dz,z+dz+(.2 if dy else .06),'wood',c,'')
            for x in (u-.65,u+.65):m.box(x-.05,x+.05,v-.18,v+.22,z-.1,z+.45,'metal','#2f3233','du')
        elif kind=='shrub':
            r=.42+.16*hsh(u,v);m.lathe([(r*.6,z-.1),(r,z+r*.6),(r*.75,z+r*1.15),(0,z+r*1.4)],n=7,center=(u,v),slot='wood',color=c)

def C_at(W_,u,s):
    """v of the outermost wall on side s at position u."""
    ln=S.geometry.LineString([(u,-60),(u,60)]).intersection(W_)
    b=ln.bounds
    return b[1] if s=='S' else b[3]

def flats(P):
    f=lambda m,b,lod,pieces:build_block(m,b,lod,P);f.angle=P['angle'];return turned(f)

BASE=dict(wall='#9b9484',gable='#9b9484',trim='#dcd9cf',shingle='#696c6c',rail='#d9d6cc',deck='#8a7b66',fence='#8c7a61')
