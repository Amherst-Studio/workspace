"""python3 build.py [area]   ->  out/ways-<area>.json and out/places-<area>.json, from town/map and town/geo/records.
Ways: centre lines of the real walks; a line beside streets that have no walk; crossings at junctions; short cuts over grass
and parking lots; a path to every door. Places: doors, bus stops, benches, parked cars and the ways out of the area."""
import json,sys,math,heapq,collections
import numpy as np
from ground import *
LINK=dict(walk=0,verge=1,lot=2,cross=3,door=4,grass=5)
COST=[1.,1.45,1.6,1.25,1.1,2.3]              # metres felt per metre walked

def box(m,r):
    c=np.cumsum(np.cumsum(np.pad(m.astype(np.int32),((r+1,r),(r+1,r))),0),1);k=2*r+1
    return (c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k])/k/k
def thin(m):
    """Zhang-Suen thinning."""
    a=np.pad(m,1).astype(np.uint8)
    while True:
        n0=int(a.sum())
        for k in (0,1):
            p2,p3,p4,p5,p6,p7,p8,p9=(np.roll(a,s,(0,1)) for s in ((1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1),(0,1),(1,1)))
            R=[p2,p3,p4,p5,p6,p7,p8,p9];B=sum(R);A=sum((R[i]==0)&(R[(i+1)%8]==1) for i in range(8)).astype(np.uint8)
            c=(p2*p4*p6==0)&(p4*p6*p8==0) if k==0 else (p2*p4*p8==0)&(p2*p6*p8==0)
            a[(a==1)&(B>=2)&(B<=6)&(A==1)&c]=0
        if int(a.sum())==n0:return a[1:-1,1:-1].astype(bool)
def trace(sk):
    """Skeleton pixels -> nodes [(r,c)] and links [(a,b,[(r,c)..])]."""
    px=set(zip(*map(lambda v:v.tolist(),np.nonzero(sk))));N8=[(-1,0),(0,1),(1,0),(0,-1),(-1,1),(1,1),(1,-1),(-1,-1)]
    def nb(p):
        r=[(p[0]+a,p[1]+b) for a,b in N8 if (p[0]+a,p[1]+b) in px]
        o=[q for q in r if q[0]==p[0] or q[1]==p[1]]                     # drop diagonals already joined through a side pixel
        return o+[q for q in r if q not in o and not any(abs(q[0]-s[0])+abs(q[1]-s[1])==1 for s in o)]
    G={p:nb(p) for p in px};hub={p for p in px if len(G[p])!=2};node={};pts=[]
    for p in hub:
        if p in node:continue
        st=[p];node[p]=len(pts);g=[p]
        while st:
            for q in G[st.pop()]:
                if q in hub and q not in node and len(G[q])>2 and len(G[p])>2:node[q]=len(pts);g.append(q);st.append(q)
        pts.append((sum(q[0] for q in g)/len(g),sum(q[1] for q in g)/len(g)))
    links=[];seen=set()
    for p in hub:
        for q in G[p]:
            if q in node and node[q]==node[p] or (p,q) in seen:continue
            path=[p,q]
            while path[-1] not in node:
                n=[s for s in G[path[-1]] if s!=path[-2]]
                if not n:break
                path.append(n[0])
            if path[-1] not in node:continue
            seen.add((path[-1],path[-2]));seen.add((p,q));links.append((node[p],node[path[-1]],path[1:-1]))
    return pts,links
def slim(P,tol):
    P=np.asarray(P,float)
    if len(P)<3:return P
    a,b=P[0],P[-1];d=b-a;L=math.hypot(*d)
    e=np.abs((P[:,0]-a[0])*d[1]-(P[:,1]-a[1])*d[0])/L if L>1e-6 else np.hypot(*(P-a).T)
    i=int(e.argmax())
    return P[[0,-1]] if e[i]<tol else np.vstack([slim(P[:i+1],tol)[:-1],slim(P[i:],tol)])

