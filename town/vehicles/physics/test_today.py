"""The core against today's code. Run:  (cd today && dotnet run -c Release -- ../out/today runs.txt)  then  python3 test_today.py
Each run of today/runs.txt is replayed through core.py and compared step by step with what the unchanged C# files did."""
import csv,math,sys
from core import *
from vehicles import today
def replay(T,p):
    h=p[0].split();s=Sim(T,settle=0,pos=(0,.03,0))
    for _ in range(120):s.step()
    surface=int(h[3])
    if surface>=0:s.ground=lambda x,z:(0.,(0.,1.,0.),surface)
    for w in s.d.wheels:w.surface=max(surface,0)
    s.wet=float(h[4])
    if float(h[2]):s.push(float(h[2]))
    for c in p[1:]:
        c=c.split()
        for _ in range(round(float(c[0])*100)):s.step(float(c[1]),float(c[2]),c[3]=='1');yield s
if __name__=='__main__':
    bad=0;print(f"{'run':22}{'steps':>6}{'place m':>10}{'speed m/s':>11}{'yaw deg':>9}{'steer deg':>10}{'load N':>9}{'gear':>6}")
    for line in open('today/runs.txt'):
        if line[0]=='#' or not line.strip():continue
        p=line.split(';');h=p[0].split();R=list(csv.DictReader(open(f'out/today/{h[0]}-{h[1]}.csv')));worst=[0.]*6
        for r,s in zip(R,replay(today(h[1]),p)):
            g=lambda k:float(r[k]);b=s.b;y=math.atan2(2*(g('qw')*g('qy')+g('qx')*g('qz')),1-2*(g('qx')**2+g('qy')**2))*DEG
            d=(math.dist(b.pos,(g('px'),g('py'),g('pz'))),math.dist(b.v,(g('vx'),g('vy'),g('vz'))),abs((s.yaw-y+180)%360-180),abs(s.d.steer-g('steer')),max(abs(w.load-g(f'load{i}')) for i,w in enumerate(s.d.wheels)),abs(s.d.box.gear-g('gear')))
            worst=[max(a,b) for a,b in zip(worst,d)]
        ok=worst[0]<.05 and worst[1]<.05 and worst[2]<.5;bad+=not ok
        print(f"{h[0]+' '+h[1]:22}{len(R):6}{worst[0]:10.5f}{worst[1]:11.5f}{worst[2]:9.4f}{worst[3]:10.4f}{worst[4]:9.2f}{worst[5]:6.0f}  {'ok' if ok else 'DIFFERENT'}")
    sys.exit(bad>0)
