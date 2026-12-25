"""A day: who lives here, what they want, where they go next, by which way. Same seed, same day.
Everything random comes from rnd(...), a small integer hash, so the game's version needs no random-number state."""
import json,math,heapq
import numpy as np
from ground import HERE
M=0xffffffff
def mix(*k):
    x=2166136261
    for v in k:x=((x^(int(v)&M))*16777619)&M;x^=x>>15
    x=(x*2246822519)&M;x^=x>>13;x=(x*3266489917)&M;return x^(x>>16)
def rnd(*k):return mix(*k)/4294967296.
def rnds(n,*k):
    """rnd(*k,0..n-1) as an array"""
    x=2166136261
    for v in k:x=((x^(int(v)&M))*16777619)&M;x^=x>>15
    x=(np.uint64(x)^np.arange(n,dtype=np.uint64))*np.uint64(16777619)&np.uint64(M);x^=x>>np.uint64(15)
    x=x*np.uint64(2246822519)&np.uint64(M);x^=x>>np.uint64(13);x=x*np.uint64(3266489917)&np.uint64(M);return (x^(x>>np.uint64(16)))/4294967296.

GROUP=dict(home='home',dorm='home',edge='away',car='away',cafe='eat',dining='eat',hall='work',office='work',library='work',shop='shop',bank='shop',civic='shop',hotel='away',church='calm',bench='calm',bus='away',gym='move',health='shop')
AGAIN=dict(home=90,away=40,eat=150,work=45,shop=35,calm=30,move=600)            # minutes until a need is full again
# pace m/s and spread; what draws them; how much they mind grass; how often they stop (per minute); how far they like to go
WHO=dict(
 student=dict(pace=(1.42,.12),likes=dict(hall=5,library=2.5,cafe=1.6,dining=2,dorm=2,gym=.8,bench=.7,bus=1.2,home=.8,edge=1.2,shop=.6),grass=1.6,stop=.05,far=260),
 shopper=dict(pace=(1.18,.12),likes=dict(shop=5,cafe=2,bank=.8,car=1.6,edge=1,bench=.8,civic=.4,bus=.6,home=.6),grass=3,stop=.16,far=170),
 worker =dict(pace=(1.47,.11),likes=dict(office=4,civic=1,cafe=1.8,car=1.2,hall=1,edge=1,bank=.6,shop=.5,home=.5,health=.5,bench=.3),grass=2.6,stop=.04,far=230),
 jogger =dict(pace=(2.65,.22),likes=dict(edge=3,home=1,dorm=1,gym=.8,car=.4),grass=1.8,stop=.01,far=600),
 dog    =dict(pace=(1.12,.12),likes=dict(home=3,edge=2.5,bench=1.2,car=.6,dorm=.2),grass=1.5,stop=.45,far=260),
 older  =dict(pace=(.95,.10),likes=dict(shop=2,cafe=1.6,bench=2.2,church=1,bank=.7,home=1.2,car=1.2,civic=.6,health=.6,edge=.6,library=.4),grass=4,stop=.14,far=130),
 friends=dict(pace=(1.2,.09),likes=dict(cafe=3.5,shop=2.2,dining=2,hall=1.4,dorm=1.2,bench=1,edge=1,car=.7,gym=.5,library=.5),grass=1.8,stop=.08,far=210))
MIX=dict(downtown=dict(student=.2,shopper=.25,worker=.2,jogger=.04,dog=.06,older=.12,friends=.13),umass=dict(student=.57,worker=.13,jogger=.04,dog=.02,older=.05,friends=.17,shopper=.02))
KINDS=list(WHO);HOUR=60.

def straight(p,a,b):
    e=p[b]-p[a];l=np.hypot(*e)
    if b-a>1 and l<.8*(b-a):return False
    q=p[a+1:b]-p[a];return not (np.abs(q[:,0]*e[1]-q[:,1]*e[0])>.6*l).any()

