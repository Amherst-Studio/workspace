"""python3 check.py [seeds per area, default 1]      numpy only; about a minute on 4 cores.
96 people, 10 simulated minutes, downtown and central UMass: today's random walk (a copy), the graph with simple rules, the network.
The first 10 seconds are not counted (cars and people are dropped in at random). The seeds here (1 to 99) are never used in training, which starts at 1,000,000. Also checks files, sizes, walls, the 16-bit network,
the 20 test pairs and a whole simulated day of trips for repeated ways."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,time,math,json,hashlib,multiprocessing as mp
import numpy as np
from sim import *;from net import *;from walk0 import Wander,wander
MIN=10;WAYS=dict(random=(Wander,lambda:wander),rules=(Sim,lambda:rules),network=(Sim,lambda:mover(read())),network16=(Sim,lambda:mover(read(),True)))
ROWS=[('km','km walked','.1f'),('contacts_km','person-person contacts / km','.2f'),('bumps_h','bumps / person-hour','.2f'),('near_h','near misses with strangers (under 0.6 m) / person-hour','.2f'),('walls_km','wall contacts / km','.2f'),('cars','touched by a moving car','.0f'),('street_km','street entered away from a crossing / km','.2f'),
 ('idle_s_per_h','standing without a reason, s / person-hour','.1f'),('stuck','people stuck for more than 8 s','.0f'),('bunch_h','bunching at a door or stop, s / person-hour','.2f'),('car_wait_s_per_h','waiting for a car at the kerb, s / person-hour','.0f'),('detour','walked further than the own way, %','.1f'),('trips','trips finished','.0f'),
 ('on_walks','on walks, paths and crossings, %','.0f'),('turn999','sharpest turns in half a second (99.9 %), degrees','.0f'),('turning','turning, degrees / m','.1f'),('pace','changes of pace, m/s per metre','.3f'),('speed','speed, m/s','.2f'),('long','people followed for 30 s or more','.0f'),('repeat','of these, people who go over their own steps','.0f')]
# measures that decide; fixed before the test scenes were looked at
MAIN=['contacts_km','near_h','walls_km','cars','street_km','idle_s_per_h','stuck'];LOOK=['bunch_h','trips','on_walks','turn999','turning','pace'];MORE={'trips','on_walks'}
def job(z):
    kind,area,what,seed=z;t=time.time()
    if kind=='sim':
        c,f=WAYS[what];S=c(Yard(area),[seed]);run(S,f(),100);m=run(S,f(),int(MIN*600*(.3 if what=='network16' else 1)),Meter(S));r={k:float(v) for k,v in m.result().items()};r['s']=time.time()-t;r['sum']=hashlib.md5(np.round(S.x,2).tobytes()).hexdigest()[:8];return z,r
    if kind=='day':                                                            # one day, everybody, without bodies
        T=Town(area);L=Life(T,seed,7.,300);way={};rep=same=0;n=0;who=set()
        for p in L.P:p.ver=0
        last={}
        for _ in range(14*360):
            L.second(10.)
            for p in L.P:
                if p.route is not None and last.get(p.id) is not p.route:
                    last[p.id]=p.route;k=(tuple(p.route.links));n+=1;w=way.setdefault(p.id,{});w[k]=w.get(k,0)+1
        rep=sum(max(w.values())>1 for w in way.values());return z,dict(trips=n,people=len(way),repeat=rep,most=max(max(w.values()) for w in way.values()),sum=hashlib.md5(str(sorted((k,len(v)) for k,v in way.items())).encode()).hexdigest()[:8],s=time.time()-t)
    if kind=='map':
        g=Ground(area);T=Town(area);wall=street=0;bad=[]
        for a,b,k,h,q,L in T.links:
            c=np.concatenate([g.line(u,v) for u,v in zip(q,q[1:])]);wall+=bool((c==BUILDING).any());street+=bool(k!=3 and (c==STREET).sum()>3)
        seen={0};st=[0]
        while st:
            for m,_ in T.adj[st.pop()]:
                if m not in seen:seen.add(m);st.append(m)
        return z,dict(nodes=len(T.N),links=len(T.links),crossings=len(T.zebra),places=len(T.type),through_buildings=wall,along_streets=street,reached=len(seen),s=time.time()-t)
def add(R):
    """Mean over seeds; counts are summed."""
    return {k:(sum if k in('km','trips','cars','long','repeat','stuck') else np.mean)([r[k] for r in R]) for k in R[0] if k!='sum'}
if __name__=='__main__':
    t0=time.time();n=int(sys.argv[1]) if len(sys.argv)>1 else 1;J=[('sim',a,w,s) for s in range(1,n+1) for a in AREAS for w in('random','rules','network')]+[('sim',a,'network16',1) for a in AREAS]+[('day',a,'',1) for a in AREAS]+[('map',a,'',0) for a in AREAS];ok=True
    J.sort(key=lambda j:dict(sim=0,day=1,map=2)[j[0]]+(j[2]=='network16'))
    with mp.Pool(min(os.cpu_count() or 1,8)) as p:R=dict(p.imap_unordered(job,J,1))
    def test(name,good,note=''):
        global ok;ok&=bool(good);print(('ok      ' if good else 'FAILED  ')+name,note)
    for a in AREAS:
        r=R['map',a,'',0];d=R['day',a,'',1];print(f"{a}: {r['nodes']} nodes, {r['links']} links, {r['crossings']} crossings, {r['places']} places")
        test('no link through a building',r['through_buildings']==0,r['through_buildings']);test('no link along or over a street except crossings',r['along_streets']==0,r['along_streets']);test('every place can be reached',r['reached']==r['nodes']);test('a 14-hour day: nobody walks a loop',d['repeat']<=.02*d['people'] and d['most']<=2,f"{d['trips']} trips by {d['people']} parties; {d['repeat']} took the very same way twice, nobody more than {d['most']} times")
    net=read();z=np.load(HERE+'/out/mind.npz');test('network size',net.count()<=60000,f'{net.count()} weights')
    e=np.abs(net(z['test_in'][0,:,0].T)-z['test_out'][0,:,0].T).max();e16=np.abs(net.half(z['test_in'][0,:,0].T)-z['test_out'][0,:,0].T).max();test('20 test pairs',e<1e-4,f'largest difference {e:.1e}; with 16-bit floats {e16:.1e}');test('16-bit floats',e16<.03)
    import port;test('the plain port gives the same numbers (test/port-case.json)',port.check())
    size=sum(os.path.getsize(f'{HERE}/out/{f}') for f in os.listdir(HERE+'/out'));test('runtime data under 3 MB',size<3e6,f'{size/1e6:.2f} MB')
    for a in AREAS:
        C=[add([R['sim',a,w,s] for s in range(1,n+1)]) for w in('random','rules','network')]+[R['sim',a,'network16',1]];print(f"\n{a}, {n} x {MIN} minutes".ljust(56)+'random walk  simple rules       network   16 bit, 3 min')
        for k,name,f in ROWS:print(name.ljust(54),*[('-' if c[k]!=c[k] or q==0 and k in('bunch_h','trips') else format(c[k],f)).rjust(13) for q,c in enumerate(C)])
    print('\nnetwork against simple rules, scene by scene (t = mean difference / its standard error; clear beyond 2.1)');win=[];loss=[];name={q[0]:q[1] for q in ROWS}
    for k in MAIN+LOOK:
        a,b=(np.array([R['sim',x,w,s][k] for x in AREAS for s in range(1,n+1)]) for w in('rules','network'));d=(b-a)*(1 if k in MORE else -1);t=d.mean()/max(d.std(ddof=1)/math.sqrt(len(d)),1e-9) if d.any() else 0.;v='too few scenes' if n<4 else 'network' if t>2.1 else 'rules' if t<-2.1 else 'no clear difference'
        if k in MAIN and n>=4:win+=[k]*int(t>2.1);loss+=[k]*int(t<-2.1)
        print('  ',name[k].ljust(56),f'{a.mean():8.2f} {b.mean():8.2f}  t {t:5.1f}  {v}')
    if n<4:print('\nOne scene per area is too few to choose between the two. The full comparison, 10 scenes per area, is in review/comparison.txt.')
    else:print('\nresult:','clear win: the network is the default' if win and not loss else 'no clear win: the simple rules are the default, the network is an option','| network clearly better:',', '.join(win) or 'nothing','| clearly worse:',', '.join(loss) or 'nothing')
    print('all file checks passed' if ok else 'SOME CHECKS FAILED',f'  {time.time()-t0:.0f} s');sys.exit(not ok)
