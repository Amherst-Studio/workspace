"""Every four-wheeler of ../specs.json against public figures. python3 test_four.py [names] [--md]"""
import json,sys,os
from trials import *
from vehicles import CLASS
S=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','specs.json')))['vehicles'];md='--md' in sys.argv;bad=0
# numbers of the source list in README.md: the vehicle's main one, and the tests that have another
SOURCE={'hatchback':(1,{'top':2,'turning':3}),'sedan':(4,{'turning':5}),'suv':(6,{'turning':7}),'pickup':(8,{'turning':9}),'van':(10,{'turning':11}),'taxi':(12,{'turning':13}),'police':(14,{}),
 'sedan3':(29,{'turning':30}),
 'ambulance':(16,{'turning':11}),'fireengine':(18,{'turning':19,'20-0':20,'60-0':21}),'townbus':(22,{'turning':23,'60-0':21}),'schoolbus':(17,{'turning':24,'60-0':21}),'wagon':(15,{}),'muscle':(25,{'top':26,'turning':27,'80-0':28})}
def source(n,what,want):
    if '(~' in str(want):return 'estimate'
    a,b=SOURCE[n];return next((v for k,v in b.items() if what.startswith(k)),a)
def row(n,what,want,got,ok):
    global bad;bad+=not ok;print(f'| {n} | {what} | {want} | {got} | {"yes" if ok else "**no**"} | {source(n,what,want)} |' if md else f'{n:12}{what:26}{str(want):>14}{str(got):>9}  {"ok" if ok else "NO"}')
# rules a new vehicle of the kind must meet: sources in README.md. A negative number is a minimum
LIMIT={'ambulance':[('0-55 mph, s (KKK-A-1822F)',25,lambda T:launch(T,[55])[55]),('top speed, mph (KKK-A-1822F)',-70,top_speed)],
 'fireengine':[('0-35 mph, s (NFPA 1901)',25,lambda T:launch(T,[35])[35]),('20-0 mph, ft (NFPA 1911)',35,lambda T:stop(T,20)['feet']),('top speed, mph (NFPA 1901)',68.5,top_speed),('60-0 mph, ft (FMVSS 121)',310,lambda T:stop(T,60)['feet'])],
 **{n:[('60-0 mph, ft (FMVSS 121)',280,lambda T:stop(T,60)['feet'])] for n in('townbus','schoolbus')}}
if md:print('| Vehicle | Test | Target | Result | Reached | Source |\n|---|---|---|---|---|---|')
for n in [a for a in sys.argv[1:] if a in S] or CLASS:
    T=S[n]['physics'];F=CLASS[n]['fit'];near=lambda a,b,k=.05:abs(a/b-1)<k;est=lambda v,k:f'(~{v})' if k in guess else v;times={int(k[1:]):v for k,v in F.items() if k[0]=='t' and k[1:].isdigit()};times[F['mark'][0]]=F['mark'][1];L=launch(T,list(times),rollout=CLASS[n].get('rollout',0));guess=CLASS[n].get('guess',())
    for m,t in sorted(times.items()):row(n,f'0-{m} mph, s',est(t,f't{m}' if f't{m}' in F else 'mark'),L.get(m),m in L and near(L[m],t,.08))
    v=top_speed(T);row(n,'top speed, mph',est(F['top'],'top'),round(v,1),near(v,F['top']))
    for k in F:
        if k[:4]=='stop':d=stop(T,int(k[4:]));row(n,f'{k[4:]}-0 mph, ft',est(F[k],k),round(d['feet']),near(d['feet'],F[k]) and abs(d['yaw'])<3)
    c=circle(T);row(n,'turning circle, ft',F['turn'],round(c,1),near(c,F['turn']));g,roll,_=skidpad(T)
    if 'skid' in F:row(n,'skidpad, g',est(F['skid'],'skid'),round(g,2),near(g,F['skid'],.07))
    for what,most,f in LIMIT.get(n,()):q=f(T);row(n,what,('at most ' if most>0 else 'at least ')+str(abs(most)),round(q,1),q<=most if most>0 else q>=-most)
    if md:continue
    w=stop(T,40,1.);gr=stop(T,30,0,GRASS);print(f"{'':12}roll {roll:.1f} deg on the skidpad, dive {d['dive']:.1f}, wet 40-0 {w['feet']:.0f} ft, grass 30-0 {gr['feet']:.0f} ft")
    for mph in (30,50,min(70,int(F['top'])-3)):
        a=swerve(T,mph);ok=a['air']<=2 and a['roll']<14 and a['calm'] is not None;bad+=not ok;print(f"{'':12}swerve at {mph}: roll {a['roll']:.1f} deg, wheels up {a['air']}, slide {a['slip']:.0f} deg, calm {a['calm']}  {'ok' if ok else 'NO'}")
    creep=park(T);ky,kp,kh=kerb(T);hy,ha,hr=handbrake_turn(T);pd,pw=power_bend(T),power_bend(T,1.);most=35 if n in('pickup','muscle') else 20;ok=max(pd,pw)<most and creep<1 and ky<2 and abs(kh)<.03 and hr<14;bad+=not ok
    print(f"{'':12}full throttle in a bend: slide {pd:.0f} deg dry, {pw:.0f} wet; creep on a 12 % hill {creep:.2f} mm/s; 12 cm kerb at 18 mph: pitch {kp:.1f} deg, yaw {ky:.1f}; handbrake turn at 35: {hy:.0f} deg, roll {hr:.1f}, wheels up {ha}  {'ok' if ok else 'NO'}")
sys.exit(bad>0)
