"""Every two-wheeler of ../specs.json against public figures and against wild keys. python3 test_two.py [--md]"""
import json,sys,os
from multiprocessing import Pool
from trials2 import *
from tune2 import top2
from bikes import TWO
S=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','specs.json')))['vehicles'];md='--md' in sys.argv;bad=0
BIKES=[n for n in TWO if not TWO[n]['engine']];PACE=dict(motorcycle=40,scooter=30,dirtbike=40)
def row(n,what,want,got,ok,src):
    global bad;bad+=not ok;print(f'| {n} | {what} | {want} | {got} | {"yes" if ok else "**no**"} | {src} |' if md else f'{n:14}{what:52}{str(want):>18}{str(got):>9}  {"ok" if ok else "NO"}')
def fig(n,what,want,got,src,k=.05,d=1):row(n,what,want,round(got,d),abs(got/want-1)<k,src)
def span(n,what,a,b,got,src,d=1):row(n,what,f'{a} to {b}',round(got,d),a<=got<=b,src)
def wild(a):n,k,seed=a;r=hammer(S[n]['physics'],200,seed=seed,**WILD[k]);return n,k,sum(r[0].values()),r[1]
WILD={'dry':dict(rear=0),'wet':dict(rear=0,wet=1.),'gravel':dict(rear=0,surface=GRAVEL),'grass':dict(rear=0,surface=GRASS),'with Space':dict(rear=.15),'with Shift':dict(rear=0,push=True)}
def main():
    if md:print('| Vehicle | Test | Target | Result | Reached | Source |\n|---|---|---|---|---|---|')
    T=S['motorcycle']['physics'];n='motorcycle';A,D=launch(T,[60],[402.336]);q=D[402.336]
    fig(n,'0-60 mph, s',4.34,A[60],2,.08,2);fig(n,'quarter mile, s',13.4,q[0],1,.05,2);fig(n,'speed there, mph',98,q[1],2);fig(n,'top speed, mph',112,top2(T),1);b=stop(T,60);fig(n,'60-0 mph, ft',129,b['feet'],3,.05,0)
    span(n,'steady lean on the key, deg',34,40,turn_test(T,40)['lean'],4);row(n,'full-lock turn, ft','at most 24',round(u_turn(T),1),u_turn(T)<=24,5)
    T=S['scooter']['physics'];n='scooter';A,_=launch(T,[37.28]);fig(n,'0-60 km/h, s',9.36,A[37.28],6,.08,2);span(n,'top speed, mph',65,68,top2(T),7);fig(n,'60-0 km/h, ft',70.3,stop(T,37.28)['feet'],6,.05,0)
    span(n,'steady lean on the key, deg',25,40,turn_test(T,30)['lean'],4);row(n,'full-lock turn, ft','at most 20',round(u_turn(T),1),u_turn(T)<=20,5)
    T=S['dirtbike']['physics'];n='dirtbike';A,D=launch(T,[60],[402.336]);q=D[402.336];fig(n,'0-60 mph, s',6.7,A[60],13,.08,2);fig(n,'quarter mile, s',15.49,q[0],13,.05,2);fig(n,'speed there, mph',80.3,q[1],13);fig(n,'top speed, mph',87,top2(T),13)
    b=stop(T,60);row(n,'60-0 mph, ft','(~145)',round(b['feet']),abs(b['feet']/145-1)<.05,'estimate');span(n,'steady lean on the key, deg',34,40,turn_test(T,40)['lean'],4);row(n,'full-lock turn, ft','at most 20',round(u_turn(T),1),u_turn(T)<=20,5)
    g=lambda r:(15*MPH)**2/(2*G*r['feet']*FT)
    for n in BIKES:pedals(n,S[n]['physics'],g)
    if md:return
    ride()
def pedals(n,T,g):
    a,b=TWO[n]['fit']['cruise'];span(n,'riding on the flat, mph',a,b,steady(T),'estimate' if n=='bike_road' else 8)
    span(n,'both brakes from 15 mph, g',.40,.71,g(stop(T,15)),9,2);span(n,'rear brake alone, g',.25,.37,g(stop(T,15,rear=True)),9,2)
    span(n,'steady lean on the key, deg',15,25,turn_test(T,14)['lean'],'8, 10');row(n,'full-lock turn, ft','at most 12',round(u_turn(T),1),u_turn(T)<=12,'estimate')
