"""specs.json -> csharp/VehicleTables.cs (so the game needs no JSON reader) and csharp/test/expected.csv, what core.py does in the test runs,
and drift.csv, how far rounding alone moves each of them."""
import json,os,math,random
from multiprocessing import Pool
from core import *
from bike import Bike
here=os.path.dirname(os.path.abspath(__file__));V=json.load(open(here+'/../specs.json'))['vehicles'];FOUR=[n for n in V if 'sockets' in V[n].get('physics',{})];TWO=[n for n in V if 'wheelbase' in V[n].get('physics',{})]
pascal=lambda s:''.join(p.capitalize() for p in s.split('_'))
f=lambda x:('true' if x else 'false') if isinstance(x,bool) else repr(float(f'{x:.6g}'))+'f'
def value(k,v):
    if k in('grip_y','traction') and not isinstance(v,list):v=[v]        # one number for both wheels
    if k in('com','inertia'):return 'new Vec('+','.join(map(f,v))+')'
    if k=='sockets':return 'new[]{'+','.join('new Vec('+','.join(map(f,p))+')' for p in v)+'}'
    return 'new float[]{'+','.join(map(f,v))+'}' if isinstance(v,list) else f(v)
def tables():
    out=['// Written by to_csharp.py from specs.json: change it there.','namespace Amherst {','    public static class VehicleTables {']
    for n in FOUR:out.append(f'        public static readonly VehicleTable {pascal(n)}=new VehicleTable{{Name="{n}",'+','.join(f'{pascal(k)}={value(k,v)}' for k,v in V[n]['physics'].items())+'};')
    for n in TWO:out.append(f'        public static readonly BikeTable {pascal(n)}=new BikeTable{{Name="{n}",'+','.join(f'{pascal(k)}={value(k,v)}' for k,v in V[n]['physics'].items())+'};')
    out+=['        public static readonly BikeTable[] Bikes={'+','.join(map(pascal,TWO))+'};','        public static readonly VehicleTable[] All={'+','.join(map(pascal,FOUR))+'};','    }','}'];open(here+'/csharp/VehicleTables.cs','w').write('\n'.join(out)+'\n')
# ---- test ground: flat, then a kerb of 12 cm as a 25 cm ramp, a hill of 8 %, grass on the left
def ground(x,z):
    s=GRASS if x<-14 else ASPHALT
    if 60<z<60.25:return (z-60)*.48,unit((0,1,-.48)),s
    if 60.25<=z<90:return .12,(0.,1.,0.),s
    if 90<=z<190:return .12+(z-90)*.08,unit((0,1,-.08)),s
    return (0. if z<=60 else 8.12),(0.,1.,0.),s
# seconds gas way hand
RUN=((1.5,0,0,0),(6,1,0,0),(1.5,1,.4,0),(1.5,0,-.6,0),(2,-1,0,0),(2.5,.6,1,0),(1.2,0,-1,1),(3,-1,.3,0),(3,1,0,0),(3,0,0,0))
class Rounded(Sim):
    """The same run with the state rounded about as a float is. How far it drifts from the exact run is what single precision may cost."""
    def simulate(s,dt=DT):
        Sim.simulate(s,dt);r=lambda t:tuple(x*(1+random.uniform(-6e-8,6e-8)) for x in t);b=s.b;b.pos,b.v,b.w,b.rot=r(b.pos),r(b.v),r(b.w),r(b.rot)
        for w in s.d.wheels:w.force,w.omega=r((w.force,w.omega))
def path(a):
    n,wet,kind,seed=a;random.seed(seed);s=kind(V[n]['physics'],ground,settle=0);s.wet=wet;P=[]
    for t,gas,way,hand in RUN:
        for _ in range(round(t*100)):s.step(gas,way,bool(hand));P.append(s.b.pos)
    return P