class Route:
    """A way cut into pieces of one metre: p points, half free half width, kind link kind, dk metres to the next crossing, ce its end."""
    def __init__(s,p,half,kind,links,to):
        s.p=p;s.half=half;s.kind=kind;s.links=links;s.to=to;s.n=len(p);x=kind==3;s.dk=np.full(s.n,99.,np.float32);s.ce=np.full(s.n,-1,np.int32);s.cs=np.full(s.n,-1,np.int32);st=-1
        i=0;last=0
        while i<s.n:
            if x[i]:
                j=i
                while j+1<s.n and x[j+1] and straight(p,i,j+1):j+=1                      # two streets at a corner are two crossings
                s.dk[last:i+1]=np.arange(i-last,-1,-1);s.dk[i:j+1]=0;s.cs[last:j+1]=i;s.ce[last:j+1]=j;last=j+1;i=j
            i+=1

class Town:
    """The graph and places of one area."""
    def __init__(s,area):
        w=json.load(open(f'{HERE}/out/ways-{area}.json'));p=json.load(open(f'{HERE}/out/places-{area}.json'));s.area=area
        s.N=np.array(w['nodes']);s.links=[];s.adj=[[] for _ in s.N]
        for a,b,k,h,m in w['links']:
            q=np.array([s.N[a],*np.reshape(m,(-1,2)),s.N[b]]);L=float(np.hypot(*np.diff(q,axis=0).T).sum());i=len(s.links);s.links.append((a,b,k,h,q,L));s.adj[a].append((b,i));s.adj[b].append((a,i))
        s.cost=w['cost'];s.len=np.array([l[5] for l in s.links]);s.lk=np.array([l[2] for l in s.links])
        s.types=p['types'];P=p['places'];s.type=[z[0] for z in P];s.xy=np.array([z[1:3] for z in P]);s.node=[z[3] for z in P];s.face=[z[4] for z in P];s.size=np.array([z[5] for z in P],float);s.T=sorted(set(s.type));s.ti=np.array([s.T.index(t) for t in s.type])
        s.zebra=np.array([[l[4][0],l[4][-1]] for l in s.links if l[2]==3]);s.by={t:[i for i,q in enumerate(s.type) if q==t] for t in s.T};s.nx=s.N[:,0].tolist();s.ny=s.N[:,1].tolist()
        s.pull=np.array([s.types[t]['pull'] for t in s.T])
    def open(s,t,h):
        a,b=s.types[t]['open'];return a<=h<b or a<=h+24<b
    def want(s,h):
        """Pull of every type at hour h (0 when closed)."""
        i=int(h//3)%8;f=h/3-int(h//3);v=s.pull[:,i]*(1-f)+s.pull[:,(i+1)%8]*f
        return np.array([v[j] if s.open(t,h%24) else 0. for j,t in enumerate(s.T)])
    def way(s,a,b,felt,ban=-1):
        """A* over felt link lengths. ban: link not to start with (no turning on the heel)."""
        if a==b:return []
        tx,ty=s.nx[b],s.ny[b];nx,ny=s.nx,s.ny;hyp=math.hypot;G={a:0.};F={};done=set();h=[(0.,a)]
        while h:
            _,n=heapq.heappop(h)
            if n==b:break
            if n in done:continue
            done.add(n);g=G[n]
            for m,k in s.adj[n]:
                if m in done or k==ban and n==a:continue
                e=g+felt[k]
                if e<G.get(m,1e18):G[m]=e;F[m]=(n,k);heapq.heappush(h,(e+hyp(nx[m]-tx,ny[m]-ty),m))
        if b not in F:return None
        r=[]
        while b!=a:n,k=F[b];r.append((k,b));b=n
        return r[::-1]
    def route(s,a,legs,to):
        n=a;P=[np.array([s.N[a]])];hh=[];kk=[]
        for k,m in legs:
            A,B,kd,h,q,L=s.links[k];q=q if A==n else q[::-1];P.append(q[1:]);hh+=[h]*(len(q)-1);kk+=[kd]*(len(q)-1);n=m
        P=np.concatenate(P);d=np.hypot(*np.diff(P,axis=0).T) if len(P)>1 else np.array([]);S=np.r_[0,np.cumsum(d)];u=np.append(np.arange(0,max(S[-1],.01),1.),S[-1]) if S[-1]>.05 else np.array([0.])
        i=np.clip(np.searchsorted(S,u,'right')-1,0,max(len(hh)-1,0));p=np.c_[np.interp(u,S,P[:,0]),np.interp(u,S,P[:,1])]
        h=np.array(hh,float)[i] if hh else np.full(len(u),.6);k=np.array(kk,np.int8)[i] if kk else np.zeros(len(u),np.int8);return s.smooth(p,h,k,[k for k,_ in legs],to)
    def smooth(s,p,h,k,links,to):
        """Round the corners (not on crossings) and let the width change gently."""
        if len(p)>4:
            X=p.tolist();K=k.tolist();n=len(X);keep=[0];i=0                                 # cut out little loops and hairpins
            while i<n-1:
                b=i+1
                if K[i]!=3:
                    for j in range(i+2,min(i+13,n)):
                        if K[j]==3:break
                        if math.hypot(X[j][0]-X[i][0],X[j][1]-X[i][1])<.62*(j-i):b=j
                keep.append(b);i=b
            p,h,k=p[keep].copy(),h[keep],k[keep];n=len(p);x=k==3;fix=x.copy();fix[1:]|=x[:-1];fix[:-1]|=x[1:];fix[[0,-1]]=True;fr=~fix[1:-1];q=h.copy();h=np.minimum(h,2.6)
            if n>1:h[1:]=np.minimum(h[1:],q[:-1]);h[:-1]=np.minimum(h[:-1],q[1:])
            for _ in range(6):
                m=(p[:-2]+2*p[1:-1]+p[2:])/4;p[1:-1][fr]=m[fr]
            for _ in range(8):h[1:-1]=(h[:-2]+2*h[1:-1]+h[2:])/4
            S=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];u=np.append(np.arange(0,max(S[-1]-.3,.01),1.),S[-1]);i=np.clip(np.searchsorted(S,u,'right')-1,0,n-2);p=np.c_[np.interp(u,S,p[:,0]),np.interp(u,S,p[:,1])];h=np.interp(u,S,h);k=k[i].astype(np.int8)
        return Route(p.astype(np.float32),h.astype(np.float32),k,links,to)