def ride():
    print('\nhow they ride')
    def ok(what,good,note=''):
        global bad;bad+=not good;print(f"  {what:86}{note:>34}  {'ok' if good else 'NO'}")
    for n in TWO:
        T=S[n]['physics'];m=PACE.get(n,14);r=turn_test(T,m);ok(f'{n}: bars go the wrong way first, then it leans',r['counter']<-1 and r['over']<3 and not r['down'],f"{r['counter']:.1f} deg, 85 % in {r['rise']:.2f} s")
        w,g=turn_test(T,m,wet=1.),turn_test(T,m*.6,surface=GRAVEL);ok(f'{n}: leans less in the wet and on gravel',w['lean']<r['lean'] and g['lean']<r['lean'] and not w['down'] and not g['down'],f"{r['lean']:.0f}, {w['lean']:.0f}, {g['lean']:.0f} deg")
        c=turn_test(T,m,brake=-1);ok(f'{n}: full brake in a full bend stays up',not c['down'],f"most lean {c['top']:.0f} deg")
        s=Bike(T,hill(.12));p=s.z;[s.step() for _ in range(1000)];ok(f'{n}: stands on a 12 % hill, foot down',abs(s.z-p)<.05 and not s.down,f'{(s.z-p)*1000:.1f} mm in 10 s, lean {s.lean*DEG:.0f}')
        s=Bike(T);[s.step(-1) for _ in range(500)];ok(f'{n}: paddles backwards',-1.6<s.u<-.6,f'{s.u:.2f} m/s')
        high=.4 if n=='dirtbike' else .2;low=high*.6;k=[(h,v,kerb(T,h,v)['down']) for h in(.05,low,high) for v in(2.,4.,8.)];ok(f'{n}: 5 cm kerb always, {low*100:.0f} cm at 9 mph; {high*100:.0f} cm at 18 mph throws off',not any(d for h,v,d in k if h==.05 or(h==low and v<5)) and bool(k[-1][2]),k[-1][2])
    for n in PACE:
        T=S[n]['physics'];m=PACE[n];r=turn_test(T,m,push=True);s=Bike(T);s.reset(m*MPH);t=0
        while not s.scrape and t<600:s.step(clamp((m*MPH-s.speed)*1.5,0,1),1,push=True);t+=1
        for i in range(200):s.step(.2,1)
        ok(f'{n}: Shift held in a bend falls; let go when it scrapes and it stays up',bool(r['down']) and not s.down,f"scrapes at {T['scrape']:.0f}, falls at {T['fall_lean']:.0f} deg")
        s=Bike(T);s.reset(m*MPH);[s.step(clamp((m*MPH-s.speed)*1.5,0,1),1) for _ in range(200)];x=s.w[1].slip[1];[s.step(0,1,rear=True) for _ in range(60)];ok(f'{n}: Space in a bend makes the rear slide',abs(s.w[1].slip[1])>abs(x)*3+.05 or s.down,s.why or f'slip {abs(s.w[1].slip[1]):.2f}')
    for n in('motorcycle','dirtbike'):r=wheelie(S[n]['physics']);ok(f'{n}: Shift at low speed lifts the front wheel and sets it down',r['air']>.5 and not r['down'] and abs(r['end'])<3,f"{r['air']:.1f} s in the air, {r['top']:.0f} deg")
    for n in BIKES:
        T=S[n]['physics'];v=[steady(T,g,v=4,seconds=60) for g in(0,.03,.06,.1,.15)];ok(f'{n}: slower the steeper',all(a>b for a,b in zip(v,v[1:])) and v[-1]>2,' '.join(f'{x:.1f}' for x in v)+' mph')
        a,b=steady(T,seconds=15,push=True),steady(T,seconds=240,push=True);ok(f'{n}: Shift sprints until the legs are empty',a>20 and b<a-5,f'{a:.0f}, later {b:.0f} mph')
        s=Bike(T);[s.step(1,push=True) for _ in range(6000)];x=s.stamina;[s.step(.3) for _ in range(12000)];ok(f'{n}: the legs come back',x<.1 and s.stamina>x+.3,f'{x:.2f} to {s.stamina:.2f} in 2 min')
        d=[coast(T,g,seconds=120)[0] for g in(-.03,-.05,-.08)];flat_=coast(T,0,6.7,90);ok(f'{n}: coasts downhill, rolls out on the flat',d[0]<d[1]<d[2]<40 and flat_[0]<.5 and 80<flat_[1]<400,' '.join(f'{x:.0f}' for x in d)+f' mph, {flat_[1]:.0f} m')
    with Pool() as p:O=p.map(wild,[(n,k,s) for n in TWO for k in WILD for s in(1,2,3)])
    print('\nfalls in 10 minutes of wild keys')
    for n in TWO:
        F={k:sum(o[2] for o in O if o[0]==n and o[1]==k) for k in WILD};ok(f'{n}: '+', '.join(f'{k} {v}' for k,v in F.items()),sum(F[k] for k in('dry','wet','gravel','grass'))<=1)
if __name__=='__main__':main();print('' if md else ('all ok' if not bad else f'{bad} not ok'));sys.exit(bad>0)
