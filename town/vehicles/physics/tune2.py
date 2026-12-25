"""Finds engine, drag and brake of the motorcycle and the scooter so that the trials reach the public figures; writes all three two-wheelers to ../specs.json."""
from tune import *
import trials2 as B
from bikes import TWO,make2
def top2(T):
    s=B.Bike(T);v=70*MPH;s.reset(v)
    for i in range(12000):
        s.step(1)
        if i%500==499:
            if abs(s.u-v)<.01:break
            v=s.u
    return s.u/MPH
def tune2(n):
    c=TWO[n];F=c['fit']
    if not c['engine']:return {}
    a=dict(torque=c['torque'],power=c['power'],drag=.6*c['cda'],brake=c['brake']);M=lambda **x:make2(n,**{**a,**x});q=402.336
    m,t=next((int(k[1:]),v) for k,v in F.items() if k[0]=='t' and k[1:].isdigit());d,ft=next((int(k[4:]),v) for k,v in F.items() if k[:4]=='stop')
    exact={37:37.28}.get(m,m);a['brake']=find(lambda x:-B.stop(M(brake=x),{37:37.28}.get(d,d))['feet'],-ft,.4,1.4)
    for _ in range(4):
        if 'quarter' in F:
            a['power']=find(lambda x:-B.launch(M(power=x),[],[q],30)[1].get(q,(60,))[0],-F['quarter'],2e4,8e4,9);a['drag']=find(lambda x:-top2(M(drag=x)),-F['top'],.15,.7,8)
        else:a['power']=find(lambda x:top2(M(power=x)),F['top'],4e3,2e4,9)
        a['torque']=find(lambda x:-B.launch(M(torque=x),[exact],(),40)[0].get(exact,90),-t,60,850,10)
    return a
if __name__=='__main__':
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','specs.json');out={}
    for n in sys.argv[1:] or TWO:
        a=tune2(n);out[n]={k:v for k,v in make2(n,**a).items() if k!='name'};print(n,{k:round(v,3) for k,v in a.items()},flush=True)
    r=lambda v:[r(x) for x in v] if isinstance(v,(list,tuple)) else float(f'{v:.6g}') if isinstance(v,float) else v
    S=json.load(open(p))
    for n,T in out.items():S['vehicles'].setdefault(n,{})['physics']={k:r(v) for k,v in T.items()}
    json.dump(S,open(p,'w'),indent=1);open(p,'a').write('\n')