class Web:
    """Growing graph: nodes, links with polylines."""
    def __init__(s,g):s.g=g;s.P=[];s.L={};s.A=collections.defaultdict(dict);s.k=0
    def node(s,p):s.P.append((float(p[0]),float(p[1])));return len(s.P)-1
    def link(s,a,b,kind,mid=(),half=.8):
        if a==b:return
        pts=np.array([s.P[a],*map(tuple,mid),s.P[b]]);L=float(np.hypot(*np.diff(pts,axis=0).T).sum())
        if b in s.A[a] and s.L[s.A[a][b]]['len']*COST[s.L[s.A[a][b]]['kind']]<=L*COST[kind]:return
        if b in s.A[a]:s.cut(s.A[a][b])
        s.L[s.k]=dict(a=a,b=b,kind=kind,pts=pts,len=L,half=half);s.A[a][b]=s.A[b][a]=s.k;s.k+=1;return s.k-1
    def cut(s,k):l=s.L.pop(k);del s.A[l['a']][l['b']],s.A[l['b']][l['a']]
    def split(s,k,i,t,p):
        """Put a node on link k, segment i, share t."""
        l=s.L[k];q=l['pts']
        if i==0 and np.hypot(*(p-q[0]))<.6:return l['a']
        if i==len(q)-2 and np.hypot(*(p-q[-1]))<.6:return l['b']
        n=s.node(p);s.cut(k);s.link(l['a'],n,l['kind'],q[1:i+1],l['half']);s.link(n,l['b'],l['kind'],q[i+1:-1],l['half']);return n
    def table(s,kinds=None):
        K=[(k,i) for k,l in s.L.items() if kinds is None or l['kind'] in kinds for i in range(len(l['pts'])-1)]
        return np.array(K).reshape(-1,2),np.array([s.L[k]['pts'][i] for k,i in K]).reshape(-1,2),np.array([s.L[k]['pts'][i+1] for k,i in K]).reshape(-1,2)
    def join(s,p,kinds,far,ok,kind,half=.7,tries=25,table=None):
        """Join point p to the nearest link it can see. ok: allowed kinds on the straight line."""
        T=s.table(kinds) if table is None else table;K,a,b=T;p=np.asarray(p,float);d=b-a;t=np.clip(((p-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1);q=a+d*t[:,None];D=np.hypot(*(p-q).T)
        for j in np.argsort(D)[:tries]:
            if D[j]>far:break
            k,i=K[j]
            if k not in s.L:continue
            m=s.g.line(p,q[j])
            if np.isin(m,ok).all():
                e=s.split(k,i,t[j],q[j])
                if D[j]<.3:return e,e
                n=s.node(p);s.link(n,e,kind,half=half);return n,e
    def near(s,a,limit):
        """Felt distance to every node within limit."""
        D={a:0.};h=[(0.,a)]
        while h:
            d,n=heapq.heappop(h)
            if d>D[n]:continue
            for m,k in s.A[n].items():
                l=s.L[k];e=d+l['len']*COST[l['kind']]
                if e<limit and e<D.get(m,1e9):D[m]=e;heapq.heappush(h,(e,m))
        return D
    def comps(s):
        c={}
        for n in range(len(s.P)):
            if n in c or not s.A[n]:continue
            st=[n];c[n]=n
            while st:
                for m in s.A[st.pop()]:
                    if m not in c:c[m]=n;st.append(m)
        return c

def ways(g):
    K=g.kind;street=K==STREET;bld=K==BUILDING;path,lot=surfaces(g)
    path=(box(path,2)>.45)&~street&~bld;Dp=reach(path,8)
    # beside streets without a walk people keep to the verge
    verge=np.zeros_like(path);free=~street&~bld;Ds=reach(street,4)
    for n,t,p in g.roads:
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];u=np.arange(0,s[-1],.4);q=np.c_[np.interp(u,s,p[:,0]),np.interp(u,s,p[:,1])];d=np.gradient(q,axis=0) if len(q)>1 else np.zeros_like(q);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None]
        for sd in (-1,1):
            o=q+np.c_[-d[:,1],d[:,0]]*sd*(HALF[t]+1.5);r=g.cell(o[:,0],o[:,1]);ok=free[r]&(Dp[r]>4)&g.inside(o[:,0],o[:,1],1)&(Ds[r]>.6)
            for i in np.nonzero(ok)[0]:
                a,b=r[0][i],r[1][i];verge[max(0,a-1):a+2,max(0,b-1):b+2]=True
    verge&=free
    # verge ends reach over to the walk they stop at
    mask=path|verge;mask=(box(mask,1)>.4)&free
    sk=thin(mask);half=reach(~mask,8)
    pts,lk=trace(sk);W=Web(g);xy=lambda r,c:((c+.5)*STEP+g.x0,(r+.5)*STEP+g.y0)
    for p in pts:W.node(xy(*p))
    for a,b,m in lk:
        P=np.array([W.P[a],*[xy(*q) for q in m],W.P[b]])
        if len(P)>6:                                                                       # smooth the pixel stairs
            for _ in range(3):P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        r=[q for q in m] or [(int(pts[a][0]),int(pts[a][1]))];ii=np.array(r);hw=float(np.percentile(half[ii[:,0],ii[:,1]],30));vg=verge[ii[:,0],ii[:,1]].mean()
        W.link(a,b,LINK['verge' if vg>.5 else 'walk'],slim(P,.35)[1:-1],round(min(hw,4),1))
    edge=lambda n:not g.inside(*W.P[n],3)
    for _ in range(4):                                                                     # prune the skeleton's short hairs
        for k in list(W.L):
            l=W.L.get(k)
            if l and l['len']<max(4,1.5*l['half']+2):
                for n in (l['a'],l['b']):
                    if len(W.A[n])==1 and not edge(n):W.cut(k);break
    for n in range(len(W.P)):                                                              # melt nodes that only bend
        if len(W.A[n])==2 and not edge(n):
            k,j=W.A[n].values();a,b=W.L[k],W.L[j]
            if a['kind']!=b['kind']:continue
            p=a['pts'] if a['b']==n else a['pts'][::-1];q=b['pts'] if b['a']==n else b['pts'][::-1];e=a['a'] if a['b']==n else a['b'];f=b['b'] if b['a']==n else b['a']
            if e==f or f in W.A[e]:continue
            W.cut(k);W.cut(j);W.link(e,f,a['kind'],slim(np.vstack([p,q[1:]]),.35)[1:-1],min(a['half'],b['half']))
    for k in list(W.L):                                                                    # nothing through a wall or along a street
        l=W.L[k];m=np.concatenate([g.line(a,b) for a,b in zip(l['pts'],l['pts'][1:])])
        if (m==BUILDING).any() or (m==STREET).mean()>.02 and (m==STREET).sum()>3:W.cut(k)
    crossings(g,W);shortcuts(g,W,lot)
    return W,lot

