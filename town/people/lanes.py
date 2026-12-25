"""python3 lanes.py: the lane graph of the whole map with the law in it, out/roads.bin (layout in DRIVERS.md).
From src/map.json (road lines), src/road-survey.json (OpenStreetMap, ODbL), src/town-speeds.json and src/parking.json (bays).
Map metres, x east, y SOUTH; the right of a driver is (-dy, dx). What no source says is inferred and counted in the printed report."""
import json,math,re,struct,sys,zlib,collections
import numpy as np
from ground import HERE
T=HERE.rsplit('/',2)[0];VERSION=1;WIDE=3.3;CAR=2.35;BUS=3.7                             # lane width; two paths nearer than this touch
RANK=dict(motorway=7,trunk=6,primary=5,secondary=4,tertiary=3,unclassified=2,residential=2,living_street=1,service=0)
NONE,SIGNAL,STOP,ALLWAY,YIELD,DRIVE=range(6);AHEAD,LEFT,RIGHT,UTURN=range(4)
C=collections.Counter()
key=lambda p:(round(p[0]*10),round(p[1]*10))
def num(t,k,d=0):m=re.match(r'\d+',str(t.get(k,'')));return int(m[0]) if m else d
def unit(v):n=math.hypot(*v);return (v[0]/n,v[1]/n) if n>1e-9 else (1.,0.)
def length(p):return np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))])
def cut(p,a,b):
    """The part of a line from a to b metres."""
    s=length(p);L=s[-1];a=max(0,a);b=min(L,b);at=lambda q:np.array([np.interp(q,s,p[:,0]),np.interp(q,s,p[:,1])])
    return np.vstack([at(a),p[(s>a+.05)&(s<b-.05)],at(b)])
def beside(p,o):
    """The line o metres to the right."""
    d=np.diff(p,axis=0);n=np.hypot(*d.T)[:,None];d=d/np.maximum(n,1e-9);r=np.stack([-d[:,1],d[:,0]],1);m=np.vstack([r[:1],r[:-1]+r[1:],r[-1:]]);k=np.hypot(*m.T);m/=np.maximum(k,1e-9)[:,None]
    c=np.concatenate([[1],np.clip((m[1:-1]*r[1:]).sum(1),.6,1),[1]]);return p+m*(o/c)[:,None]
def even(p,step):
    s=length(p);n=max(2,int(math.ceil(s[-1]/step))+1);q=np.linspace(0,s[-1],n);return np.stack([np.interp(q,s,p[:,0]),np.interp(q,s,p[:,1])],1)