def drift():
    J=[(n,w) for n in FOUR for w in(0,1)];K=8
    with Pool() as p:R=p.map(path,[(n,w,Rounded if k else Sim,k) for n,w in J for k in range(K+1)])
    out=['vehicle,wet,drift m']
    for i,(n,w) in enumerate(J):q=R[i*(K+1):(i+1)*(K+1)];out.append(f'{n},{w},{max(math.dist(a,b) for r in q[1:] for a,b in zip(q[0],r)):.4f}')
    open(here+'/csharp/test/drift.csv','w').write('\n'.join(out)+'\n')
def expected():
    out=['vehicle,wet,step,x,y,z,vx,vy,vz,yaw,steer,rpm,load0,load3']
    for n in FOUR:
        for wet in(0,1):
            s=Sim(V[n]['physics'],ground,settle=0);s.wet=wet;i=0
            for t,gas,way,hand in RUN:
                for _ in range(round(t*100)):
                    s.step(gas,way,bool(hand));i+=1
                    if i%25==0:b=s.b;w=s.d.wheels;out.append(f'{n},{wet},{i},'+','.join(f'{v:.6g}' for v in(*b.pos,*b.v,s.yaw,s.d.steer,s.d.box.rpm,w[0].load,w[3].load)))
    open(here+'/csharp/test/expected.csv','w').write('\n'.join(out)+'\n')
# ---- two wheels, on the same ground. seconds gas way rear push
RIDE=((1,0,0,0,0),(5,1,0,0,0),(2,.4,1,0,0),(1.5,1,-1,0,0),(2,-1,.5,0,0),(3,1,0,0,1),(1.5,.3,-.6,0,0),(1,0,0,1,0),(3,-1,0,0,0),(2,-1,0,0,0),(4,.8,.3,0,0),(2,0,0,0,0),(3,.5,1,0,1),(3,0,0,0,0))
class Shaky(Bike):
    def after(s,dt):
        super().after(dt);x=lambda v:v*(1+random.uniform(-6e-8,6e-8))
        for k in('x','y','z','yaw','lean','pitch','steer','u','v','r','p','q','vy'):setattr(s,k,x(getattr(s,k)))
        for w in s.w:w.omega=x(w.omega)
def ride(a):
    n,wet,kind,seed=a;random.seed(seed);s=kind(V[n]['physics'],ground);s.wet=wet;P=[];lying=0
    for t,gas,way,rear,push in RIDE:
        for _ in range(round(t*100)):
            s.step(gas,way,bool(rear),bool(push));lying=lying+1 if s.down else 0
            if lying==150:s.reset()
            P.append((s.x,s.y,s.z,s.u,s.v,s.yaw*DEG,s.lean*DEG,s.pitch*DEG,s.steer*DEG,s.stamina,bool(s.down)))
    return P
def rides():
    K=8;J=[(n,w) for n in TWO for w in(0,1)]
    with Pool() as p:R=p.map(ride,[(n,w,Shaky if k else Bike,k) for n,w in J for k in range(K+1)])
    out=['vehicle,wet,step,x,y,z,u,v,heading,lean,pitch,steer,stamina,down'];far=['vehicle,wet,drift m,drift deg of lean']
    for i,(n,w) in enumerate(J):
        q=R[i*(K+1):(i+1)*(K+1)];out+=[f'{n},{w},{j+1},'+','.join(f'{v:.6g}' for v in row) for j,row in enumerate(q[0]) if j%25==24]
        far.append(f'{n},{w},{max(math.dist(a[:3],b[:3]) for r in q[1:] for a,b in zip(q[0],r)):.4f},{max(abs(a[6]-b[6]) for r in q[1:] for a,b in zip(q[0],r)):.4f}')
    open(here+'/csharp/test/rides.csv','w').write('\n'.join(out)+'\n');open(here+'/csharp/test/rides_drift.csv','w').write('\n'.join(far)+'\n')
if __name__=='__main__':tables();expected();drift();rides()