def crossings(g,W):
    """Zebra lines at road junctions, and where walks meet a road on both sides."""
    R=[(HALF[t],p) for _,t,p in g.roads];J=[]
    seg=[(i,j,p[j],p[j+1],h) for i,(h,p) in enumerate(R) for j in range(len(p)-1)]
    A=np.array([s[2] for s in seg]);B=np.array([s[3] for s in seg]);H=np.array([s[4] for s in seg]);own=np.array([s[0] for s in seg])
    for i,(h,p) in enumerate(R):
        for e in p:                                                                        # a vertex of one road on another road
            d=B-A;t=np.clip(((e-A)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1);D=np.hypot(*(A+d*t[:,None]-e).T);o=np.nonzero((D<2)&(own!=i))[0]
            if len(o) and not any(np.hypot(*(e-q))<5 for q in J):J.append(e)
    def ray(e,d):
        """Follow the road network 16 m out of junction e in direction d: (points, half width)"""
    done=[];stat=collections.Counter()
    def cross(c,d,h,why,reachout=9):
        """Crossing with its middle at c over a road running along d."""
        n=np.array([-d[1],d[0]]);E=[]
        if not g.inside(*c,8):return
        for s in (-1,1):
            u=np.arange(0,h+7,.25);p=c+n*s*u[:,None];k=g.at(p[:,0],p[:,1])==STREET
            if not k[:4].any():return
            i=int(np.argmin(k)) if not k.all() else len(u)
            if i>=len(u)-2:return
            E.append(p[min(i+3,len(u)-1)])                                                 # .75 m behind the kerb
        if np.hypot(*(E[1]-E[0]))>2*h+8 or any(np.hypot(*((q[0]+q[1])/2-(E[0]+E[1])/2))<7 and abs(np.dot((q[1]-q[0])/np.hypot(*(q[1]-q[0])),(E[1]-E[0])/np.hypot(*(E[1]-E[0]))))>.8 for q in done):return
        T=[]
        for q in E:
            if g.at(*q)==BUILDING:return
            r=W.join(q,(0,1),reachout,(OPEN,ASPHALT,WALK),0)
            if not r:return
            T.append(r)
        if T[0][1]==T[1][1]:return
        a,b=T[0][0],T[1][0];k=W.link(a,b,LINK['cross'],half=1.5)
        done.append(E);stat[why]+=1
    for e in J:
        arms=[]
        for i,(h,p) in enumerate(R):
            D=np.hypot(*(p-e).T);ds=[]
            for j in range(len(p)-1):
                a,b=p[j],p[j+1];L=np.hypot(*(b-a));u=(b-a)/max(L,1e-6);t=np.clip(np.dot(e-a,u),0,L)
                if np.hypot(*(a+u*t-e))<3.5:
                    if L-t>1:ds.append(u)
                    if t>1:ds.append(-u)
                    if L-t<=1 and j+2<len(p):v=p[j+2]-b;ds.append(v/max(np.hypot(*v),1e-6))
                    if t<=1 and j>0:v=p[j-1]-a;ds.append(v/max(np.hypot(*v),1e-6))
            for u in ds:
                if not any(np.dot(u,v)>.9 for v,_,_ in arms):arms.append((u,h,i))
        if len(arms)<3:continue
        for u,h,i in arms:
            side=[k for v,k,_ in arms if abs(np.dot(u,v))<.85];s0=(max(side) if side else 4)+2.2
            for extra in (0,1.5,3.5,6):
                c=e+u*(s0+extra);p=R[i][1];s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
                q=np.c_[np.interp(np.arange(0,s[-1]+.5,.5),s,p[:,0]),np.interp(np.arange(0,s[-1]+.5,.5),s,p[:,1])];m=int(np.hypot(*(q-c).T).argmin());c=q[m]
                v=q[min(m+2,len(q)-1)]-q[max(m-2,0)];v=v/max(np.hypot(*v),1e-6);n0=len(done);cross(c,v,h,'junction')
                if len(done)>n0:break
    # walks that meet a road opposite each other
    nd=[n for n in range(len(W.P)) if W.A[n] and not any(W.L[k]['kind']==3 for k in W.A[n].values()) and (len(W.A[n])>=3 or len(W.A[n])==1)];Q=np.array([W.P[n] for n in nd])
    for i,(h,p) in enumerate(R):
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
        if s[-1]<20:continue
        u=np.arange(1,s[-1],1.);q=np.c_[np.interp(u,s,p[:,0]),np.interp(u,s,p[:,1])];d=np.gradient(q,axis=0);d/=np.hypot(*d.T)[:,None]
        D=np.hypot(Q[:,None,0]-q[None,:,0],Q[:,None,1]-q[None,:,1]);j=D.argmin(1);m=D.min(1);sg=np.sign(d[j,0]*(Q[:,1]-q[j,1])-d[j,1]*(Q[:,0]-q[j,0]));ok=(m<h+6)&(m>h)
        L=[(u[a],) for a in j[ok&(sg>0)]];Rr=[(u[a],) for a in j[ok&(sg<0)]];cand=sorted((abs(a[0]-b[0]),(a[0]+b[0])/2) for a in L for b in Rr if abs(a[0]-b[0])<7);taken=[]
        for _,c in cand:
            k=min(int(c-1),len(q)-1);mids=[(x[0]+x[1])/2 for x in done]
            if any(abs(c-t)<38 for t in taken) or any(np.hypot(*(x-q[k]))<28 for x in mids):continue
            n0=len(done);cross(q[k],d[k],h,'walks meet')
            if len(done)>n0:taken.append(c)
        # a last resort so that a long street can be crossed somewhere
        for c in np.arange(45,s[-1]-30,15):
            k=int(c);mids=[(x[0]+x[1])/2 for x in done]
            if not any(np.hypot(*(x-q[k]))<75 for x in mids) and h>3:cross(q[k],d[k],h,'long block',14)
    print(g.area,'junctions',len(J),'crossings',dict(stat));W.zebra=done

def shortcuts(g,W,lot):
    """Straight ways over grass or lots where the walks make a long way round, and to join loose pieces."""
    nd=[n for n in range(len(W.P)) if W.A[n]];Q=np.array([W.P[n] for n in nd]);C=[]
    for i in range(len(nd)):
        d=np.hypot(*(Q[i+1:]-Q[i]).T)
        for j in np.nonzero(d<42)[0]:C.append((d[j],nd[i],nd[i+1+j]))
    C.sort();n=0;cache={}
    def add(d,a,b,ratio):
        m=g.line(W.P[a],W.P[b])
        if ((m==BUILDING)|(m==STREET)).any():return 0
        mid=g.cell(*(np.array(W.P[a])+(np.array(W.P[b])-W.P[a])*np.linspace(0,1,9)[:,None]).T);k=LINK['lot'] if lot[mid].mean()>.5 else LINK['grass'] if np.isin(g.kind[mid],(WALK,ASPHALT)).mean()<.6 else LINK['walk']
        lim=d*COST[k]*ratio
        if W.near(a,lim).get(b,1e9)<lim:return 0
        W.link(a,b,k,half=1.2);return 1
    for d,a,b in C:
        if d>1:n+=add(d,a,b,1.25)
    # join loose pieces
    for lim in (60,110):
        c=W.comps();size=collections.Counter(c.values());main=size.most_common(1)[0][0]
        M=[x for x in c if c[x]==main];MP=np.array([W.P[x] for x in M])
        for r in list(size):
            if r==main:continue
            best=[]
            for x in c:
                if c[x]==r:
                    d=np.hypot(*(MP-W.P[x]).T);best+=[(d[j],x,M[j]) for j in np.argsort(d)[:12]]
            for d,a,b in sorted(best)[:60]:
                if d<lim and add(d,a,b,1):break
    c=W.comps();size=collections.Counter(c.values());main=size.most_common(1)[0][0]
    for k in list(W.L):
        if c[W.L[k]['a']]!=main:W.cut(k)
    print(g.area,'short cuts',n,'pieces',len(size),'dropped nodes',sum(v for r,v in size.items() if r!=main))
if __name__=='__main__':
    import places
    for a in sys.argv[1:] or AREAS:places.write(a)