class Edge:pass
def main():
    M=json.load(open(T+'/src/map.json'));S=json.load(open(T+'/src/road-survey.json'));ways=[]
    for k,w in enumerate(S['wayIds']):
        name,_,xy=M['roads'][k];t=S['tags'].get(str(w)) or {};h=t.get('highway')
        if not h:C['ways without a class, left out']+=1;continue
        p=np.reshape(np.array(xy,float),(-1,2));p=p[np.concatenate([[True],np.hypot(*np.diff(p,axis=0).T)>.05])]
        if len(p)<2:continue
        ring=t.get('junction') in('roundabout','circular');one=1 if t.get('oneway') in('yes','1','true') or ring or h in('motorway','motorway_link') and t.get('oneway')!='no' else -1 if t.get('oneway')=='-1' else 0
        if one<0:p=p[::-1];one=1;t={a.replace(':forward',':x').replace(':backward',':forward').replace(':x',':backward'):b for a,b in t.items()};C['ways turned round']+=1
        n=num(t,'lanes');f=num(t,'lanes:forward');b=num(t,'lanes:backward')
        if one:f=n or(2 if h=='motorway' else 1);b=0
        elif not f or not b:f,b=(max(1,(n+1)//2),max(1,n//2)) if n else (1,1)
        tl=lambda d:[x or 'none' for x in (t.get('turn:lanes:'+d) or (t.get('turn:lanes') if one and d=='forward' else '') or '').split('|')] if (t.get('turn:lanes:'+d) or one and d=='forward' and t.get('turn:lanes')) else []
        ways.append(dict(name=name or '',h=h.replace('_link',''),link=h.endswith('_link'),p=p,one=one,f=f,b=b,n=n,mph=num(t,'maxspeed'),ring=ring,tf=tl('forward'),tb=tl('backward'),flip=t.get('oneway')=='-1'))
    # where ways meet
    legs=collections.Counter();uses=collections.defaultdict(list)
    for i,w in enumerate(ways):
        w['k']=[key(q) for q in w['p']]
        for j,q in enumerate(w['k']):legs[q]+=(j>0)+(j<len(w['k'])-1);uses[q].append((i,j))
    same=lambda a,b:all(a[q]==b[q] for q in('name','h','link','one','f','b','mph','ring','tf','tb'))
    def through(q):
        """A point between two ways that differ in nothing."""
        u=uses[q]
        if legs[q]!=2:return False
        if len(u)==1:return True
        (i,a),(j,b)=u;A,B=ways[i],ways[j];return i!=j and same(A,B) and ((a==0)!=(b==0)) and not A['tf'] and not A['tb']
    lines=[];used=set()
    for i,w in enumerate(ways):
        cuts=[j for j,q in enumerate(w['k']) if j in(0,len(w['k'])-1) or legs[q]!=2]
        for a,b in zip(cuts,cuts[1:]):lines.append([i,a,b])
    start={};end={}
    for n,(i,a,b) in enumerate(lines):
        if a==0:start[i]=n
        if b==len(ways[i]['k'])-1:end[i]=n
    def grow(n):
        pts=[ways[lines[n][0]]['p'][lines[n][1]:lines[n][2]+1]];used.add(n);m=n
        while True:                                                             # on at the far end
            i,a,b=lines[m];q=ways[i]['k'][b]
            if not through(q) or b<len(ways[i]['k'])-1:break
            o=[u for u in uses[q] if u[0]!=i]
            if len(o)!=1 or o[0][1]!=0 or start[o[0][0]] in used:break
            m=start[o[0][0]];used.add(m);pts.append(ways[lines[m][0]]['p'][lines[m][1]+1:lines[m][2]+1])
        m=n
        while True:                                                             # and at the near end
            i,a,b=lines[m];q=ways[i]['k'][a]
            if not through(q) or a>0:break
            o=[u for u in uses[q] if u[0]!=i]
            if len(o)!=1 or o[0][1]==0 or end[o[0][0]] in used:break
            m=end[o[0][0]];used.add(m);pts.insert(0,ways[lines[m][0]]['p'][lines[m][1]:lines[m][2]])
        return ways[lines[n][0]],np.vstack(pts)
    segs=[grow(n) for n in range(len(lines)) if n not in used];nodes={};arms=collections.defaultdict(list)
    def node(q):return nodes.setdefault(key(q),len(nodes))
    # speed limits: the survey, then the town's zones, then the statute
    Z=json.load(open(T+'/src/town-speeds.json'))['zones'];zp=[];zv=[]
    for mph,_,xy in Z:
        q=even(np.reshape(np.array(xy,float),(-1,2)),8);zp.append(q);zv+= [mph]*len(q)
    zp=np.vstack(zp);zv=np.array(zv);homes=np.array([[b[0],b[1]] for b in M['buildings']],float);school=np.array([[b[0],b[1]] for b in M['buildings'] if re.search('elementary|middle school|high school|campus school',b[6],re.I)] or [[1e9,1e9]],float)
    E=[];names={'':0}
    for g,(w,p) in enumerate(segs):
        s=length(p);L=s[-1];mid=even(p,20);mph=w['mph'];C['limit from the survey']+=mph>0
        if not mph:
            d=np.hypot(*(mid[:,None]-zp[None]).transpose(2,0,1));near=d.min(1)<9
            if near.mean()>.6 and w['h']!='service':mph=int(np.median(zv[d.argmin(1)[near]]));C["limit from the town's zones"]+=1
            elif w['h']=='service':mph=15;C['service road, 15 mph (invented)']+=1
            elif w['h']=='motorway':mph=40 if w['link'] else 65;C['motorway, inferred']+=1
            else:
                n=(np.hypot(*(mid[:,None]-homes[None]).transpose(2,0,1))<61).sum(1).mean();mph=30 if n>=3 else 40;C[f'limit by statute (c. 90 s. 17), {mph} mph']+=1
        z=w['h'] not in('service','motorway') and (np.hypot(*(mid[:,None]-school[None]).transpose(2,0,1)).min(1)<110).any()
        A,B=node(p[0]),node(p[-1]);narrow=w['h']=='service' or w['n']==1
        for back in(0,1):
            n=w['b'] if back else w['f']
            if not n:continue
            e=Edge();e.i=len(E);e.seg=g;e.w=w;e.back=back;e.p=p[::-1] if back else p;e.L=L;e.a,e.b=(B,A) if back else (A,B);e.n=n;e.mph=mph;e.school=z;e.rank=RANK[w['h']]*2-(1 if w['link'] else 0);e.turn=(w['tb'] if back else w['tf']);e.turn=e.turn if len(e.turn)==n else []
            e.name=names.setdefault(w['name'],len(names));e.off=[(k-(n-1)/2)*WIDE for k in range(n)] if w['one'] else [(1.2 if narrow and n==1 else 1.7)+WIDE*k for k in range(n)];e.half=w['f']*WIDE/2 if w['one'] else (2.7 if narrow else 3.4)+WIDE*(max(w['f'],w['b'])-1)
            e.control=NONE;e.inferred=0;e.lamp=-1;e.axis=0;E.append(e)
        arms[A].append((g,0));arms[B].append((g,1))
    P=np.zeros((len(nodes),2))
    for k,i in nodes.items():P[i]=k[0]/10,k[1]/10
    byseg=collections.defaultdict(list)
    for e in E:byseg[e.seg].append(e)
    def out(g,end):
        """Direction of a street away from its end, over its first 9 m."""
        p=segs[g][1];p=p[::-1] if end else p;s=length(p);q=min(9,s[-1]);return unit((np.interp(q,s,p[:,0])-p[0,0],np.interp(q,s,p[:,1])-p[0,1]))
    trim=np.zeros((len(segs),2))
    for n,A in arms.items():
        for g,end in A:
            d=out(g,end);hw=byseg[g][0].half if byseg[g] else 3;need=1. if len(A)==2 else 3.;ring=segs[g][0]['ring']
            for h,e2 in A:
                if (h,e2)==(g,end):continue
                f=out(h,e2);c=d[0]*f[0]+d[1]*f[1];sn=abs(d[0]*f[1]-d[1]*f[0]);h2=byseg[h][0].half if byseg[h] else 3
                if len(A)==2:need=max(need,1+4*(1+c))
                elif c>-.93:need=max(need,min(15,(h2+hw*c)/max(sn,.25)+(1. if ring else 2.2)))
            if len(A)==1:need=5
            trim[g,end]=min(need,.42*length(segs[g][1])[-1])
    for e in E:t=trim[e.seg];e.ta,e.tb=(t[1],t[0]) if e.back else (t[0],t[1]);e.lane=[]
    # signs and signals: on which approach
    into=collections.defaultdict(list)
    for e in E:into[e.b].append(e)
    big=[n for n in arms if len(arms[n])>=3];bigs=set(big);lamp=[]
    pts=collections.defaultdict(list)
    for g,(w,p) in enumerate(segs):
        s=length(p)
        for j,q in enumerate(p):pts[key(q)].append((g,s[j],s[-1],w['flip']))
    allway=set()
    for _,x,y,t in S['points']:
        kind=dict(traffic_signals=SIGNAL,stop=STOP,give_way=YIELD).get(t.get('highway'))
        if kind is None:continue
        d=t.get('direction',t.get('traffic_signals:direction',''));k=key((x,y));n=nodes.get(k)
        if n in bigs:
            if kind==SIGNAL:lamp.append(n);C['signals at a junction point']+=1
            elif t.get('stop')=='all':allway.add(n)
            else:
                low=min(e.rank for e in into[n]);C['stop or yield sign at a junction point, given to the lesser street']+=1
                for e in into[n]:
                    if e.rank==low:e.control=kind
            continue
        hit=False
        for g,s,L,flip in pts.get(k,[]):
            for e in byseg[g]:
                to=L-s if not e.back else s;fw=(not e.back)!=flip
                if d in('forward','backward'):
                    if (d=='forward')!=fw:continue
                elif to>L-to and len(byseg[g])>1:continue
                if e.b not in bigs or to>(60 if kind==SIGNAL else 45):continue
                hit=True
                if kind==SIGNAL:lamp.append(e.b)
                else:
                    e.control=kind
                    if t.get('stop')=='all':allway.add(e.b)
        C[('signals','stop signs','','yield signs')[kind-1]+(' on an approach' if hit else ' that belong to no junction (a crossing or a lone sign)')]+=1
    for n in allway:
        for e in into[n]:e.control=ALLWAY
    group=[]                                                                    # signals within 45 m are one set of lamps
    for n in sorted(set(lamp)):
        for q in group:
            if any(np.hypot(*(P[n]-P[m]))<45 for m in q):q.append(n);break
        else:group.append([n])
    for k,q in enumerate(group):
        inside=lambda e:e.a in q and e.b in q and e.L<60
        A=[e for n in q for e in into[n] if not inside(e)];ref=None
        for e in sorted(A,key=lambda e:-e.rank):
            d=out(e.seg,0 if e.back else 1);a=math.atan2(d[1],d[0]);ref=a if ref is None else ref
            if e.rank==0:e.control=DRIVE;continue
            e.control=SIGNAL;e.lamp=k;e.axis=int(abs(math.cos(a-ref))<.707)
        for n in q:
            for e in into[n]:
                if inside(e):e.control=NONE;e.rank=max(e.rank,9)
    for n in big:
        I=into[n];R=[e for e in I if e.w['ring']]
        if any(e.control==SIGNAL for e in I):continue
        top=max(e.rank for e in I)
        for e in I:
            if e.control!=NONE:C['approaches with a mapped sign']+=1;continue
            if R:
                if not e.w['ring']:e.control=YIELD;e.inferred=1;C['yield into a rotary (c. 89 s. 8)']+=1
            elif e.rank==0 and top>0:e.control=DRIVE;C['driveway or private road: stop (driver\'s manual)']+=1
            elif e.w['link'] and top>e.rank:e.control=YIELD;e.inferred=1;C['ramp, yield (inferred)']+=1
            elif e.rank<top and top>=6 and e.rank<=4:e.control=STOP;e.inferred=1;C['side street into a bigger street, stop sign inferred']+=1
            else:C['approaches without a sign']+=1
    # lanes
    tracks=[];Track=collections.namedtuple('Track','p kind edge lane a b')         # kind: 0 a lane, 1..4 a way through a node (ahead, left, right, round)
    for e in E:
        s=e.L
        for k in range(e.n):e.lane.append(len(tracks));tracks.append(Track(cut(beside(e.p,e.off[k]),e.ta,1e9),0,e.i,k,-1,-1))
        for k,t in enumerate(e.lane):
            q=beside(cut(e.p,e.ta,e.L-e.tb),e.off[k]);tracks[t]=Track(q,0,e.i,k,-1,-1)
    outof=collections.defaultdict(list)
    for e in E:outof[e.a].append(e)
    con=collections.defaultdict(list)
    for n in arms:
        for e in into[n]:
            d=unit(np.subtract(*tracks[e.lane[0]].p[[-1,-2]]));ways_=[]
            for f in outof[n]:
                if f.seg==e.seg and len(arms[n])>1 and segs[e.seg][1].shape[0]>0 and f.a==n and e.b==n and f.back!=e.back:continue
                g=unit(np.subtract(*tracks[f.lane[0]].p[[1,0]]));a=math.atan2(d[0]*g[1]-d[1]*g[0],d[0]*g[0]+d[1]*g[1])
                if len(arms[n])==1:k=UTURN
                elif len(arms[n])==2:k=AHEAD
                elif abs(a)>2.75:continue
                else:k=AHEAD if abs(a)<.62 else RIGHT if a>0 else LEFT
                ways_.append([f,k,a])
            if len(arms[n])>2:                                                  # only one street is straight on
                st=[q for q in ways_ if q[1]==AHEAD]
                if len(st)>1:
                    best=min(st,key=lambda q:(abs(q[2])-.3*(q[0].name==e.name and e.name>0)))
                    for q in st:
                        if q is not best and abs(q[2])>.2:q[1]=RIGHT if q[2]>best[2] else LEFT
            kinds={q[1] for q in ways_}
            for f,k,a in ways_:
                m=e.n
                if e.turn:
                    want={AHEAD:'through',LEFT:'left',RIGHT:'right',UTURN:'left'}[k];ok=[i for i,x in enumerate(e.turn) if want in x.split(';') or want=='through' and x=='none' or want=='right' and i==m-1 and not any('right' in y for y in e.turn) or want=='left' and i==0 and not any('left' in y for y in e.turn)] or [0 if k==LEFT else m-1]
                elif k==LEFT:ok=[0]
                elif k==RIGHT:ok=[m-1]
                elif k==UTURN:ok=[0]
                else:ok=list(range(m))
                for i in ok:
                    if k==LEFT:j=min(i,f.n-1)
                    elif k==RIGHT:j=max(0,f.n-1-(m-1-i))
                    else:j=min(i,f.n-1) if f.n>=m or i<f.n else f.n-1
                    A,B=tracks[e.lane[i]].p,tracks[f.lane[j]].p;p0,p3=A[-1],B[0];u=np.array(unit(A[-1]-A[-2]));v=np.array(unit(B[1]-B[0]));c=np.hypot(*(p3-p0))
                    if k==UTURN:q=2.6;t=np.linspace(0,1,15)[:,None];o=np.array([-u[1],u[0]]);p1=p0+u*7+o*2.;p2=p3-v*7-o*1.
                    else:t=np.linspace(0,1,max(3,min(17,int(c/1.2)+2)))[:,None];p1=p0+u*c*.39;p2=p3-v*c*.39
                    if c<.02:continue
                    con[n].append(len(tracks));tracks.append(Track((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3,k+1,-1,0,e.lane[i],f.lane[j]))
    # which ways through a node touch each other, and where
    pairs=[]
    for n,I in con.items():
        if len(arms[n])<3:continue
        F={i:even(tracks[i].p,.8) for i in I};D={i:np.gradient(F[i],axis=0) for i in I};SL={i:length(F[i]) for i in I}
        for x,i in enumerate(I):
            for j in I[x+1:]:
                if tracks[i].a==tracks[j].a:continue                             # from the same lane: they follow each other
                far=np.hypot(*(F[i][:,None]-F[j][None]).transpose(2,0,1));wide=not (far<CAR).any();d=far<(BUS if wide else CAR)        # wide: only a bus or a lorry needs that much
                if not d.any():continue
                a=np.nonzero(d.any(1))[0];b=np.nonzero(d.any(0))[0];u=D[i][a].mean(0);v=D[j][b].mean(0);same_=tracks[i].b==tracks[j].b
                pairs.append((i,j,SL[i][a[0]],SL[i][a[-1]],SL[j][b[0]],SL[j][b[-1]],int(same_)+2*wide))
    # bays
    J=json.load(open(T+'/src/parking.json'))['spaces'];LS=[(t,i) for i,t in enumerate(tracks) if t.kind==0 and E[t.edge].w['h'] in('service','residential','unclassified','tertiary','living_street') and not E[t.edge].w['ring']]
    grid=collections.defaultdict(list)
    for t,i in LS:
        q=even(t.p,2.);s=length(q);d=np.gradient(q,axis=0)
        for a,b,c in zip(q,s,d):grid[int(a[0]//10),int(a[1]//10)].append((a[0],a[1],b,i,math.atan2(c[1],c[0]),s[-1]))
    bays=[]
    for _,_,_,x,y,h in J:
        best=None
        for gx in(-1,0,1):
            for gy in(-1,0,1):
                for a,b,s,i,th,L in grid.get((int(x//10)+gx,int(y//10)+gy),()):
                    d=math.hypot(a-x,b-y);side=-(x-a)*math.sin(th)+(y-b)*math.cos(th);al=(x-a)*math.cos(th)+(y-b)*math.sin(th)
                    if d<9.5 and abs(al)<1.2 and 1.8<abs(side) and 7<s<L-7:
                        c=d+(1.2 if side<0 else 0)
                        if best is None or c<best[0]:best=(c,i,s+al,side)
        if best:bays.append((x,y,h,best[1],best[2],best[3]))
    C['bays that a lane passes']+=len(bays);C['bays without a mapped lane beside them, not used']+=len(J)-len(bays)
    x0,x1=np.percentile(P[:,0],[0,100]);y0,y1=np.percentile(P[:,1],[0,100])
    gate=[n for n in arms if len(arms[n])==1 and any(e.rank>=5 for e in into[n]+outof[n])];C['ways out of the map']+=len(gate)
    print(len(segs),'streets',len(E),'directions',len(tracks),'tracks',sum(len(t.p) for t in tracks),'points',len(pairs),'crossing pairs',len(group),'sets of lamps',len(nodes),'nodes',f'{sum(t.p.shape[0] and length(t.p)[-1] for t in tracks if t.kind==0)/1000:.0f} km of lane')
    for k,v in C.items():print(f'  {v:6d} {k}')
    # write
    b=bytearray();I=lambda *v:b.extend(struct.pack(f'<{len(v)}i',*map(int,v)));H=lambda *v:b.extend(struct.pack(f'<{len(v)}H',*map(int,v)));U=lambda *v:b.extend(bytes(map(int,v)));cm=lambda v:int(round(v*100))
    I(len(nodes))
    for i in range(len(nodes)):I(cm(P[i,0]),cm(P[i,1]));U(min(255,len(arms[i])),i in set(gate) if len(arms[i])==1 else 0)
    I(len(E))
    for e in E:I(e.a,e.b,e.lane[0]);U(e.n,e.mph,e.rank,e.control,e.inferred,e.axis,int(e.w['ring'])|int(e.school)<<1|int(e.w['h']=='service')<<2|int(bool(e.w['one']))<<3);H(e.name,e.lamp+1,cm(e.half)//1)
    I(len(tracks))
    for t in tracks:
        U(t.kind);I(t.edge if t.kind==0 else t.a,t.lane if t.kind==0 else t.b);H(len(t.p));q=np.round(t.p*100).astype(int);I(*q[0]);d=np.diff(q,axis=0);assert abs(d).max()<2**31
        b.extend(d.astype('<i4').tobytes())
    I(len(pairs))
    for i,j,*v,s in pairs:I(i,j);H(*[cm(z)//1 for z in v]);U(s)
    I(len(group))
    for q in group:I(cm(P[q,0].mean()),cm(P[q,1].mean()))
    I(len(bays))
    for x,y,h,t,s,side in bays:I(cm(x),cm(y),round(h*1e4),t,cm(s),cm(side))
    # bus stops: the nearest lane that has the stop on its right
    V=json.load(open(T+'/src/transit.json'))['stops'];sg=collections.defaultdict(list)
    for i,t in enumerate(tracks):
        if t.kind==0 and E[t.edge].rank>0 and t.lane==E[t.edge].n-1:
            q=even(t.p,2.);s=length(q);d=np.gradient(q,axis=0)
            for a,m,c in zip(q,s,d):sg[int(a[0]//20),int(a[1]//20)].append((a[0],a[1],m,i,math.atan2(c[1],c[0]),s[-1]))
    halts=[]
    for v in V:
        x,y=v['x'],v['z'];best=None                                             # transit.json: z grows to the south, as y here
        for gx in(-1,0,1):
            for gy in(-1,0,1):
                for a,c,m,i,th,L in sg.get((int(x//20)+gx,int(y//20)+gy),()):
                    side=-(x-a)*math.sin(th)+(y-c)*math.cos(th);al=(x-a)*math.cos(th)+(y-c)*math.sin(th)
                    if abs(al)<1.3 and .5<side<12 and 14<m<L-2 and(best is None or side<best[0]):best=(side,i,m)
        if best:halts.append(best[1:])
    C['bus stops beside a lane']=len(halts);print('  ',len(halts),'of',len(V),'bus stops beside a lane');I(len(halts))
    for i,m in halts:I(i,cm(m))
    # kinds of vehicles: mass, power, brakes, wheelbase and steering from town/vehicles/specs.json; length, width and manners are ours
    X=json.load(open(T+'/town/vehicles/specs.json'))['vehicles'];K=[('sedan',4.8,1.85,1.9,2.2,2.3,.29),('hatchback',4.1,1.75,1.8,2.2,2.3,.16),('suv',4.7,1.9,1.8,2.2,2.2,.24),('pickup',5.8,2.,1.8,2.1,2.,.12),('van',5.9,2.05,1.5,2.,1.8,.07),('coupe',4.7,1.9,2.2,2.4,2.6,.03),('taxi',4.6,1.8,1.9,2.3,2.3,.02),('bus',12.2,2.55,1.,1.5,1.3,.03),('police',5.,2.,2.2,2.5,2.5,.006),('ambulance',6.8,2.3,1.6,2.1,1.8,.003),('fire_engine',9.5,2.5,1.1,1.8,1.5,.001)]
    I(len(K)+1)
    for n,L,W,a,d,lat,share in K:
        p=X[n]['physics'];q=n.encode();U(len(q));b.extend(q);wb=p['sockets'][0][2]-p['sockets'][2][2];b.extend(struct.pack('<10f',L,W,wb,a,d,7.5 if p['mass']<4000 else 6.,lat,(p['power'] or 130000)/p['mass'],(p['governor'] or 80) ,wb/math.tan(math.radians(p['steer_max']))));b.extend(struct.pack('<f',share))
    q=b'bicycle';U(len(q));b.extend(q);b.extend(struct.pack('<11f',1.8,.6,1.05,.8,1.8,4.,2.5,2.2,5.6,1.8,.03))      # not in specs.json: invented
    z=zlib.compressobj(9,zlib.DEFLATED,-15);d=z.compress(bytes(b))+z.flush();open(HERE+'/out/roads.bin','wb').write(b'R13L'+struct.pack('<iii',VERSION,len(b),len(d))+d);print('out/roads.bin',len(d)+16,'bytes, unpacked',len(b))
    return tracks,E,P,con,pairs,bays
if __name__=='__main__':main()
