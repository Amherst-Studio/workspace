"""The simulator: 10 steps a second, B worlds of 96 bodies in flat arrays. The same code feeds the rules, the planner used for
training and the network, so they see the same people, cars, walls and wishes. Angles: 0 east, growing towards south (y down);
'right' of a walker is +90 degrees."""
import math
import numpy as np
from ground import *
from life import *
N=96;DT=.1;LEN=2304;NC=36
RING=np.radians([0,18,-18,40,-40,65,-65,95,-95,130,-130,180]);REACH=5.
LOOK=dict(late=.5,early=.5,line=.35,kerb=1.2)                                               # s, s, m, m
PEOPLE,CARS=6,2
NAMES=['mask','near_x','near_y','far_x','far_y','speed','wish','lane','half','last_acc','last_turn','kerb','crossing','cross_left','end','patience']+[f'ring{round(math.degrees(a))}' for a in RING]+[f'p{i}_{c}' for i in range(PEOPLE) for c in('x','y','vx','vy','close','friend')]+[f'c{i}_{c}' for i in range(CARS) for c in('x','y','vx','vy','gap','risk')]
CH=len(NAMES)
wrap=lambda a:(a+np.pi)%(2*np.pi)-np.pi

class Yard:
    """Distance fields of one area, with a few invented posts (lamps, trees) at the edge of the walks."""
    def __init__(s,area,posts=1):
        s.g=g=Ground(area);s.t=Town(area);s.walk,s.lot=surfaces(g);wall=g.kind==BUILDING;s.posts=[]
        j=0
        for a,b,k,h,q,L in s.t.links:
            j+=1
            if k!=0 or h<1.1 or L<12:continue
            u=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
            for i in range(int(L/24)+1):
                at=(i+rnd(posts,j,i))*24
                if at>L-4 or at<4:continue
                p=np.array([np.interp(at,u,q[:,0]),np.interp(at,u,q[:,1])]);e=np.array([np.interp(at+1,u,q[:,0]),np.interp(at+1,u,q[:,1])])-p;e/=max(np.hypot(*e),1e-6);sd=1 if rnd(posts,j,i,1)<.5 else -1
                p=p+np.array([-e[1],e[0]])*sd*(h+.25);r,c=g.cell(*p)
                if g.kind[r,c] in(STREET,BUILDING) or np.hypot(*(s.t.N-p).T).min()<2.5 or np.hypot(*(s.t.xy-p).T).min()<2:continue
                wall[r,c]=True;s.posts.append(p)
        s.wall=wall;s.Dw=reach(wall,6);s.Ds=reach(g.kind==STREET,6)
        z=s.t.zebra;zm=np.zeros(g.kind.shape,bool)
        for a,b in z:
            u=np.linspace(0,1,int(np.hypot(*(b-a))/.25)+2)[:,None];q=a+(b-a)*u;zm[g.cell(q[:,0],q[:,1])]=True
        s.zeb=reach(zm,3)<=2.5
        # lanes for cars: every street both ways, points one metre apart, right-hand traffic
        s.lanes=[]
        for n,t,p in g.roads:
            u=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
            if u[-1]<60 or t==0 and u[-1]<120:continue
            w=np.arange(0,u[-1],1.);q=np.c_[np.interp(w,u,p[:,0]),np.interp(w,u,p[:,1])]
            for r in(q,q[::-1]):d=np.gradient(r,axis=0);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];s.lanes.append((t,(r+np.c_[-d[:,1],d[:,0]]*HALF[t]*.45).astype(np.float32),np.arctan2(d[:,1],d[:,0]).astype(np.float32)))
        m=max(len(l[1]) for l in s.lanes);s.LP=np.zeros((len(s.lanes),m,2),np.float32);s.LH=np.zeros((len(s.lanes),m),np.float32);s.LL=np.array([len(l[1]) for l in s.lanes])
        for i,(t,p,h) in enumerate(s.lanes):s.LP[i,:len(p)]=p;s.LH[i,:len(p)]=h;s.LP[i,len(p):]=p[-1]
        Z=[]                                                                                # where every lane meets the crossings, metres along it
        for t,p,h in s.lanes:
            c=[]
            for a,b in z:
                e=b-a;l=max(np.hypot(*e),.5);e=e/l;f=(p-a)@e;w=np.abs((p-a)@np.array([-e[1],e[0]]));ok=np.nonzero((f>-1)&(f<l+1)&(w<.8))[0]
                if len(ok):c.append(float(ok[w[ok].argmin()]))
            Z.append(sorted(c))
        s.LV=np.full(s.LP.shape[:2],99.,np.float32)                                         # speed for bends: 2.5 m/s2 sideways, not under 3 m/s, braking 2.5 m/s2 before them
        for i,(t,p,h) in enumerate(s.lanes):
            n=len(p);d=np.array([max((abs(wrap(h[min(k+o,n-1)]-h[max(k+o-6,0)])) for o in(0,3,6)),default=0) for k in range(n)]);v=np.maximum(np.sqrt(2.5*6/np.maximum(d,.02)),3.)
            for k in range(n-2,-1,-1):v[k]=min(v[k],math.sqrt(v[k+1]**2+5))
            s.LV[i,:n]=v
        s.LZ=np.full((len(Z),max(map(len,Z))+1),1e9,np.float32)
        for i,c in enumerate(Z):s.LZ[i,:len(c)]=c
        s.flow=np.array([[.25,1,1.6,2.2,2.6][l[0]] for l in s.lanes])
    def soft(s,F,x,y):
        """Field F between cell centres."""
        g=s.g;u=(x-g.x0)*2-.5;v=(y-g.y0)*2-.5;c=np.clip(np.floor(u).astype(np.int32),0,g.w-2);r=np.clip(np.floor(v).astype(np.int32),0,g.h-2);a=np.clip(u-c,0,1);b=np.clip(v-r,0,1);i=r*g.w+c;f=F.ravel()
        return (f[i]*(1-a)+f[i+1]*a)*(1-b)+(f[i+g.w]*(1-a)+f[i+g.w+1]*a)*b
    def rays(s,x,y,h,cross):
        """Metres to a wall, or to a street for people who are not crossing, in the 12 directions."""
        a=h[:,None]+RING;ca,sa=np.cos(a),np.sin(a);t=np.full(a.shape,.05,np.float32);g=s.g;fw,fs=s.Dw.ravel(),s.Ds.ravel();cr=cross[:,None]*9.
        for _ in range(7):
            c=np.clip(((x[:,None]+ca*t-g.x0)*2).astype(np.int32),0,g.w-1);r=np.clip(((y[:,None]+sa*t-g.y0)*2).astype(np.int32),0,g.h-1);i=r*g.w+c
            t=np.minimum(t+np.maximum(np.minimum(fw[i],fs[i]+cr)-.25,0),REACH)
        return t

