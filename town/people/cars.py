"""Who runs into whom: every touch between a person and a moving car, with where, how fast, and who could still have avoided it.
python3 cars.py [first seed] [seeds per area] [rules|network|random] [both|before|people|cars]     which fixes are on"""
import sys,os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import multiprocessing as mp,collections
import numpy as np
from sim import *
AREAS=['downtown','umass-core'];BACK=80                                       # ticks looked back
def watch(z):
    area,seed,who,ticks,fix=z;Y=Yard(area);K=dict(look=fix in('both','people'),care=fix in('both','cars'))
    if who=='random':
        from walk0 import Wander,wander;S=Wander(Y,[seed],**K);mv=wander
    else:
        S=Sim(Y,[seed],**K);mv=rules
        if who=='network':import net;mv=net.mover(net.read())
    run(S,mv,100);H=[];out=[];was=np.zeros((N,NC),bool);on0=np.zeros(N,bool);cr=0;tm=0.;stop=0.;kerb=0.;km=0.;g=Y.g;enter=np.full(N,-10**6);egap=np.full(N,99.);C=np.stack([Y.t.xy[i] for i in range(len(Y.t.type)) if Y.t.type[i]=='car'] or [np.array([1e9,1e9])])
    for t in range(ticks):
        S.wishes();A=mv(S);w=S.raw['w'].copy();dn=S.danger.copy();S.step(*A);r,c=g.cell(S.x,S.yy);st=S.move&S.on&(g.kind[r,c]==STREET);z=Y.zeb[r,c]
        new=st&~on0;cr+=int((new&z).sum());enter[new]=t;egap[new]=dn[new];tm+=(S.move&S.on).sum()*DT;stop+=(st&(S.v<.15)).sum()*DT;on0=st;kerb+=(S.move&S.reason&(S.v<.15)&~st).sum()*DT;km+=(S.v*S.move).sum()*DT/1000
        H.append((S.x.copy(),S.yy.copy(),S.v.copy(),S.cp[0].copy(),S.cv[0].copy(),S.h.copy(),S.cs[0].copy(),S.cl[0].copy(),w,dn,st.copy(),S.pau.copy(),S.serial.copy()));H=H[-BACK:]
        X=S.x[:,None]-S.cp[0,None,:,0];Q=S.yy[:,None]-S.cp[0,None,:,1];a=X*S.cd[0,None,:,0]+Q*S.cd[0,None,:,1];l=-X*S.cd[0,None,:,1]+Q*S.cd[0,None,:,0]
        hit=(np.abs(a)<2.4)&(np.abs(l)<1.1)&(S.cv[0]>.5)&S.con[0]&(S.move&S.on)[:,None]
        for i,j in np.argwhere(hit&~was):
            # last chance: the last moment at which stopping (car 6 m/s2, person 3.5 m/s2) would have prevented this touch
            pc=cc=-1.;k0=len(H)-1
            for k in range(k0,-1,-1):
                h=H[k]
                if h[7][j]!=S.cl[0,j] or h[6][j]>S.cs[0,j] or h[12][i]!=S.serial[i]:break
                d=np.array([np.cos(S.ch[0,j]),np.sin(S.ch[0,j])]);ahead=(S.x[i]-h[3][j,0])*d[0]+(S.yy[i]-h[3][j,1])*d[1]-2.4;pl=-(h[0][i]-S.cp[0,j,0])*d[1]+(h[1][i]-S.cp[0,j,1])*d[0]
                if cc<0 and h[4][j]**2/12<ahead:cc=(k0-k)*DT
                if pc<0 and abs(pl)-h[2][i]**2/7>1.1:pc=(k0-k)*DT
                if cc>=0 and pc>=0:break
            where='crossing' if st[i] and z[i] else 'street, no crossing' if st[i] else 'beside the street'
            out.append(dict(area=area,seed=seed,t=t,i=int(i),car=int(j),where=where,side=abs(a[i,j])<2.,front=bool(a[i,j]>1.7),carv=float(S.cv[0,j]),v=float(S.v[i]),on=(t-enter[i])*DT if st[i] else -1.,gap=float(egap[i]) if st[i] else 99.,person=pc,brake=cc,cs=float(S.cs[0,j]),wish=float(w[i]),group=int(S.size[i]),pau=float(S.pau[i]),lot=bool(np.hypot(*(C-[S.x[i],S.yy[i]]).T).min()<6),old=float(min(H[max(0,len(H)-20)][4][j],99)),x=float(S.x[i]),y=float(S.yy[i]),lat=float(l[i,j]),along=float(a[i,j])))
        was=hit|was&(np.abs(a)<4)&(np.abs(l)<2)
    return out,cr,tm,stop,kerb,len(S.events),km
def table(R,cr,tm,stop,kerb,trips,km):
    n=len(R);print(f'{n} touches, {cr} crossings: {1000*n/max(cr,1):.1f} per 1000 crossings, {3600*n/tm:.2f} per person-hour; standing on the street {3600*stop/tm:.1f} s, waiting at the kerb {3600*kerb/tm:.0f} s per person-hour; {trips} trips, {1000*km/tm:.2f} m/s')
    if not n:return
    sh=lambda f:dict(collections.Counter(map(f,R)).most_common())
    print('  where:',sh(lambda q:q['where']),'\n  part of the car:',sh(lambda q:'front' if q['front'] else 'side'))
    print('  car speed, m/s:',sh(lambda q:'0.5-2' if q['carv']<2 else '2-5' if q['carv']<5 else 'over 5'),' person:',sh(lambda q:'stands' if q['v']<.2 else 'walks'))
    print('  last chance:',sh(lambda q:'nobody within 8 s' if q['person']<0 and q['brake']<0 else 'person' if q['brake']<0 or 0<=q['person']<q['brake'] else 'car'))
    print('  on the street for:',sh(lambda q:'not on it' if q['on']<0 else 'under 1 s' if q['on']<1 else '1-3 s' if q['on']<3 else 'longer'),' gap when stepping out:',sh(lambda q:'-' if q['on']<0 else 'free' if q['gap']>=6 else 'over .36 s' if q['gap']>.36 else 'too small'),' friends:',sh(lambda q:q['group']))
if __name__=='__main__':
    a=sys.argv[1:]+[None]*4;s0=int(a[0] or 711);n=int(a[1] or 4);who=a[2] or 'rules';fix=a[3] or 'both'
    with mp.Pool(4) as p:R=p.map(watch,[(x,s,who,6000,fix) for x in AREAS for s in range(s0,s0+n)],1)
    for k,x in enumerate(AREAS):
        r=R[k*n:k*n+n];print(x,who,fix);table(sum((q[0] for q in r),[]),*(sum(q[j] for q in r) for j in range(1,7)))
    if '-v' in sys.argv:
        for q in R:
            for e in q[0][:12]:print({k:(round(v,2) if isinstance(v,float) else v) for k,v in e.items()})