class Party:
    """One person or a few friends who go together."""
    __slots__='id kind n pace home work grass last seen trip place until route s state then links slots note chat walked key pause ver'.split()

class Life:
    IN,WALK,STAY=0,1,2
    def __init__(s,town,seed,hour,count):
        s.t=town;s.seed=seed;s.now=hour*60.;s.P=[];mx=MIX['umass' if town.area.startswith('umass') else 'downtown'];names=list(mx);cum=np.cumsum([mx[k] for k in names]);s.finished=0;s.routes=0;s.taken={}
        for i in range(count):
            p=Party();p.id=i;p.kind=names[min(int(np.searchsorted(cum,rnd(seed,i,1)*cum[-1])),len(names)-1)];w=WHO[p.kind];p.n=1 if p.kind!='friends' else 2+(rnd(seed,i,2)<.3)
            p.pace=w['pace'][0]+w['pace'][1]*(rnd(seed,i,3)+rnd(seed,i,4)+rnd(seed,i,5)-1.5)*2;p.grass=w['grass'];p.last={};p.seen=[];p.trip=0;p.then=None;p.links=set();p.slots=None;p.route=None;p.s=0.;p.note='';p.chat=-99.;p.walked=0.;p.key=mix(seed,i);p.pause=-1.;p.ver=0
            hs=[q for t in (('dorm','home','edge') if p.kind in('student','friends') else ('home','edge','car')) for q in town.by.get(t,[])];p.home=hs[mix(seed,i,6)%len(hs)]
            ws=[q for t in ('office','civic','hall') for q in town.by.get(t,[])];p.work=ws[mix(seed,i,7)%len(ws)]
            for j,g in enumerate(AGAIN):p.last[g]=s.now-AGAIN[g]*1.6*rnd(seed,i,20+j)
            p.place=s.pick(p,start=True);p.state=s.IN;ty=town.type[p.place];p.until=s.now+s.stay(p,p.place)*rnd(seed,i,9)
            if rnd(seed,i,10)<.32:                                  # already on the way when the day starts
                s.leave(p)
                if p.route:p.s=rnd(seed,i,11)*(p.route.n-2)
            s.P.append(p)
    def h(s):return (s.now/60)%24
    def pick(s,p,start=False,near=None,only=None):
        """Next place: need x pull at this hour x size x distance x novelty, then a weighted draw."""
        t=s.t;w=WHO[p.kind];k=p.trip+(500 if near is not None else 0)
        A=np.array([w['likes'].get(q,0.)*min(max((s.now-p.last[GROUP[q]])/AGAIN[GROUP[q]],.08),1.6) for q in t.T])*t.want(s.h())
        if only:A=A*np.array([q in only for q in t.T])
        W=A[t.ti]*np.sqrt(t.size+20)
        for q in p.seen[-7:]:W[q]*=.04
        for q,o in list(s.taken.items()):                            # a bench belongs to whoever sits on it or is on the way to it
            if o is not p and (o.state==s.STAY and o.place==q or o.route is not None and o.route.to==q):W[q]=0
            elif o is not p:del s.taken[q]
        W[p.home]*=6
        if p.kind=='worker':W[p.work]*=8
        if not start:
            o=t.xy[p.place] if near is None else near;d=np.hypot(*(t.xy-o).T);W=W*np.exp(-d/(w['far'] if near is None else 40))*(d>(35 if near is None else 6));W[p.place]=0
        c=np.cumsum(W)
        if c[-1]<=0:return p.home if p.home!=p.place else t.by['edge'][mix(p.key,k)%len(t.by['edge'])]
        return int(min(np.searchsorted(c,rnd(p.key,k,31)*c[-1]),len(W)-1))
    def stay(s,p,q):
        """Minutes there. Lectures let out at ten to the hour."""
        ty=s.t.type[q];a,b=s.t.types[ty]['stay'];r=rnd(p.key,p.trip,40);m=a+(b-a)*r*r
        if ty=='hall' and p.kind in('student','friends'):m=(50-s.now)%60+60*(r>.75)+(rnd(p.key,p.trip,41)-.3)*5;m=m if m>4 else m+60
        if ty=='edge' and p.kind=='jogger':m*=.3
        return m
    def go(s,p,a,to,ban=-1,via=None):
        t=s.t;p.trip+=1;n=len(t.links);f=np.array(t.cost,dtype=float);f[5]=p.grass;f[2]=min(p.grass,1.7);f=f[t.lk]*t.len*(1+.45*rnds(n,p.key,p.trip,50))+np.where(t.lk==3,7.,0.)
        for k in p.links:f[k]*=1.7                                  # not the way they just came
        f=f.tolist();legs=[];q=a
        for v in (via or [])+[t.node[to]]:
            w=t.way(q,v,f,ban)
            if w is None:w=t.way(q,v,f)
            if w is None:return False
            legs+=w;q=v;ban=w[-1][0] if w else -1
            if via:
                for k,_ in w:f[k]*=3
        if not legs:return False
        s.routes+=1;p.links=set(k for k,_ in legs);p.route=t.route(a,legs,to);p.s=0.;p.state=s.WALK;ty=t.type[to]
        if ty=='bench':s.taken[to]=p
        if ty=='bus' and p.route.n>6:                               # everyone their own spot along the kerb
            g=t.face[to];o=(rnd(p.key,p.trip,81)-.5)*5;e=np.array([-math.sin(g),math.cos(g)])*o;p.route.p[-4:]+=(e*np.array([[.25],[.5],[.8],[1.]])).astype(np.float32)
        return True
    def leave(s,p):
        """Choose a trip and set out; False if they stay a little longer."""
        t=s.t;to=p.then if p.then is not None and p.then!=p.place else s.pick(p);p.then=None;a=t.node[p.place];via=None
        if p.kind in('jogger','dog'):                               # a run or a round: through a few far points, never the same
            R=330 if p.kind=='jogger' else 130;c=t.xy[p.place];w=rnd(p.key,p.trip,60)*6.28;via=[]
            for j in range(2 if p.kind=='jogger' else 1):
                w+=1.2+rnd(p.key,p.trip,61+j);g=c+R*(.5+.6*rnd(p.key,p.trip,64+j))*np.array([math.cos(w),math.sin(w)]);d=np.hypot(*(t.N-g).T);via.append(int(d.argmin()))
        elif rnd(p.key,p.trip,66)<.22:                              # something on the way
            m=(t.xy[p.place]+t.xy[to])/2;v=s.pick(p,near=m,only=('bench','cafe','shop','bus') if p.kind!='worker' else ('cafe','shop','bank'))
            if v!=to and np.hypot(*(t.xy[v]-m))<60 and v!=p.place:p.then=to;to=v
        ok=s.go(p,a,to,via=via)
        if ok and p.route.n>2200:ok=s.go(p,a,to) and p.route.n<2300                              # too long a round: straight there
        if not ok:p.state=s.IN if s.t.type[p.place] not in('bench','bus') else s.STAY;p.route=None;p.until=s.now+2;p.then=None;return False
        return True
    def arrive(s,p):
        q=p.route.to;p.place=q;p.seen.append(q);del p.seen[:-8];ty=s.t.type[q];p.last[GROUP[ty]]=s.now;s.finished+=1;p.walked+=p.route.n;p.route=None
        p.until=s.now+s.stay(p,q)*(.35 if p.then is not None else 1);p.state=s.STAY if ty in('bench','bus') else s.IN;return ty
    def turn(s,p):
        """Someone changes their mind: a new goal from the next junction ahead. Returns True when the way changed."""
        r=p.route;t=s.t;a=None;d=0.;n=None
        if r.n-p.s<25 or p.kind in('jogger','dog'):return False
        # the first node at least 4 m ahead
        q=0.;L=r.links;A,B=t.links[L[0]][:2];n=(A if B in t.links[L[1]][:2] else B) if len(L)>1 else (A if np.hypot(*(t.N[A]-r.p[0]))<np.hypot(*(t.N[B]-r.p[0])) else B)
        for i,k in enumerate(L):
            A,B=t.links[k][:2];n=B if n==A else A;q+=t.links[k][5]
            if q>p.s+4 and t.lk[k]!=3:break
        else:return False
        old=p.place;p.place=r.to;head=r.p[:int(q)+1];o=(r.half[:int(q)+1],r.kind[:int(q)+1]);sv=p.s;to=s.pick(p);p.place=old
        if to==r.to or not s.go(p,n,to,ban=k):p.route=r;p.s=sv;p.state=s.WALK;return False
        z=p.route;R=t.smooth(np.concatenate([head,z.p]).astype(float),np.concatenate([o[0],z.half]).astype(float),np.concatenate([o[1],z.kind]),z.links,to);R.links=L[:i+1]+z.links;p.route=R;p.s=sv;p.then=None;return True
    def second(s,dt=1.):
        """Everybody, once a second. Those with a body in the simulator (slots) are moved there; the rest slide along their way."""
        s.now+=dt/60;born=[]
        for p in s.P:
            if p.state==s.WALK:
                if p.slots is None:
                    p.s+=p.pace*dt*.96
                    if p.s>=p.route.n-1:s.arrive(p)
                elif p.pause<s.now and rnd(p.key,int(s.now*60),70)<dt/60*.05 and s.turn(p):p.ver+=1
                elif p.pause<s.now and s.now-p.chat>1 and rnd(p.key,int(s.now*60),71)<dt/60*WHO[p.kind]['stop'] and s.calm(p):p.pause=s.now+(3+11*rnd(p.key,int(s.now*60),72)**2)/60;p.note='look';p.chat=s.now
            elif s.now>=p.until and (p.slots is None or p.state==s.STAY):
                if s.leave(p):p.ver+=1;born.append(p)
        return born
    def calm(s,p):
        """A place to stand: not at or on a crossing, not in a doorway."""
        r=p.route;i=int(p.s);return 3<i<r.n-6 and r.dk[i]>5 and not (r.kind[max(0,i-3):i+4]>=3).any() and r.half[i]>.75
