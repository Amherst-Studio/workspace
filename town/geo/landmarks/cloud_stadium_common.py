"""Shared by the cloud_stadium_*.py buildings (not a landmark itself). Two parts:
 - ground() for scan/ground-stadium.txt; walls, roofs and wall details come from the earlier common files (imported, not changed);
 - Stand: one curved grandstand, drawn straight and then bent onto the arc that was fitted to the laser scan.
Stand frame: r metres behind the arc (field side negative), a metres along the arc (+ to the north), z up."""
import os,sys,re,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *
from mesh import Mesh

NAME,IDS='cloud_stadium_common',[]
CON='#a19d93';CON2='#8f8b82';CON3='#7b7871';SOF='#6f6d68';JNT='#6b6862';SEATS='#c3c7c8';RAIL='#8b9093';STEEL='#9a9e9f'

def ground(id_,ring,seat):
    """Ground beside the walls, straight from scan/ground-stadium.txt. seat: how far the model is raised, as in SEAT."""
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-stadium.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):[float(x)+up for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},seat)

class Stand:
    """side: +1 if the field lies to the west of the stand, -1 if it lies to the east. R, u0, v0: the arc. A: frame angle.
    walk: height of the front walkway; first: r of the first riser; pitch: depth of a row; levels: height of every row
    (as scanned, that is about the seat boards); aisles: places along the arc; ends: inner faces of the two end walls."""
    LEN=407.
    def __init__(s,lod,A,side,R,u0,v0,walk,first,pitch,levels,aisles,ends,front,back):
        s.m=Mesh();s.lod=lod;s.A=A;s.side=side;s.R=R;s.u0=u0;s.v0=v0;s.walk=walk;s.ris=[first+pitch*k for k in range(len(levels))];s.pitch=pitch
        s.lev=[walk]+[z-.12 for z in levels[:-1]]+[levels[-1]];s.top=levels[-1];s.seat=levels[:-1];s.aisles=sorted(aisles);s.ends=ends;s.front=front;s.back=back
        s.cuts=s.aisles if lod==0 else s.aisles[1::3]
    # ---- drawing in the stand frame
    def y(s,a):return s.side*a
    def sweep(s,P,a0,a1,color,slot='concrete',caps='',split=True,close=True):
        """Section P [(r,z)] carried along the arc. Its outside is on the left hand when walking along P. caps: 's','n' or both.
        color: one colour, or one per edge (None leaves that edge out)."""
        n=len(P);c=color if isinstance(color,(list,tuple)) else [color]*n
        X=[a0]+[x for x in s.cuts if a0+.05<x<a1-.05 and split]+[a1]
        for p,q in zip(X,X[1:]):
            y0,y1=sorted((s.y(p),s.y(q)))
            for i in range(n if close else n-1):
                if c[i] is None:continue
                (r0,z0),(r1,z1)=P[i],P[(i+1)%n];s.m.poly([(r0,y0,z0),(r1,y0,z1),(r1,y1,z1),(r0,y1,z0)],slot,c[i])
        for k,a in(('s',a0),('n',a1)):
            if k in caps:
                y=s.y(a);up=(k=='n')==(s.side>0);s.m.poly([(r,y,z) for r,z in (P if up else P[::-1])],slot,next(x for x in c if x))
    def box(s,r0,r1,a0,a1,z0,z1,color,slot='concrete',skip='',split=True):
        """skip: any of 'f b d u s n' (field side, back, down, up, south, north)."""
        k=['f','u','b','d'];s.sweep([(r0,z0),(r0,z1),(r1,z1),(r1,z0)],a0,a1,[None if x in skip else color for x in k],slot,''.join(x for x in 'sn' if x not in skip),split)
    def post(s,r,a,z0,z1,w=.05,color=RAIL,slot='metal'):s.box(r-w/2,r+w/2,a-w/2,a+w/2,z0,z1,color,slot,'d',False)
    def face(s,r,out,a0,a1,z0,z1,color,slot='concrete',split=False):
        """Upright panel; out: -1 looks to the field, +1 looks to the back."""
        s.sweep([(r,z0),(r,z1)] if out<0 else [(r,z1),(r,z0)],a0,a1,color,slot,split=split,close=False)
    def side_face(s,a,out,Q,color,slot='concrete'):
        """Upright panel across the stand; Q [(r,z)] counter-clockwise or clockwise; out: -1 looks south, +1 north."""
        A=sum(Q[i][0]*Q[(i+1)%len(Q)][1]-Q[(i+1)%len(Q)][0]*Q[i][1] for i in range(len(Q)));want=-1 if (out>0)==(s.side>0) else 1
        if A*want<0:Q=Q[::-1]
        s.m.poly([(r,s.y(a),z) for r,z in Q],slot,color)
    def bar(s,p,q,w=.05,color=RAIL,slot='metal'):
        """Square pipe between two points (r,a,z)."""
        a,b=(np.array((x[0],s.y(x[1]),x[2]),float) for x in(p,q));s.m.tube(a,b,w/2**.5,n=4,slot=slot,color=color)
    def on(s,r,x,a0,a1):
        """r of a wall that runs straight between the cuts (or its own ends a0, a1), at x."""
        X=[a0]+[c for c in s.cuts if a0+.05<c<a1-.05]+[a1];p,q=next((e for e in zip(X,X[1:]) if e[0]<=x<=e[1]),(a0,a1))
        return (s.R+r)*math.cos((q-p)/2/s.LEN)/math.cos((x-(p+q)/2)/s.LEN)-s.R
    # ---- parts
    def seating(s,no=None):
        """Rows, seat boards, aisle steps and the underside. no(a,k): True where row k has no boards at a."""
        a0,a1=s.ends;near=s.lod==0;Z=s.lev;P=[(s.front,s.walk)]
        for k,r in enumerate(s.ris):P+=[(r,Z[k]),(r,Z[k+1])]
        P.append((s.back,s.top));s.sweep(P,a0,a1,[CON if i%2==0 else CON2 for i in range(len(P)-1)]+[None],close=False)
        # underside, seen from the open space below
        t=.16
        if near:
            Q=[(s.back,s.top-t-.1)]
            for k in range(len(s.ris)-1,-1,-1):Q+=[(s.ris[k]+t,Z[k+1]-t if k<len(s.ris)-1 else s.top-t-.1),(s.ris[k]+t,Z[k]-t)]
            Q.append((s.front,s.walk-t));s.sweep(Q,a0,a1,SOF,close=False)
        else:
            K=[0,10,20,len(s.ris)-1];Q=[(s.back,s.top-.3)]+[(s.ris[k]+.3,Z[k]-.25) for k in K[::-1]]+[(s.front,s.walk-.25)];s.sweep(Q,a0,a1,SOF,close=False)
        # seat boards: one strip per row between two aisles
        w=.62;E=[a0+.03]+[x for a in s.aisles for x in(a-w-.03,a+w+.03)]+[a1-.03]
        for k,z in enumerate(s.seat):
            r=s.ris[k]
            if near:
                for p,q in zip(E[::2],E[1::2]):
                    if no and no((p+q)/2,k):continue
                    s.sweep([(r-.03,z-.02),(r-.03,z+.03),(r+.26,z+.03),(r+.26,z-.02)],p,q,[SEATS,SEATS,shade(SEATS,.8),shade(SEATS,.6)],'paint','sn',False)
            else:
                X=[a0]+s.cuts+[a1]
                for p,q in zip(X,X[1:]):
                    if not(no and no((p+q)/2,k)):s.sweep([(r-.02,z-.1),(r-.02,z+.03),(r+.26,z+.03)],p,q,SEATS,'paint',split=False,close=False)
        if not near:                                    # aisles as plain strips laid over the rows
            K=[0,9,19,len(s.seat)-1]
            for a in s.aisles:
                J=[k for k in K if not(no and no(a,k))]
                for p,q in zip(J,J[1:]):s.sweep([(s.on(s.ris[p],a,a0,a1),s.seat[p]+.1),(s.on(s.ris[q],a,a0,a1)+.2,s.seat[q]+.1)],a-w,a+w,shade(CON,.95),split=False,close=False)
        if near:                                        # a half step in front of every riser in the aisles
            for a in s.aisles:
                for k in range(len(s.seat)):
                    if no and no(a,k):continue
                    r=s.ris[k];h=(Z[k]+Z[k+1])/2;s.box(r-.34,r,a-w,a+w,Z[k],h,shade(CON,1.06),skip='bd',split=False)
                    s.sweep([(r-.345,h+.004),(r-.28,h+.004)],a-w+.02,a+w-.02,'#c0b98f','paint',split=False,close=False)
    def frame(s,a,cols,g,w=.5,depth=.95,z_low=None):
        """Raker beam with columns under it. cols: r of the columns."""
        K=[0,7,14,21,len(s.ris)-1] if s.lod==0 else [0,14,len(s.ris)-1];T=[(s.front+.5,s.walk-.17),(s.ris[0]-.3,s.walk-.17)]+[(s.ris[k]+.1,s.lev[k]-.1) for k in K[1:]]+[(s.back-.35,s.top-.3)]
        D=[.45,.75]+[depth]*(len(K)-1)+[.7];low=[(r,z-d) for (r,z),d in zip(T,D)]
        for (p,q),(e,f) in zip(zip(T,T[1:]),zip(low,low[1:])):
            s.side_face(a-w/2,-1,[p,q,f,e],CON2);s.side_face(a+w/2,1,[p,q,f,e],CON2)
        s.sweep([low[i] for i in range(len(low)-1,-1,-1)],a-w/2,a+w/2,SOF,split=False,close=False)
        s.face(T[0][0],-1,a-w/2,a+w/2,low[0][1],T[0][1],CON2);s.face(T[-1][0],1,a-w/2,a+w/2,low[-1][1],T[-1][1],CON2)
        for r in cols:
            z=float(np.interp(r,[p[0] for p in low],[p[1] for p in low]))+.12;d=.42 if r<0 else .55
            s.box(r-d,r+d,a-w/2+.03,a+w/2-.03,-1.2,z,CON2,skip='du',split=False)
            if s.lod==0:s.box(r-d-.2,r+d+.2,a-w/2-.17,a+w/2+.17,-1.2,g(r,a)+.16,CON3,skip='d',split=False)
    def wing(s,out,face,t,top,z0,gaps=(),step=2.45):
        """End wall across the stand. out: -1 south end, +1 north end. face: its inner side; t: thickness. top: [(r,z)] of the upper
        edge. gaps: (r0,r1,z0,z1) openings, z1 None = open to the sky."""
        r0,r1=top[0][0],top[-1][0];H=lambda r:float(np.interp(r,[p[0] for p in top],[p[1] for p in top]));X=sorted({p[0] for p in top}|{x for g in gaps for x in g[:2]})
        i,o=(face,face+t) if out>0 else (face,face-t);a0,a1=min(i,o),max(i,o)
        for p,q in zip(X,X[1:]):
            c=(p+q)/2;g=next((g for g in gaps if g[0]<c<g[1]),None);S=[((z0,z0),(H(p),H(q)))] if not g else [((z0,z0),(g[2],g[2]))]*(g[2]>z0)+([((g[3],g[3]),(H(p),H(q)))] if g[3] else [])
            for (b0,b1),(t0,t1) in S:
                Q=[(p,b0),(q,b1),(q,t1),(p,t0)];s.side_face(a0,-1,Q,CON);s.side_face(a1,1,Q,CON)
                if (t0,t1)==(H(p),H(q)):s.sweep([(p,t0),(q,t1)],a0,a1,shade(CON,1.08),split=False,close=False)
            if g:
                if g[2]>z0:s.sweep([(p,g[2]),(q,g[2])],a0,a1,CON,split=False,close=False)
                if g[3]:s.sweep([(q,g[3]),(p,g[3])],a0,a1,SOF,split=False,close=False)
                lo=max(g[2],z0);
                if p<=g[0]+1e-6:s.face(p,1,a0,a1,lo,g[3] or H(p),CON2)
                if q>=g[1]-1e-6:s.face(q,-1,a0,a1,lo,g[3] or H(q),CON2)
        s.face(r0,-1,a0,a1,z0,H(r0),CON);s.face(r1,1,a0,a1,z0,H(r1),CON)
        n=int((r1-r0)/step) if s.lod==0 else 0
        for k in range(1,n):                             # joints of the wall panels
            r=r0+(r1-r0)*k/n
            if any(g[0]-.1<r<g[1]+.1 for g in gaps):continue
            for a,d in((a0-.006,-1),(a1+.006,1)):
                low=z0+.9
                if d!=out and r>s.front:low=float(np.interp(r,s.ris,s.lev[1:]))+.3 if r>s.ris[0] else s.walk+.05
                if H(r)-low>.3:s.side_face(a,d,[(r-.02,low),(r+.02,low),(r+.02,H(r)-.02),(r-.02,H(r)-.02)],JNT)
    def wing_dress(s,out,face,t,top,g,gaps=(),door=None,lamps=(),levels=(3.45,6.6,9.75),pipe=None):
        """Outer side of an end wall: level joints, one steel door, lamps and a rain pipe."""
        if s.lod:return
        a=face+out*t;R=[p[0] for p in top];Z=[p[1] for p in top]
        for z in levels:
            r0=float(np.interp(z+.25,Z,R));r1=R[-1]
            if r1-r0>1:
                x=r0
                for p,q in sorted((h[0],h[1]) for h in gaps if h[2]<z and (h[3] is None or h[3]>z))+[(r1,r1)]:
                    if p-x>.1:s.side_face(a+out*.0065,out,[(x,z-.02),(p,z-.02),(p,z+.02),(x,z+.02)],JNT)
                    x=max(x,q)
        def b(r0,r1,d,z0,z1,c,sl):s.box(r0,r1,min(a-out*.05,a+out*d),max(a-out*.05,a+out*d),z0,z1,c,sl,'s' if out>0 else 'n',split=False)
        if door is not None:
            G=g(door,a);b(door-.6,door+.6,.05,G-.3,G+2.25,'#4c5051','metal');s.side_face(a+out*.056,out,[(door-.5,G+.02),(door+.5,G+.02),(door+.5,G+2.15),(door-.5,G+2.15)],'#5d6b70','metal');s.side_face(a+out*.062,out,[(door+.34,G+1),(door+.39,G+1),(door+.39,G+1.13),(door+.34,G+1.13)],'#b8b8b0','metal')
        for r,z in lamps:b(r-.2,r+.2,.22,z,z+.26,'#4b4f50','metal');s.side_face(a+out*.226,out,[(r-.15,z+.03),(r+.15,z+.03),(r+.15,z+.13),(r-.15,z+.13)],'#e2dcc0','lit_glass')
        if pipe is not None:b(pipe-.07,pipe+.07,.16,g(pipe,a)-.2,float(np.interp(pipe,R,Z))-.5,'#7f8486','metal')
    def parapet(s,r0,r1,z0,z1,opens,cap=None,ends=None,joint=3.5,low_in=None):
        """Solid rail along the arc with openings (a0,a1). z0: its foot, low_in: where the stand floor meets its inner side."""
        a0,a1=ends or s.ends;t=a0
        for p,q in sorted(opens)+[(a1,a1)]:
            if p-t>.1:
                s.sweep([(r0,z0),(r0,z1),(r1,z1),(r1,z0)],t,p,[CON,shade(CON,1.08),CON,SOF],caps='sn')
                if s.lod==0:
                    n=max(1,round((p-t)/joint))
                    for k in range(1,n):
                        x=t+(p-t)*k/n;s.face(s.on(r0,x,t,p)-.006,-1,x-.02,x+.02,z0+.02,z1-.02,JNT);s.face(s.on(r1,x,t,p)+.006,1,x-.02,x+.02,(low_in or z0)+.03,z1-.02,JNT)
                    if cap:s.box((r0+r1)/2-.03,(r0+r1)/2+.03,t+.1,p-.1,z1+.061,z1+.12,RAIL,'metal')
                    if cap:
                        for k in range(max(2,round((p-t)/2.4))+1):x=t+.2+(p-t-.4)*k/max(2,round((p-t)/2.4));s.post(s.on((r0+r1)/2,x,t,p),x,z1,z1+.07,.05)
            t=q
    def stair(s,a,r0,r1,z0,z1,w=2.3,color=CON,rails=True,up=1.0):
        """Straight flight from (r0,z0) to (r1,z1), r1 at the stand. Open below, side beams, rails on both sides."""
        a0,a1=a-w/2,a+w/2
        if s.lod:
            s.sweep([(r0,z0-.5),(r0,z0),(r1,z1),(r1,z1-.45)],a0,a1,[color,color,None,SOF],caps='sn',split=False);return
        n=round((z1-z0)/.17);h=(z1-z0)/n;d=(r1-r0)/n;P=[]
        for k in range(n):P+=[(r0+d*k,z0+h*k),(r0+d*k,z0+h*(k+1))]
        P.append((r1,z1));s.sweep(P,a0+.14,a1-.14,[CON2 if i%2==0 else color for i in range(len(P)-1)]+[None],split=False,close=False)
        s.sweep([(r1,z1-.42),(r0+.5,z0-.12)],a0+.14,a1-.14,SOF,split=False,close=False)
        for x in(a0,a1-.14):s.sweep([(r0-.05,z0-.6),(r0-.05,z0+.24),(r1,z1+.12),(r1,z1-.45),(r0+.6,z0-.6)],x,x+.14,[CON2,CON,None,SOF,None],caps='sn',split=False)
        if rails:
            for x in(a0+.07,a1-.07):
                f=lambda r:z0+(z1-z0)*(r-r0)/(r1-r0)+.12
                s.bar((r0,x,f(r0)+up),(r1,x,f(r1)+up),.06);s.bar((r0,x,f(r0)+up*.52),(r1,x,f(r1)+up*.52),.04)
                for k in range(5):r=r0+.02+(r1-r0-.05)*k/4;s.post(r,x,f(r)-.02,f(r)+up,.05)
            s.bar((r0+.4,a,z0+.95+(z1-z0)*.4/(r1-r0)),(r1-.2,a,z1+.9),.05)
            for r in(r0+.4,(r0+r1)/2,r1-.2):s.post(r,a,z0+(z1-z0)*(r-r0)/(r1-r0)-.1,z0+(z1-z0)*(r-r0)/(r1-r0)+.93,.05)
    def shelter(s,a0,a1,rb,zb,rf,zf,g):
        """Sloped roof over a team bench in front of the walkway."""
        t=.12;s.sweep([(rf,zf-t),(rf,zf),(rb,zb),(rb,zb-t)],a0,a1,[STEEL,'#a4a8a7',None,shade(STEEL,.7)],'metal_panel','sn')
        if s.lod:return
        n=5
        for k in range(n+1):
            x=a0+.12+(a1-a0-.24)*k/n;s.post(rf+.12,x,g(rf,x)-.4,zf-t,.09,STEEL)
        s.box(rb-.42,rb-.05,a0+.4,a1-.4,g(rb,a0)+.42,g(rb,a0)+.48,SEATS,'metal',split=False)
        for k in range(7):s.post(rb-.23,a0+.6+(a1-a0-1.2)*k/6,g(rb,a0)-.4,g(rb,a0)+.43,.08,STEEL)
        s.box(rb-.03,rb,a0+.1,a1-.1,g(rb,a0)-.4,zb-t-.03,'#75797a','metal_panel',split=False)
    def pole(s,r,a,g,top=33.,L=2.2,n_=6,tiers=3,low=None):
        """Floodlight mast: tapered steel tube, cross bars and a bank of lamps that looks at the field."""
        n=8 if s.lod==0 else 4;y=s.y(a);s.m.tube((r,y,g-1.),(r,y,top-.3),.42,.17,n=n,slot='metal',color=STEEL,caps=False)
        if s.lod==0:s.m.lathe([(.62,g-1.),(.62,g+.35),(.42,g+.4)],n=8,center=(r,y),slot='concrete',color=CON3,smooth=False)
        Z=[top-.6-1.15*k for k in range(tiers)][::-1]
        if s.lod:s.box(r-.55,r-.15,a-L,a+L,Z[0]-.3,Z[-1]+.4,'#8c9091','metal',split=False);return
        for z in Z:
            s.box(r-.3,r-.18,a-L,a+L,z-.06,z+.06,STEEL,'metal',split=False)
            for k in range(n_):
                x=a-L+.3+(2*L-.6)*k/(n_-1);s.sweep([(r-.75,z-.02),(r-.62,z+.48),(r-.3,z+.3),(r-.42,z-.12)],x-.24,x+.24,['#d9d6c6','#6d7173','#6d7173','#6d7173'],'metal','sn',False)
        if low:s.box(r-.7,r+.7,a-.8,a+.8,low,low+.12,STEEL,'metal',split=False);s.box(r-.7,r-.45,a-.6,a+.6,low+.12,low+1.5,'#6d7173','metal',split=False)
    def room(s,r0,r1,a0,a1,h,g,out=1,wall='#99948a',kind='stall'):
        """Block-built room in the open space under the rows. out: the side its openings look to."""
        z=min(g(r0,a0),g(r1,a0));s.box(r0,r1,a0,a1,z-.6,z+h,wall,'block','ud',split=False);s.box(r0-.12,r1+.12,a0-.12,a1+.12,z+h,z+h+.18,CON3,split=False)
        if s.lod:return
        w_=r1 if out>0 else r0;o=out;r=w_;G=g(r,(a0+a1)/2);L=a1-a0
        at=lambda x:(s.R+w_)*math.cos(L/2/s.LEN)/math.cos((x-(a0+a1)/2)/s.LEN)-s.R          # the wall is straight, the arc is not
        def p(x,w,b,t,c,sl,d=.03):s.face(r+o*d,o,x-w/2,x+w/2,G+b,G+t,c,sl)
        if kind=='stall':
            n=max(1,int((L-1.6)//2.9))
            for k in range(n):
                x=a0+1.6+(L-1.6)*(k+.5)/n;r=at(x);s.box(min(r-o*.05,r+o*.05),max(r-o*.05,r+o*.05),x-1.12,x+1.12,G+.98,G+2.42,'#5b5f60','metal','b' if o<0 else 'f',split=False);p(x,2.08,1.14,2.36,'#8f9496','metal',.056)
                for j in range(1,7):p(x,2.08,1.14+j*.174,1.155+j*.174,'#6f7476','metal',.062)
                s.box(min(r-o*.05,r+o*.38),max(r-o*.05,r+o*.38),x-1.2,x+1.2,G+1.0,G+1.07,STEEL,'metal','b' if o<0 else 'f',split=False)
            X=[a0+.75]
        else:X=[a0+L*.25,a0+L*.75]
        for x in X:
            r=at(x)
            s.box(min(r-o*.05,r+o*.04),max(r-o*.05,r+o*.04),x-.56,x+.56,G-.3,G+2.2,'#4c5051','metal','b' if o<0 else 'f',split=False);p(x,.98,.02,2.12,'#5d6b70','metal',.046);p(x+.36,.05,.98,1.1,'#b8b8b0','metal',.06)
            if kind!='stall':s.box(min(r-o*.05,r+o*1.3),max(r-o*.05,r+o*1.3),x+.75,x+.87,G-.3,G+2.1,wall,'block','b' if o<0 else 'f',split=False)
        r=at((a0+a1)/2);s.box(min(r-o*.05,r+o*.16),max(r-o*.05,r+o*.16),(a0+a1)/2-.6,(a0+a1)/2+.6,G+h-.35,G+h-.2,'#d8d3bd','lit_glass','b' if o<0 else 'f',split=False)
    # ---- bend and hand over
    def out(s,m):
        c,d=math.cos(math.radians(s.A)),math.sin(math.radians(s.A));V=[]
        for r,y,z in s.m.v:
            t=y/s.LEN;R=s.R+r
            u,v=(-(s.R+s.u0)+R*math.cos(t),s.v0+R*math.sin(t)) if s.side>0 else ((s.R+s.u0)-R*math.cos(t),s.v0-R*math.sin(t))
            V.append((u*c-v*d,u*d+v*c,z))
        s.m.v=V;m.add(s.m)

# ---- the other buildings of the batch: rows of openings on long walls
def row(a,b,step):
    """Even places from a to b, about step apart."""
    n=max(1,round(abs(b-a)/step));return [a+(b-a)*(i+.5)/n for i in range(n)]
def bend(P,axis='v'):
    """Planes through the points P [(place,height)] of a roof section that bulges upward (arched or gambrel roof)."""
    out=[]
    for (x0,z0),(x1,z1) in zip(P,P[1:]):
        k=(z1-z0)/(x1-x0);out.append((0,k,z0-k*x0) if axis=='v' else (k,0,z0-k*x0))
    return out