class Sim:
    def __init__(s,yard,seeds,hour=11.8,focus=None,crowd=2400,radius=115.,look=True,care=True):
        s.look,s.care=look,care                                                             # people look for cars; drivers as in INTEGRATE.md (both False: as first delivered)
        s.y=yard;s.B=B=len(seeds);s.M=M=B*N;s.R=radius;s.seeds=seeds;z=lambda *k,t=np.float32:np.zeros((M,)+k,t)
        s.x,s.yy,s.h,s.v,s.off,s.acc,s.turn,s.pace=(z() for _ in range(8));s.sp=z();s.on=z(t=bool);s.sit=z(t=bool);s.stand=z(t=bool);s.party=[None]*M;s.mem=z(t=np.int32);s.gid=np.full(M,-1,np.int32);s.size=np.ones(M,np.int32);s.habit=z()
        s.RP=z(LEN,2);s.RH=z(LEN);s.RK=z(LEN,t=np.int8);s.RD=z(LEN);s.RS=z(LEN,t=np.int32);s.RE=z(LEN,t=np.int32);s.rn=np.ones(M,np.int32);s.ver=np.full(M,-1);s.tick=0;s.pend=z(t=bool);s.pau=z();s.w=np.repeat(np.arange(B),N);s.wait=z(t=bool);s.stuck=z();s.round=z();s.room=z()+9;s.born=np.zeros(M,np.int64);s.aside=z();s.serial=np.zeros(M,np.int64);s.count=0
        s.L=[Life(yard.t,sd,hour,crowd) for sd in seeds];s.F=np.array([s.busy(l) if focus is None else focus for l in s.L]);s.rng=np.random.default_rng([int(q)&M_ for q in seeds])
        for b in range(B):s.enter(b,True)
        s.cl=np.zeros((B,NC),np.int32);s.cs,s.cv,s.cm=(np.zeros((B,NC),np.float32) for _ in range(3));s.pol=np.zeros((B,NC),bool);s.cw=[]
        for b in range(B):
            d=np.hypot(yard.LP[...,0]-s.F[b,0],yard.LP[...,1]-s.F[b,1]);ok=np.arange(d.shape[1])<yard.LL[:,None];near=(d<max(radius,90)+30)&ok;near=near if near.any() else ok;s.cw.append((yard.flow*near.sum(1),near))
            for c in range(NC):s.car(b,c,True)
        s.carpos();s.events=[]
    def busy(s,l):
        w=np.array([p.route.p[int(p.s)] for p in l.P if p.state==l.WALK]);g=s.y.g;w=w[g.inside(w[:,0],w[:,1],130)];c=[(np.hypot(*(w-q).T)<100).sum() for q in w];o=np.argsort(c)[::-1][:max(1,len(c)//(1 if s.B>1 else 40))];return w[o[mix(l.seed,99)%len(o)]]
    def car(s,b,c,start):
        """A car enters: anywhere at the start, later at the end of a street or 140 m away from the player."""
        w,near=s.cw[b];l=int(s.rng.choice(len(w),p=w/w.sum()));i=np.nonzero(near[l])[0];s.cl[b,c]=l;s.cs[b,c]=s.rng.choice(i) if start else i[0]-s.rng.random()*60;s.cm[b,c]=8+4*s.rng.random();s.cv[b,c]=s.cm[b,c];s.pol[b,c]=s.rng.random()<.6
    def carpos(s):
        i=np.clip(s.cs,0,s.y.LL[s.cl]-1).astype(np.int32);j=np.minimum(i+1,s.y.LL[s.cl]-1);f=(np.clip(s.cs,0,None)-i)[...,None];s.cp=s.y.LP[s.cl,i]*(1-f)+s.y.LP[s.cl,j]*f;s.ch=s.y.LH[s.cl,i];s.con=s.cs>=0;s.cd=np.stack([np.cos(s.ch),np.sin(s.ch)],-1)
    # ---- bodies
    def put(s,b,p,snap):
        free=np.nonzero(~s.on[b*N:b*N+N]&~s.pend[b*N:b*N+N])[0]
        if len(free)<p.n:return False
        p.slots=[int(b*N+i) for i in free[:p.n]];k=p.key
        for j,i in enumerate(p.slots):
            late=j>0 and not snap and p.state==Life.WALK;s.on[i]=not late;s.pend[i]=late;s.party[i]=p;s.mem[i]=j;s.gid[i]=p.id;s.size[i]=p.n;s.pace[i]=p.pace;s.habit[i]=.45+.55*rnd(k,80);s.sit[i]=False;s.stand[i]=False;s.acc[i]=s.turn[i]=0;s.stuck[i]=0;s.round[i]=0;s.room[i]=9;s.wait[i]=False;s.aside[i]=0;s.count+=1;s.serial[i]=s.count;s.born[i]=s.tick
            if p.state==Life.WALK:
                s.load(i,p);q=0. if not snap else min(max(p.s-.95*j*(p.route.half[int(p.s)]<=.7+.36*(p.n-1)),0),p.route.n-1.01);s.sp[i]=q;a,d,hw,_=s.on_way(np.array([i]),np.array([q],np.float32));r=np.array([-d[0,1],d[0,0]]);o=s.lane(np.array([i]),hw)[0];s.x[i],s.yy[i]=a[0]+r*o;s.h[i]=math.atan2(d[0,1],d[0,0]);s.v[i]=p.pace if snap else .6
            else:s.seat(i,p);s.stand[i]=True;s.v[i]=0
        return True
    def seat(s,i,p):
        t=s.y.t;q=p.place;f=t.face[q];j=s.mem[i];e=t.xy[q]+np.array([-math.sin(f),math.cos(f)])*((j-(p.n-1)/2)*.65+(0 if t.type[q]=='bench' else (rnd(p.key,p.trip,81)-.5)*4))
        if t.type[q]=='bus' and s.y.soft(s.y.Dw,*e)<.6:e=t.xy[q]
        s.x[i],s.yy[i]=e;s.h[i]=f;s.sit[i]=t.type[q]=='bench'
    def load(s,i,p):
        r=p.route;n=min(r.n,LEN);s.RP[i,:n]=r.p[:n];s.RP[i,n:min(n+16,LEN)]=r.p[n-1];s.RH[i,:n]=r.half[:n];s.RK[i,:n]=r.kind[:n];s.RD[i,:n]=r.dk[:n];s.RS[i,:n]=np.minimum(r.cs[:n],n-1);s.RE[i,:n]=np.minimum(r.ce[:n],n-1);s.rn[i]=n;s.ver[i]=p.ver
    def drop(s,p):
        for i in p.slots:s.on[i]=s.pend[i]=False;s.party[i]=None;s.gid[i]=-1;s.ver[i]=-1;s.stand[i]=False
        p.slots=None
    def enter(s,b,start=False,born=()):
        """Hand out bodies: at the start to the nearest, later to people who come out of a door or walk in from far off."""
        L=s.L[b];C=[]
        for p in L.P:
            if p.slots is None and p.state!=L.IN:
                q=p.route.p[int(p.s)] if p.state==L.WALK else L.t.xy[p.place];d=math.hypot(q[0]-s.F[b,0],q[1]-s.F[b,1])
                if d<s.R and (start or d>s.R-25 or p in born or p.state==L.WALK and p.s<3):C.append((d if start else 0 if p in born else d,p.id))
        for d,i in sorted(C):
            p=L.P[i];q=p.route.p[int(p.s)] if p.state==L.WALK else L.t.xy[p.place];k=slice(b*N,b*N+N)
            if (np.hypot(s.x[k]-q[0],s.yy[k]-q[1])[s.on[k]]<(1.7 if s.tick else .9)).any():
                if p.state==L.WALK and p in born:p.s=0
                continue
            if s.look and p.state==L.WALK and p.route.dk[int(p.s)]<1.5:continue                     # nobody appears on a crossing
            s.put(b,p,start or p.s>3)
    # ---- the way
    def on_way(s,i,q):
        """Point, direction and half width of ways i at metres q."""
        n=s.rn[i];q=np.clip(q,0,n-1);a=np.minimum(q.astype(np.int32),np.maximum(n-2,0));f=(q-a)[:,None];b=np.minimum(a+1,n-1);A,B_=s.RP[i,a],s.RP[i,b];d=s.RP[i,np.minimum(a+2,n-1)]-s.RP[i,np.maximum(a-1,0)];l=np.hypot(d[:,0],d[:,1]);d=np.where(l[:,None]>.05,d/np.maximum(l,.05)[:,None],np.array([1.,0.],np.float32))
        return A*(1-f)+B_*f,d,s.RH[i,a],a
    def lane(s,i,hw):
        """Metres right of the middle where this body wants to walk."""
        n=s.size[i];wide=hw>.7+.36*(n-1);side=np.where(wide,(s.mem[i]-(n-1)/2)*.78,0.);room=np.maximum(hw-.4-np.where(wide,(n-1)*.39,0),0);o=np.where(room>1.2,np.minimum(room*.85,2.6)*(s.habit[i]*1.8-.75),np.minimum(room,.95)*s.habit[i])
        return side+np.where(s.aside[i]>0,np.maximum(np.minimum(room,2.),o),o)
    def wishes(s):
        """Everything the mover sees. Fills s.I (M x CH) and keeps the raw metres in s.raw."""
        M=s.M;al=np.arange(M);y=s.y;move=s.on&~s.stand
        for _ in range(2):                                                                  # follow the own way: nearest point just ahead
            q=s.sp[:,None]+np.array([-.4,0,.15,.3,.6,1.2],np.float32);q=np.clip(q,0,(s.rn-1)[:,None]);a=q.astype(np.int32);f=(q-a)[...,None];r=al[:,None];P=s.RP[r,a]*(1-f)+s.RP[r,np.minimum(a+1,s.rn[:,None]-1)]*f
            d=np.hypot(P[...,0]-s.x[:,None],P[...,1]-s.yy[:,None]);s.sp=np.where(move,q[al,d.argmin(1)],s.sp)
        p0,d0,hw,ia=s.on_way(al,s.sp);dk=s.RD[al,ia];cross=(s.RK[al,ia]==3)&move;ce=s.RE[al,ia];cs=s.RS[al,ia];left=(s.rn-1)-s.sp
        lat=(s.x-p0[:,0])*-d0[:,1]+(s.yy-p0[:,1])*d0[:,0];ln=s.lane(al,hw);rd=s.round;off=lat-ln-rd;go=(np.abs(rd)>.01)&(np.abs(off)>.5)          # round: metres aside to pass a car that stands on the crossing
        c,sn=np.cos(s.h),np.sin(s.h);loc=lambda dx,dy,c=c,sn=sn:(dx*c+dy*sn,-dx*sn+dy*c)
        def aim(ahead):
            q=np.where(go,s.sp+np.clip(s.room-1.75,-1,.3),s.sp+ahead);p,d,w,_=s.on_way(al,q);o=(s.lane(al,np.minimum(w,hw+.3))+rd)*np.maximum(np.clip((s.rn-1-q)/1.6,0,1),np.where(s.size>1,.8,.25));return loc(p[:,0]-d[:,1]*o-s.x,p[:,1]+d[:,0]*o-s.yy)
        nx,ny=aim(1.5+.8*s.v);fx,fy=aim(5+1.5*s.v)
        # wished speed: own pace, keep level with friends, slow into sharp bends and the last metres, nothing while standing about
        w=s.pace.copy();g=s.size>1
        if g.any():
            k=np.nonzero(g&move)[0];key=s.w[k]*100000+s.gid[k];u,inv=np.unique(key,return_inverse=True);file=hw[k]<=.7+.36*(s.size[k]-1);sp=s.sp[k]+np.where(file,s.mem[k]*.95,0);mean=np.bincount(inv,sp)/np.bincount(inv);w[k]*=np.clip(1+.45*(mean[inv]-sp),.45,1.28)
        w*=np.clip(.45+left/3,.4,1);s.aside=np.maximum(s.aside-DT,0);pz=s.pau>0;w=np.where(pz,np.where(np.abs(off)>.3,np.where(s.pau>2.,.5*s.pace,0),0),w);f=c*d0[:,0]+sn*d0[:,1];w=np.where((rd!=0)&(np.abs(off)>.5)&(f>.2),np.minimum(w,.25+np.sqrt(5*np.maximum(s.room-1.7,0))/np.maximum(f,.2)),w);s.pau=np.maximum(s.pau-DT,0)
        ring=y.rays(s.x,s.yy,s.h,cross);s.dw=y.soft(y.Dw,s.x,s.yy)-.25
        # people
        X=s.x.reshape(s.B,N);Y=s.yy.reshape(s.B,N);vx=(s.v*c).reshape(s.B,N);vy=(s.v*sn).reshape(s.B,N);on=s.on.reshape(s.B,N)
        dx=X[:,None,:]-X[:,:,None];dy=Y[:,None,:]-Y[:,:,None];D=np.sqrt(dx*dx+dy*dy);D[:,range(N),range(N)]=99;D=np.where(on[:,None,:]&on[:,:,None],D,99.);s.D=D
        ah=dx*c.reshape(s.B,N,1)+dy*sn.reshape(s.B,N,1);key=D*np.where(ah<-.2,1.7,1);o=np.argpartition(key,PEOPLE,2)[:,:,:PEOPLE];kk=np.take_along_axis(key,o,2);o=np.take_along_axis(o,np.argsort(kk,2),2);tk=lambda a:np.take_along_axis(a,o,2).reshape(M,PEOPLE)
        pd=tk(D);px,py=loc(tk(dx),tk(dy),c[:,None],sn[:,None]);bi=np.arange(s.B)[:,None,None];ux,uy=loc(vx[bi,o].reshape(M,PEOPLE)-(s.v*c)[:,None],vy[bi,o].reshape(M,PEOPLE)-(s.v*sn)[:,None],c[:,None],sn[:,None]);G=s.gid.reshape(s.B,N);fr=(G[bi,o].reshape(M,PEOPLE)==s.gid[:,None])&(pd<90);see=pd<8
        s.who=(o+np.arange(s.B)[:,None,None]*N).reshape(M,PEOPLE)
        # cars: when does each reach the line this body crosses, and when does the body reach that spot
        cx=s.cp[...,0][s.w]-s.x[:,None];cy=s.cp[...,1][s.w]-s.yy[:,None];cc,cn=s.cd[...,0][s.w],s.cd[...,1][s.w];cv=s.cv[s.w];cd=np.hypot(cx,cy);co=s.con[s.w]
        use=move&(ce>=0)&(dk<9);a=s.RP[al,np.maximum(cs,0)];b=s.RP[al,np.maximum(ce,0)];e=b-a;el=np.maximum(np.hypot(e[:,0],e[:,1]),.5);e=e/el[:,None]
        prog=np.where(cross,(s.x-a[:,0])*e[:,0]+(s.yy-a[:,1])*e[:,1] if s.look else s.sp-cs,-dk)[:,None];line=np.where(cross&(rd==0),lat,ln+rd) if s.look else np.zeros(M);a=a+np.stack([-e[:,1],e[:,0]],1)*line[:,None]      # the line really walked
        ax=a[:,0,None]-s.x[:,None]-cx;ay=a[:,1,None]-s.yy[:,None]-cy;det=cc*e[:,1,None]-cn*e[:,0,None];det=np.where(np.abs(det)<.25,1e9,det);u=(ax*e[:,1,None]-ay*e[:,0,None])/det;m=(ax*cn-ay*cc)/det
        hit=use[:,None]&co&(np.abs(det)<9)&(m>-1.5)&(m<el[:,None]+1.5)&(u>-2.5)&(u<80);me=prog;hit&=m-me>-1.2;ok=use[:,None]&co&(np.abs(det)<9)&(u<80)&(u>-14)&(m-me>-1.2)
        back=np.where(cross&(rd==0)&s.look,ln-lat,0)[:,None];w2=np.abs(back)>.5;z=u-np.clip(back,-3,3)/det;u1=np.where(w2,np.minimum(u,z),u);u2=np.where(w2,np.maximum(u,z),u)              # on the way back to the own line the whole strip counts
        tta=np.where((cv<.6)&(u>2.2),25.,np.maximum(u-2.2,0)/np.maximum(cv,.5));tta=np.where(w2&((u1<2.2)&(u2>-2.6)|(cv>=.6)),np.maximum(u1-2.2,0)/np.maximum(cv,.5),tta);tp=np.maximum(m-me-1.2,0)/np.maximum(s.pace,.8)[:,None];gap=np.where(hit,np.clip(tta-tp,-6,6),6.);bad=hit&(gap>-1.3)&(tta<14)
        sc=np.where(co,np.where(bad,gap,np.where(hit,20+tta,60+cd))+cd*.001,1e6);o2=np.argpartition(sc,CARS,1)[:,:CARS];o2=np.take_along_axis(o2,np.argsort(np.take_along_axis(sc,o2,1),1),1);t2=lambda a:np.take_along_axis(a,o2,1)
        kx,ky=loc(t2(cx),t2(cy),c[:,None],sn[:,None]);qx,qy=loc(t2(cv*cc),t2(cv*cn),c[:,None],sn[:,None]);kd=t2(cd);ks=(kd<45)&t2(co);kg=np.where(t2(bad),t2(gap),6.)
        s.danger=np.where(bad,gap,6.).min(1)
        # look(): stand at the kerb, or in the middle of the street, unless every lane ahead can be crossed before its car comes or after it has gone
        din=m-me-1.2;dout=m-me+1.2;pc=np.maximum(s.pace,.8)[:,None];tin=np.maximum(din,0)/pc;tout=dout/pc;rear=(u2+2.6)/np.maximum(cv,.5);wd=1.5+np.clip(.15*u,0,5);near=ok&(m>-wd)&(m<el[:,None]+wd)&(u2>-2.6);risk=near&(tta<14)&(tta<tout+LOOK['late'])&(rear>tin-LOOK['early'])
        far=(s.v**2/7)[:,None];soon=np.where(cross[:,None],din<LOOK['line']+far,(dk[:,None]<LOOK['kerb']+far)|(din<LOOK['line']+far));beside=(u1<2.9)&(m-me>.9)&s.look;inside=(risk&(din<=0)&~beside).any(1);s.halt=(risk&soon).any(1)&((risk&beside).any(1)|~inside) if s.look else np.zeros(M,bool);s.halt&=move;s.risk=risk
        # a car stands across the line: which lines are shut (3.1 m each way of its middle), and the nearest open one
        shut=ok&(cv<.3)&(m>-1.5)&(m<el[:,None]+1.5)&(m-me<3.6)&(u<14)&s.look;s.room=np.where(move,np.where(shut&(m-me>0),m-me,9.).min(1),s.room);goal=np.zeros(M)
        for i in np.nonzero(shut.any(1)&(cross|(dk<2.6)))[0]:
            j=np.nonzero(shut[i])[0][:8];p1=line[i]+(u[i,j]-3.1)*det[i,j];p2=line[i]+(u[i,j]+3.1)*det[i,j];lo,hi=np.minimum(p1,p2),np.maximum(p1,p2);best=1e9
            for to in[ln[i]]+[q for z in zip(lo,hi) for q in z]:
                q=abs(to-lat[i])+.3*abs(to)
                if abs(to)<=5.5 and not ((to>lo+.01)&(to<hi-.01)).any() and q<best:best=q;goal[i]=to-ln[i]
        s.round=np.where(move,goal,s.round)
        s.reason=((np.where(cross|(ce<0),9.,dk)<2.6)&(s.danger<5))|s.halt
        xl=np.where(cross,ce-s.sp,0);kerb=np.where(cross|(ce<0),9.,dk)
        s.raw=dict(nx=nx,ny=ny,fx=fx,fy=fy,w=w,lat=off,hw=hw,ring=ring,pd=pd,px=px,py=py,ux=ux,uy=uy,fr=fr,see=see,kerb=kerb,cross=cross,left=left,halt=s.halt,gap=kg,d0=d0,cx=kx,cy=ky,cvx=qx,cvy=qy,ks=ks)
        I=np.zeros((M,CH),np.float32);I[:,0]=move;I[:,1]=nx/3;I[:,2]=ny/3;I[:,3]=fx/8;I[:,4]=fy/8;I[:,5]=s.v/2;I[:,6]=w/2;I[:,7]=np.clip(off/2,-1.5,1.5);I[:,8]=np.minimum(hw,4)/4;I[:,9]=s.acc/3;I[:,10]=s.turn/3
        I[:,11]=np.clip(1-kerb/6,0,1);I[:,12]=cross;I[:,13]=np.clip(xl/14,0,1);I[:,14]=np.clip(1-left/6,0,1);I[:,15]=np.minimum(s.stuck/4,1);I[:,16:28]=1-ring/REACH
        P=np.stack([px/4,py/4,ux/2,uy/2,np.clip(1-pd/4,0,1),fr],2)*see[...,None];I[:,28:64]=P.reshape(M,-1);K=np.stack([kx/20,ky/20,qx/10,qy/10,kg/6,t2(bad)],2)*ks[...,None];I[:,64:76]=K.reshape(M,-1)
        np.clip(I,-3,3,out=I);I[~move]=0;s.I=I;s.move=move;return I
    # ---- one tick
    def step(s,acc,turn,yld):
        """acc m/s2, turn rad/s, yld > .5 = stand and wait."""
        m=s.move;st=yld>.5;a=np.where(st,-np.minimum(s.v/DT,3.5),np.clip(acc,-3.5,1.8));s.v=np.where(m,np.clip(s.v+a*DT,0,3.6),0).astype(np.float32);wm=1.1+1.7/np.maximum(s.v,.45);w=np.where(m,np.clip(turn,-wm,wm),0);w=np.where(s.v<.05,np.clip(w,-1.5,1.5),w)
        s.acc=np.where(m,a,0).astype(np.float32);s.turn=w.astype(np.float32);s.h=wrap(s.h+w*DT).astype(np.float32);s.wait=st&m
        s.x+=s.v*np.cos(s.h)*DT;s.yy+=s.v*np.sin(s.h)*DT
        # solid walls
        y=s.y;d=y.soft(y.Dw,s.x,s.yy)-.25;s.touch=m&(d<.2);i=np.nonzero(m&(d<.18))[0]
        if len(i):
            gx=y.soft(y.Dw,s.x[i]+.3,s.yy[i])-y.soft(y.Dw,s.x[i]-.3,s.yy[i]);gy=y.soft(y.Dw,s.x[i],s.yy[i]+.3)-y.soft(y.Dw,s.x[i],s.yy[i]-.3);l=np.maximum(np.hypot(gx,gy),.05);k=np.minimum(.18-d[i],.15);s.x[i]+=gx/l*k;s.yy[i]+=gy/l*k
        if s.look:                                                                          # a standing car is a wall
            i=np.nonzero(m&(s.raw['cross']|(s.raw['kerb']<2)))[0];w=s.w[i]
            for j in range(NC):
                x=s.x[i]-s.cp[w,j,0];q=s.yy[i]-s.cp[w,j,1];cc,cn=s.cd[w,j,0],s.cd[w,j,1];f=x*cc+q*cn;l=q*cc-x*cn;p=2.6-np.abs(f);r=1.1-np.abs(l);z=s.con[w,j]&(s.cv[w,j]<=.3)&(x*x+q*q<=12)&(p>0)&(r>0);r=np.where(z&(r<p),np.minimum(r,.15)*np.sign(l),0);p=np.where(z&(r==0),np.minimum(p,.15)*np.sign(f),0)
                s.x[i]+=(cc*p-cn*r).astype(np.float32);s.yy[i]+=(cn*p+cc*r).astype(np.float32)
        X=s.x.reshape(s.B,N);Y=s.yy.reshape(s.B,N);dx=X[:,None,:]-X[:,:,None];dy=Y[:,None,:]-Y[:,:,None];D=np.sqrt(dx*dx+dy*dy);on=s.on.reshape(s.B,N);D=np.where(on[:,None,:]&on[:,:,None],D,99.);D[:,range(N),range(N)]=99;s.D2=D
        b,i,j=np.nonzero(D<.36)
        if len(b):f=(D[b,i,j]-.36)/2/np.maximum(D[b,i,j],.05);k=b*N+i;mv=m[k];np.add.at(s.x,k,(dx[b,i,j]*f*mv).astype(np.float32));np.add.at(s.yy,k,(dy[b,i,j]*f*mv).astype(np.float32))
        for i in np.nonzero(s.pend)[0]:                                                      # the next friend steps out when the door is free
            b=i//N;k=slice(b*N,b*N+N);p=s.party[i]
            if not (np.hypot(s.x[k]-s.x[i],s.yy[k]-s.yy[i])[s.on[k]&(s.gid[k]!=p.id)]<1.7).any() and not (np.hypot(s.x[k]-s.x[i],s.yy[k]-s.yy[i])[s.on[k]]<.95).any():s.on[i]=True;s.pend[i]=False;s.v[i]=.6;s.born[i]=s.tick
            elif not any(s.on[j] for j in p.slots if s.party[j] is p):s.on[i]=True;s.pend[i]=False
        s.stuck=np.where(m&(s.v<.25)&(s.pau<=0)&~s.reason,s.stuck+DT,np.maximum(s.stuck-3*DT,0)).astype(np.float32)
        s.drive();s.tick+=1;s.arrive()
        if s.tick%10==0:s.second()
    def drive(s):
        dv=np.where(s.cv<s.cm,1.6,-1.5)*DT;sm=(s.cl[:,:,None]==s.cl[:,None,:]);ga=s.cs[:,None,:]-s.cs[:,:,None];ga=np.where(sm&(ga>0),ga,999.).min(2)-5.5;lim=np.sqrt(np.maximum(2*3.*(ga-2),0))
        if s.care:lim=np.minimum(lim,np.maximum(s.y.LV[s.cl,np.clip(s.cs,0,s.y.LL[s.cl]-1).astype(np.int32)],s.cv-3*DT))
        if s.care:                                                                          # keep crossings free: drive onto one only if the car ahead leaves room behind it
            lz=s.y.LZ[s.cl];d=lz-s.cs[...,None];d=np.where(d>3.4,d,1e9).min(2);k=(ga+5.5<d+7.5)&(d<60);j=np.where(sm&(s.cs[:,None,:]>s.cs[:,:,None]),s.cs[:,None,:],1e9).argmin(2);k&=np.take_along_axis(s.cv,j,1)<3;lim=np.where(k,np.minimum(lim,np.sqrt(np.maximum(6*(d-4.2),0))),lim)
        X=s.x.reshape(s.B,1,N)-s.cp[...,0,None];Y=s.yy.reshape(s.B,1,N)-s.cp[...,1,None];f=X*s.cd[...,0,None]+Y*s.cd[...,1,None];l=-X*s.cd[...,1,None]+Y*s.cd[...,0,None]
        g=s.y.g;r,c=g.cell(s.x,s.yy);road=(s.on&(g.kind[r,c]==STREET)).reshape(s.B,1,N);wt=(s.wait&(s.raw['kerb']<1.6)).reshape(s.B,1,N)&s.pol[...,None]&(f-3>s.cv[...,None]**2/5)
        lv=((-np.cos(s.h)*s.v).reshape(s.B,1,N)*s.cd[...,1,None]+(np.sin(s.h)*s.v).reshape(s.B,1,N)*s.cd[...,0,None])*np.sign(l);v_=s.cv[...,None];on=road&((np.abs(l)<2.1)|(np.abs(l)<7)&(lv<-.3)&((f>v_**2/9+3.5)|s.care&(v_<1.5)));on|=s.care&(s.on.reshape(s.B,1,N)&(np.abs(l)<1.5));f=np.where((f>0)&(on|wt&(np.abs(l)<4.5)),f,999.).min(2)-5
        if s.care:f=np.where((f>d-4.2)&(f<d+3.7),d-4.2,f)                                    # stop at the line, not beside the first of several people
        s.forman=f;need=np.where(f<900,s.cv**2/(2*np.maximum(f,.3)),0);br=(need>2.2)|(f<1.2);dv=np.where(br,-np.minimum(np.maximum(need*1.15,2.5),7.5)*DT,dv);dv=np.where((f<40)&~br,np.minimum(dv,0),dv)
        s.cv=np.clip(np.minimum(s.cv+dv,np.maximum(lim,s.cv-7*DT)),0,None).astype(np.float32);old=s.cs;s.cs=s.cs+s.cv*DT
        if s.care:                                                                          # turning in from another street: at most 4 m/s, and only when the first metres are free
            for b,c in zip(*np.nonzero((old<0)&(s.cs>=0))):
                l=s.cl[b,c];p=s.y.LP[l,0];d=np.array([np.cos(s.y.LH[l,0]),np.sin(s.y.LH[l,0])]);k=slice(b*N,b*N+N);X=s.x[k]-p[0];Y=s.yy[k]-p[1];f=X*d[0]+Y*d[1];w=np.abs(-X*d[1]+Y*d[0]);o=(s.cs[b]>=0)&(np.arange(NC)!=c)
                if (s.on[k]&(f>-4)&(f<11)&(w<5)).any() or (np.hypot(*(s.cp[b]-p).T)[o]<9).any():s.cs[b,c]=-.01;s.cv[b,c]=0
                else:s.cv[b,c]=min(s.cv[b,c],4.)
        for b,c in zip(*np.nonzero(s.cs>=s.y.LL[s.cl]-1)):s.car(b,c,False)
        s.carpos()
    def arrive(s):
        e=s.RP[np.arange(s.M),s.rn-1];d=np.hypot(e[:,0]-s.x,e[:,1]-s.yy);left=s.rn-1-s.sp
        for i in np.nonzero(s.move&(left<2.4)&((d<1.05)|(left<.9)&(d<1.8)))[0]:
            p=s.party[i]
            if p is None or s.stand[i] or not s.on[i]:continue
            L=s.L[s.w[i]];ty=L.t.type[p.route.to]
            if ty in('bench','bus'):                                                       # they stay in sight
                s.stand[i]=True;s.v[i]=0;q=p.place;p.place=p.route.to;x0=s.x[i],s.yy[i];s.seat(i,p);p.place=q
                if ty=='bus':s.x[i],s.yy[i]=x0
                if all(s.stand[j] or not s.on[j] and not s.pend[j] for j in p.slots):L.arrive(p);s.events.append((s.tick,int(s.w[i]),p.id,'there'))
            else:
                s.on[i]=False;s.party[i]=None;s.gid[i]=-1;s.stand[i]=False
                if not any(s.party[j] is p for j in p.slots):p.slots=None;L.arrive(p);s.events.append((s.tick,int(s.w[i]),p.id,'there'))
    def second(s):
        for b,L in enumerate(s.L):
            for i in range(b*N,b*N+N):
                p=s.party[i]
                if p is None:continue
                if p.state==L.WALK and not s.stand[i] and s.on[i]:
                    if s.mem[i]==0 or s.party[p.slots[0]] is not p or not s.on[p.slots[0]]:p.s=float(s.sp[i])
            born=L.second();now=L.now
            for p in born:
                if p.slots is not None:
                    for i in p.slots:
                        if s.party[i] is p and s.on[i]:s.stand[i]=s.sit[i]=False;s.load(i,p);s.sp[i]=0;s.v[i]=.3
            k=slice(b*N,b*N+N);D=s.D2[b]
            for i in range(b*N,b*N+N):
                p=s.party[i]
                if p is None:continue
                if p.state==L.WALK:
                    if s.ver[i]!=p.ver and not s.stand[i]:                              # a new way: find the own place on it again
                        s.load(i,p);q=int(s.sp[i]);u=np.arange(max(0,q-14),min(p.route.n,LEN,q+8));s.sp[i]=u[np.hypot(*(s.RP[i,u]-[s.x[i],s.yy[i]]).T).argmin()] if len(u) else 0
                    if p.pause>now and s.pau[i]<=0:s.pau[i]=(p.pause-now)*60;s.aside[i]=s.pau[i]
                    if i==p.slots[0] and p.kind not in('jogger',) and now-p.chat>4 and p.pause<now:         # someone they know
                        for j in np.nonzero(D[i-b*N]<3.2)[0]:
                            q=s.party[b*N+j]
                            if q is None or q is p or q.kind=='jogger' or q.state!=L.WALK or now-q.chat<4 or q.pause>now:continue
                            if rnd(p.key,q.key,90)<.05 and L.calm(p) and L.calm(q):
                                t=now+(10+35*rnd(p.key,q.key,91))/60
                                for z in(p,q):z.pause=t;z.note='chat';z.chat=t
                                break
                if math.hypot(s.x[i]-s.F[b,0],s.yy[i]-s.F[b,1])>s.R+12 and p.slots:s.drop(p)
            s.enter(b,born=born)
M_=0xffffffff

RULE=dict(need=.74,look=3.3,bend=4.88,creep=.03,gapk=.74,tau=.11,gain=.92,wall=3.37,wallk=.74,slow=.18,right=.02,brake=.3,gap=.36)      # found by search over 8 worlds (seeds 501-504)
def rules(s,k=RULE):
    """Graph with simple avoidance: walk to the point ahead; if someone will be too near within 3 s, bend past them (to the right when
    in doubt) and ease off; keep a distance behind slower people; bend away from walls; wait at the kerb for cars."""
    r=s.raw;want=np.arctan2(r['ny'],r['nx']);v=s.v;px,py,ux,uy=r['px'],r['py'],r['ux'],r['uy']
    uu=np.maximum(ux*ux+uy*uy,1e-3);t=np.clip(-(px*ux+py*uy)/uu,0,k['look']);mx,my=px+ux*t,py+uy*t;md=np.hypot(mx,my);need=np.where(r['fr'],.52,k['need'])
    risk=np.where(r['see']&(px>-.25),np.clip((need-md)/need,0,1)*np.clip(1.2-t/k['look'],0,1),0);tight=np.abs(my)<k['right'];side=np.where(my>0,-1.,1.);side=np.where(tight,np.where(ux<-.6*v[:,None]-.3,1.,np.where(py>0,-1.,1.)),side)
    bend=(risk*side).sum(1)*k['bend'];w=r['w']*(1-k['brake']*np.minimum(risk.max(1)*(t<1.2).any(1),1))
    front=r['see']&(px>0)&(px<2)&(np.abs(py)<.42);same=ux+v[:,None]>.25;lead=np.where(front&same,np.maximum(ux+v[:,None],0)+(px-.8)*k['gapk'],9.).min(1);w=np.minimum(w,np.maximum(lead,0));stop=(front&~same&(px<.62)).any(1);w=np.where(stop,np.minimum(w,.25),w)
    R=r['ring'];lf=np.minimum(np.minimum(R[:,2],R[:,4]),R[:,6]*1.3);rt=np.minimum(np.minimum(R[:,1],R[:,3]),R[:,5]*1.3);near=np.clip(1-np.minimum(lf,rt)/k['wall'],0,1);bend+=np.where(lf<rt,1,-1)*near*k['wallk'];w=np.where(R[:,0]<.6,np.minimum(w,.5),w)
    go=r['w']>.05;w=np.where(s.stuck>2.5,np.maximum(w,.55),w);w=np.where(go,np.maximum(w*np.clip(1.15-np.abs(want)*k['slow'],.25,1),np.minimum(k['creep'],r['w'])*(lead>.2)),w)
    wait=(r['halt'] if s.look else (r['kerb']<1.4)&(r['gap'].min(1)<k['gap']))|~go;return np.clip((w-v)/k['tau'],-3.5,1.8),np.clip(k['gain']*wrap(want+np.clip(bend,-1.2,1.2)),-3,3),wait.astype(float)

class Meter:
    """The measures of check.py for one simulator (first world only is fine for B=1)."""
    def __init__(s,sim):
        s.s=sim;M=sim.M;s.km=0.;s.on=0.;s.pp=s.wall=s.street=s.car=0;s.idle=0.;s.time=0.;s.was=np.zeros((sim.B,N,N),bool);s.wt=np.zeros(M,bool);s.st=np.zeros(M,bool);s.ct=np.zeros(M,bool);s.hist=[];s.turns=[];s.trail={};s.jerk=0.;s.n=0;s.near=0;s.nw=np.zeros((sim.B,N,N),bool);s.lost=set();s.way=s.gone=0.;s.sp0=sim.sp.copy();s.v0=sim.ver.copy();s.s0=sim.serial.copy();s.bunch=0.;s.dv=0.;s.ev0=len(sim.events);s.slot=0;s.waits=0.
    def tick(s):
        q=s.s;m=q.move&q.on;ds=q.v*DT*m;s.km+=ds.sum()/1000;g=q.y.g;r,c=g.cell(q.x,q.yy);k=g.kind[r,c];z=q.y.zeb[r,c];s.on+=(ds*(q.y.walk[r,c]|(k==STREET)&z)).sum()/1000
        A=(q.D2<.42)&(np.arange(N)[:,None]<np.arange(N));s.pp+=int((A&~s.was).sum());s.was=(q.D2<.5)&(np.arange(N)[:,None]<np.arange(N))&(A|s.was)
        s.wall+=int((q.touch&~s.wt).sum());s.wt=q.touch;st=m&(k==STREET)&~z&(q.v>.1);s.street+=int((st&~s.st).sum());s.st=st|s.st&m&(k==STREET)
        reason=(q.pau>0)|(q.aside>0);cw=q.reason;mv=m&~reason;s.idle+=float((mv&~cw&(q.v<.15)).sum()*DT);s.waits+=float((mv&cw&(q.v<.15)).sum()*DT);s.time+=m.sum()*DT;s.slot+=q.on.sum()/q.B;s.n+=1
        X=q.x.reshape(q.B,N,1)-q.cp[:,None,:,0];Y=q.yy.reshape(q.B,N,1)-q.cp[:,None,:,1];a=X*q.cd[:,None,:,0]+Y*q.cd[:,None,:,1];l=np.abs(-X*q.cd[:,None,:,1]+Y*q.cd[:,None,:,0]);ch=((np.abs(a)<2.4)&(l<1.1)&(q.cv>.5)[:,None,:]&q.con[:,None,:]).any(2).ravel()&m;s.car+=int((ch&~s.ct).sum());s.ct=ch
        up=np.arange(N)[:,None]<np.arange(N);G=q.gid.reshape(q.B,N);V=np.stack([q.v*np.cos(q.h),q.v*np.sin(q.h)],-1).reshape(q.B,N,2);rel=np.hypot(*np.moveaxis(V[:,:,None]-V[:,None],-1,0))
        nm=(q.D2<.6)&up&(G[:,:,None]!=G[:,None,:])&(rel>.8);s.near+=int((nm&~s.nw).sum());s.nw=nm|s.nw&(q.D2<.9)                 # near miss: strangers within .6 m, passing at more than .8 m/s
        s.lost|=set(q.serial[m&(q.stuck>8)].tolist());same=m&(q.serial==s.s0)&(q.ver==s.v0);g=np.clip(q.sp-s.sp0,-1,1);k=same&(q.rn>3);s.gone+=float(g[k].sum());s.way+=float(ds[k].sum());s.sp0=q.sp.copy();s.v0=q.ver.copy();s.s0=q.serial.copy()
        door=m&((q.rn-1-q.sp<3)|(q.sp<3))&(q.rn>3);s.bunch+=float((door&(((q.D2<1.)&(G[:,:,None]!=G[:,None,:])).sum(2).ravel()>=2)).sum()*DT);s.dv+=float(np.abs(q.acc[m]).sum()*DT)
        s.jerk+=float((np.abs(q.turn)*(m&(q.v>.3))).sum()*DT);s.hist.append((q.h.copy(),m&(q.v>.3),q.serial.copy()))
        if len(s.hist)>5:h,o,sr=s.hist.pop(0);k=o&m&(q.v>.3)&(sr==q.serial);s.turns.append(np.degrees(np.abs(wrap(q.h-h)))[k])
        if s.n%5==0:
            for i in np.nonzero(m)[0]:
                p=q.party[i]
                if p is not None and q.mem[i]==0:s.trail.setdefault((q.w[i],p.id),[]).append((s.n,q.x[i],q.yy[i]))
    def result(s):
        t=np.concatenate(s.turns);again=0;far=0
        for tr in s.trail.values():
            a=np.array(tr);c=np.floor(a[:,1:]/3).astype(int);seen={};back=0
            for (n,_,_),k in zip(a,map(tuple,c)):
                if k in seen and n-seen[k][1]>300:back+=1;seen[k]=(seen[k][0],seen[k][1])
                elif k not in seen:seen[k]=(n,n)
                else:seen[k]=(seen[k][0],n)
            far+=len(a)>=60;again+=len(a)>=60 and back>.3*len(a)
        K=max(s.km,1e-6);h=s.time/3600;return dict(km=round(s.km,2),bumps_h=round(s.pp/h,2),near_h=round(s.near/h,2),stuck=len(s.lost),detour=round(100*(s.way/s.gone-1),2) if s.gone>50 else float('nan'),bunch_h=round(s.bunch/h,2),pace=round(s.dv/K/1000,3),contacts_km=round(s.pp/K,2),walls_km=round(s.wall/K,2),idle_s_per_h=round(s.idle/s.time*3600,1),car_wait_s_per_h=round(s.waits/s.time*3600,1),trips=len(s.s.events)-s.ev0,on_walks=round(100*s.on/K,1),street_km=round(s.street/K,2),turn999=round(float(np.percentile(t,99.9)),1),over90_km=round(int((t>90).sum())/5/K,2),turning=round(math.degrees(s.jerk)/K/1000,2),cars=s.car,people=len(s.trail),long=int(far),repeat=int(again),bodies=round(s.slot/s.n,1),speed=round(K*1000/s.time,2))
def run(sim,mover,ticks,meter=None,each=None):
    for _ in range(ticks):
        sim.wishes();a=mover(sim);sim.step(*a)
        if meter:meter.tick()
        if each:each(sim)
    return meter
