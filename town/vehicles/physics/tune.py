"""Finds engine torque and power, tyre grip and steering lock so that the trials reach the public figures; writes ../specs.json.
Only the "physics" and "physics_note" fields are touched: "shape" belongs to the models."""
import json,sys,os
from trials import *
from vehicles import CLASS,make,today
def find(f,want,lo,hi,n=11):
    """f rises or falls steadily between lo and hi: halve in the logarithm. At an end if the target lies outside."""
    up=f(hi)>f(lo)
    for _ in range(n):
        x=math.sqrt(lo*hi)
        if (f(x)>want)==up:hi=x
        else:lo=x
    return math.sqrt(lo*hi)
def tune(n):
    c=CLASS[n];F=c['fit'];first=next((int(k[1:]),v) for k,v in F.items() if k[0]=='t' and k[1:].isdigit());st=next((int(k[4:]),v) for k,v in F.items() if k[:4]=='stop');heavy=c['kg']>4000
    g=c['kg']*9.81*c['wheel'][0]/4;P=c['kg']*(F['mark'][0]*MPH)**2/F['mark'][1]                # torque of 1 g; twice the mean power to the mark
    a=dict(torque=.4*g,power=P*.8,grip_x=1.,grip_y=c.get('grip',.8),lock=34.,drag=.6*c['cda']);M=lambda **x:make(n,**{**a,**x})
    a['lock']=find(lambda x:-circle(M(lock=x)),-F['turn'],22,55)
    if 'weak' in c:a['grip_x']=c['weak']
    k='brake' if 'weak' in c else 'grip_x';a[k]=find(lambda x:-stop(M(**{k:x}),st[0])['feet'],-st[1],.25 if k=='brake' else .45,1.4)
    if 'skid' in F:a['grip_y']=find(lambda x:skidpad(M(grip_y=x))[0],F['skid'],.45,1.5,8)
    time=lambda m,T:-launch(T,[m],70,c.get('rollout',0)).get(m,90.)
    for _ in range(4):
        a['power']=find(lambda x:time(F['mark'][0],M(power=x)),-F['mark'][1],.4*P,3*P,9);a['torque']=find(lambda x:time(first[0],M(torque=x)),-first[1],.1*g,(.34 if heavy else 1.1)*g,9)
        if not F.get('limited'):a['drag']=find(lambda x:-top_speed(M(drag=x)),-F['top'],.2,1.2,8)
    # No more torque than the tyres can use: past that it gains nothing from a standstill and only throws the tail out in a bend.
    if a['torque']>g:best=time(first[0],M());a['torque']=find(lambda x:time(first[0],M(torque=x)),best-.03,.3*g,a['torque'],12)
    return a
if __name__=='__main__':
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','specs.json');S=json.load(open(p)) if os.path.exists(p) else {'vehicles':{}};S.setdefault('vehicles',{})
    r=lambda v:[r(x) for x in v] if isinstance(v,(list,tuple)) else float(f'{v:.6g}') if isinstance(v,float) else v
    for n in sys.argv[1:] or ['coupe','roadster',*CLASS]:
        if n in CLASS:a=tune(n);T=make(n,**a);print(n,{k:round(v,3) for k,v in a.items()},flush=True)
        else:T=today(n)
        S['vehicles'].setdefault(n,{})['physics']={k:r(v) for k,v in T.items() if k!='name'}
    json.dump(S,open(p,'w'),indent=1);open(p,'a').write('\n')
