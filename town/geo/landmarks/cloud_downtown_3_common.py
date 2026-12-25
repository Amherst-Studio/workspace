"""Shared by the cloud_downtown_3_*.py buildings (not a landmark itself). The roof and wall tools are the ones of the batches before
this one. New here: hipped and gabled dormers as a zone of their own, a plan for the windows and doors of a whole house (Plan), and
columns with a portico entablature."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME,IDS='cloud_downtown_3_common',[]

def dormer(side_,c,w,front,back,eave,ridge,H,kind='gable',over=.18):
    """One dormer: side_ is the way its window faces, c its middle along the wall, front/back the coordinates of its face and of its far
    end inside the roof. -> (zone rectangle, body)."""
    H=dict(H,thick=.16);a,b=c-w/2,c+w/2;k=(ridge-eave)/(w/2)
    lo,hi=min(front,back),max(front,back);out=1 if side_ in 'NE' else -1
    r=(a,b,lo,hi) if side_ in 'NS' else (lo,hi,a,b)
    P=[W_(a,eave,k),E_(b,eave,k)] if side_ in 'NS' else [S_(a,eave,k),N_(b,eave,k)]
    if kind=='hip':P.append(dict(N=N_,S=S_,E=E_,W=W_)[side_](front,eave,k))
    if kind=='shed':P=[dict(N=N_,S=S_,E=E_,W=W_)[side_](front,eave,(ridge-eave)/abs(back-front))]
    if kind=='flat':P=[(0,0,ridge)]
    f0,f1=(lo-over,hi) if out<0 else (lo,hi+over)
    q_=(a-over,b+over,f0,f1) if side_ in 'NS' else (f0,f1,a-over,b+over)
    return r,Body(q_,P,**H)

class Plan:
    """Windows and doors of a house. floors: {zone: [(sill, head)]}; at: {(zone, side): [coordinates along the wall]} where the even
    spacing is not wanted; doors: [(zone, side, coordinate, width, height, leaf, options)]; more: [(zone, side, coordinate, z0, z1, width, bars)]."""
    def __init__(s,g,TR,floors,at=None,doors=(),more=(),bay=2.7,w=1.0,bars=(1,1),case=None,depth=.11,sill=False,head=None,edge=.8,none=(),skip=(),low=None,shut=None):
        s.__dict__.update(locals());del s.__dict__['s'];s.at=at or {}
    def ops(s,z,nb,L,sd,p0,p1):
        n=z['name'];X=along(sd,p0);key=(n,sd);o=[];s.dx=[];s.wx=[]
        G=lambda x:max(s.g(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L) for t in (x-.7,x,x+.7))
        win=lambda x,z0,z1,w,bars:W(x,w,z0,z1,bars=bars,frame=s.TR,depth=s.depth,sill=s.sill,head=s.head,case=s.case)
        if L<1.3 or key in s.none:xs=[]
        elif key in s.at:xs=[X(t) for t in s.at[key] if s.edge-.1<X(t)<L-s.edge+.1]
        else:k=max(1,round((L-.5)/s.bay));xs=[.25+(L-.5)*(i+.5)/k for i in range(k)]
        for lv in s.floors.get(n,()):
            z0,z1=lv[:2];w=lv[2] if len(lv)>2 else s.w;br=lv[3] if len(lv)>3 else s.bars
            o+=[win(x,z0,z1,min(w,L-.6),br) for x in xs]
        s.wx=xs
        for i,(dn,ds,c,w,h,leaf,k) in enumerate(s.doors):
            if (dn,ds)!=key or not w/2+.15<X(c)<L-w/2-.15:continue
            k=dict(k);x=X(c);z0=k.pop('z0',None);z0=max(G(x)+k.pop('up',.14),-9) if z0 is None else z0;side_l=k.pop('lights',0);k.pop('note',None)
            wt=w/2+(.62 if side_l else .2);o=free(o,(x-wt,x+wt,z0-.3,z0+h+.32))
            o.append(W(x,w,z0,z0+h,door=True,frame=s.TR,leaf=leaf,bars=(0,0),depth=k.pop('depth',.16),head=s.head,case=s.case,**k));s.dx.append((x,w,z0,h))
            if side_l:o+=[win(x+t*(w/2+.36),z0+.75,z0+h-.15,.36,(0,2)) for t in (-1,1)]
        for mn,ms,c,z0,z1,w,br in s.more:
            if (mn,ms)==key and w/2+.1<X(c)<L-w/2-.1:o=free(o,(X(c)-w/2-.15,X(c)+w/2+.15,z0-.2,z1+.2));o.append(win(X(c),z0,z1,w,br))
        if s.low and nb is None and n in s.low:                          # cellar windows where the ground is low enough
            zt=s.low[n];o+=[W(x,.85,max(G(x)+.24,zt-.55),zt,bars=(1,0),frame=s.TR,depth=.08,sill=False,head=None) for x in xs if zt-G(x)>.6 and not any(abs(x-d[0])<d[1]/2+1.6 for d in s.dx)]
        s.X=X;s.G=G;s.on=lambda c,q=.3:q<X(c)<L-q
        return o

def pillar(m,u,v,z0,z1,r=.34,color=WHITE,lod=0,square_=False,n=12):
    """Classical column (or square pier) with base and capital."""
    k=r*1.32
    if lod:m.box(u-r,u+r,v-r,v+r,z0,z1,'wood',color,'du');return
    m.box(u-k,u+k,v-k,v+k,z0,z0+.16,'wood',color,'d');m.box(u-k,u+k,v-k,v+k,z1-.14,z1,'wood',color,'u')
    if square_:m.box(u-r,u+r,v-r,v+r,z0+.16,z1-.14,'wood',color,'du');m.box(u-r*1.12,u+r*1.12,v-r*1.12,v+r*1.12,z1-.42,z1-.32,'wood',color,'');return
    m.tube((u,v,z0+.16),(u,v,z0+.3),r*1.22,r*1.08,n,'wood',color,False)
    a=z0+.3+(z1-z0-.76)*.36;m.tube((u,v,z0+.3),(u,v,a),r,r*.98,n,'wood',color,False);m.tube((u,v,a),(u,v,z1-.46),r*.98,r*.84,n,'wood',color,False)
    m.tube((u,v,z1-.46),(u,v,z1-.38),r*.96,r*.96,n,'wood',color,False);m.tube((u,v,z1-.38),(u,v,z1-.14),r*.84,r*1.24,n,'wood',color,False)

def beam(m,a,b,z0,z1,w=.3,color=WHITE):
    """Straight beam between two points."""
    f=Mesh();L=math.dist(a,b);f.box(-w/2,L+w/2,-w/2,w/2,z0,z1,'wood',color,'');m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def surround(f,x,w,z0,h,color=WHITE,kind='pediment',lights=False):
    """Door frame that stands out from the wall: pilasters, a lintel, and a triangular, broken-scroll or flat top."""
    r=w/2+(.16 if not lights else .62 if lights is True else lights);z1=z0+h+.12
    for s_ in (-1,1):bx(f,min(x+s_*r,x+s_*(r+.26)),max(x+s_*r,x+s_*(r+.26)),0,.13,z0,z1,color,'wood');bx(f,min(x+s_*(r-.03),x+s_*(r+.29)),max(x+s_*(r-.03),x+s_*(r+.29)),0,.17,z1-.16,z1-.004,color,'wood','')
    bx(f,x-r-.3,x+r+.3,0,.17,z1,z1+.32,color,'wood');bx(f,x-r-.4,x+r+.4,0,.28,z1+.32,z1+.42,color,'wood','')
    if kind=='pediment':pediment(f,x,2*r+.8,z1+.424,.62,color,.26)
    if kind=='swan':                                                       # two scrolls that rise to a small pineapple
        for s_ in (-1,1):
            P=[(r+.36,0),(r*.92,.1),(r*.6,.34),(r*.34,.62),(.2,.66)]
            for (a,b_),(c,d) in zip(P,P[1:]):
                T=[(x+s_*a,-.2,z1+.42+b_),(x+s_*c,-.2,z1+.42+d),(x+s_*c,-.2,z1+.42+d+.13),(x+s_*a,-.2,z1+.42+b_+.13)]
                f.poly(T if s_<0 else T[::-1],'wood',color);U=[(x+s_*a,-.2,z1+.55+b_),(x+s_*c,-.2,z1+.55+d),(x+s_*c,0,z1+.55+d),(x+s_*a,0,z1+.55+b_)];f.poly(U if s_<0 else U[::-1],'wood',color)
        f.tube((x,-.12,z1+.42),(x,-.12,z1+.72),.1,.07,8,'wood',color,False);f.tube((x,-.12,z1+.72),(x,-.12,z1+.95),.13,.03,8,'wood',color)

def entab(f,o,z,color=WHITE,h=.5,dent=.32,d=.08):
    """Frieze, crown and small square teeth under an eave whose underside is at z."""
    a,c=f.ends;bx(f,a,c,0,d*.6,z-h,z-.2,color,'wood','');bx(f,a,c,0,d,z-.2,z-.02,color,'wood','')
    if dent and c-a>1:
        k=int((c-a-.2)/dent)
        for i in range(k):x=(a+c)/2+(i-(k-1)/2)*dent;bx(f,x-dent*.24,x+dent*.24,d,d+.07,z-.19,z-.06,color,'wood','b')

def verandah(m,P,z0,z1,lod,gaps=(),color=WHITE,r=.09,kind='post',rail=True,step=2.4,ends=(True,True),brk=True,beam_=.3,h=.85):
    """Open porch front along the points P (posts at every point and evenly between them): posts, a beam under the roof at z1, rails,
    small corner brackets. gaps: [(a,b)] distances along the line left without a rail, for the steps."""
    s0=0;Q=[]
    for i,(a,b) in enumerate(zip(P,P[1:])):
        L=math.dist(a,b);k=max(1,round(L/step));last=i==len(P)-2
        t=[j/k for j in range(k+1)];X=[(a[0]+(b[0]-a[0])*x,a[1]+(b[1]-a[1])*x) for x in t]
        for j,x in enumerate(X):
            if j==k and not last:continue
            if (i==0 and j==0 and not ends[0]) or (last and j==k and not ends[1]):continue
            if kind=='column':pillar(m,*x,z0,z1-beam_,r,color,lod,n=10)
            elif lod:m.box(x[0]-r,x[0]+r,x[1]-r,x[1]+r,z0,z1-beam_,'wood',color,'du')
            else:
                m.box(x[0]-r,x[0]+r,x[1]-r,x[1]+r,z0,z1-beam_,'wood',color,'du')
                for q0,q1,e in ((z0,z0+.95,.035),(z1-beam_-.42,z1-beam_-.32,.05)):m.box(x[0]-r-e,x[0]+r+e,x[1]-r-e,x[1]+r+e,q0,q1,'wood',color,'d' if q0==z0 else '')
        f=Mesh();e0=.07 if i else 0
        f.box(-.11+e0*3,L+.11,-.1,.1,z1-beam_+(.004 if i%2 else 0),z1-.01,'wood',color,'u')
        if not lod:
            for x0,x1 in zip(t,t[1:]):
                x0,x1=x0*L,x1*L
                if brk:
                    for x,d in ((x0+r,1),(x1-r,-1)):
                        q0=(x,z1-beam_-.4);q1=(x+d*.4,z1-beam_-.002);w=.03
                        for y in (-w,w):
                            T=[(x,y,z1-beam_-.42),(x+d*.36,y,z1-beam_-.002),(x,y,z1-beam_-.002)];f.poly(T if (d>0)==(y<0) else T[::-1],'wood',color)
                        T=[(x,-w,z1-beam_-.42),(x+d*.36,-w,z1-beam_-.002),(x+d*.36,w,z1-beam_-.002),(x,w,z1-beam_-.42)];f.poly(T if d<0 else T[::-1],'wood',color)
        m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))
        if rail and not lod:
            at_=lambda x:(a[0]+(b[0]-a[0])*x/L,a[1]+(b[1]-a[1])*x/L)
            for x0,x1 in zip(t,t[1:]):
                x0,x1=x0*L+r,x1*L-r;cut=[(x0,x1)]
                for g0,g1 in gaps:cut=[(p,q_) for c0,c1 in cut for p,q_ in ((c0,min(c1,g0-s0)),(max(c0,g1-s0),c1)) if q_-p>.25]
                for c0,c1 in cut:balustrade(m,at_(c0),at_(c1),z0+.04,h,color)
        s0+=L

def arc(cu,cv,r,a0,a1,n):
    """Points on a circle, angles in degrees counter-clockwise from +u."""
    return [(cu+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cv+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

def curved(m,cu,cv,r0,r1,a0,a1,n,z0,z1,color=WHITE,slot='wood',top=False):
    """Curved beam between the radii r0 < r1 (a0 < a1, counter-clockwise)."""
    I,O=arc(cu,cv,r0,a0,a1,n),arc(cu,cv,r1,a0,a1,n)
    for i in range(n):
        a,b,c,d=O[i],O[i+1],I[i],I[i+1]
        m.poly([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],slot,color);m.poly([(*d,z0),(*c,z0),(*c,z1),(*d,z1)],slot,color)
        m.poly([(*b,z0),(*a,z0),(*c,z0),(*d,z0)],slot,color)
        if top:m.poly([(*a,z1),(*b,z1),(*d,z1),(*c,z1)],slot,color)
