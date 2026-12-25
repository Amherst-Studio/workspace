"""Track tests on the flat pad. Each returns plain numbers in SI units."""
from core import *
MPH,FT=.44704,.3048
def launch(T,marks,limit=120,rollout=0.):
    """Full throttle from rest. rollout: metres driven before the clock starts (car magazines: one foot; police and bus tests: none)"""
    s=Sim(T);out={};t=0;x0=s.b.pos[2];todo=sorted(marks);top=0;lift=0
    while todo and t<limit:
        s.step(1);t+=DT if s.b.pos[2]-x0>=rollout else 0;lift=max(lift,s.pitch)
        while todo and s.speed>=todo[0]*MPH:out[todo.pop(0)]=round(t,2)
    return out
def top_speed(T):
    s=Sim(T);s.push((T['governor'] or min(T['fade'],50))*.9);v=0
    for i in range(12000):
        s.step(1)
        if i%500==499:
            if abs(s.speed-v)<.005:break
            v=s.speed
    return s.speed/MPH
def stop(T,mph,wet=0.,surface=ASPHALT):
    s=Sim(T,lambda x,z:(0.,(0.,1.,0.),surface));s.wet=wet;s.push(mph*MPH);z=s.b.pos;t=0;dive=0
    while s.speed>.2 and t<40:s.step(-1);t+=DT;dive=min(dive,s.pitch)
    return dict(feet=math.dist(z,s.b.pos)/FT,t=t,dive=-dive,yaw=s.yaw)
def circle(T,tyre_width=None):
    """Full lock at walking pace: kerb to kerb, feet, the outer front tyre's edge."""
    s=Sim(T);w=tyre_width or(.23 if T['mass']<4000 else .3);P=[]
    for i in range(12000):
        s.step(.35 if s.speed<2 else 0,1)
        if i>800:
            p=add(s.b.pos,turn(s.b.rot,T['sockets'][1]));P.append((p[0],p[2]))
            if abs(s.yaw)<1 and i>1500 and len(P)>300:break
    return max(math.dist(P[0],p) for p in P[::5])/FT+w/FT
def skidpad(T,radius=45.7,dt=60):
    """Speed creeps up on a 300 ft circle until the car no longer holds it. -> g, roll in degrees, speed mph"""
    s=Sim(T);v=.55*sqrt(radius*9.81*T['grip_y'][0]);s.push(v);cx=s.b.pos[0]+radius;cz=s.b.pos[2];best=(0,0,0);way=0;hist=[]
    for i in range(int(dt/DT)):
        v+=.0022;p=s.b.pos;r=math.dist((p[0],p[2]),(cx,cz));f=turn(s.b.rot,(0,0,1));out=((p[0]-cx)/r,(p[2]-cz)/r);closing=(s.b.v[0]*out[0]+s.b.v[2]*out[1])
        limit=clamp(atan(s.d.wheelbase*T['steer_gain']/(s.speed**2+T['steer_soft']))*DEG+T['steer_extra'],T['steer_min'],T['steer_max'])
        want=(atan(s.d.wheelbase/radius)*DEG+(r-radius)*1.5+closing*2.5+hist_i(hist,r-radius))/limit;way=clamp(want,-1,1);s.step(clamp((v-s.speed)*1.5,-.4,1) if v<s.speed+3 else 1,way)
        if r-radius>2.5 and i>500:break
        if abs(r-radius)<1.:
            g=s.speed**2/r/9.81
            if g>best[0]:best=(g,abs(s.roll),s.speed/MPH)
    return best
def hist_i(h,e):
    h[:]=[clamp((h[0] if h else 0)+e*.012,-14,14)];return h[0]
def swerve(T,mph,way=1.):
    """Full key, full lock the other way, let go: what a keyboard player does in a fright. -> roll, wheels in the air, slide, time to be straight"""
    s=Sim(T);s.push(mph*MPH);roll=air=slip=0;calm=None
    for i in range(700):
        t=i*DT;s.step(0,way if t<1 else -way if t<2.2 else 0);up=sum(not w.grounded for w in s.d.wheels);air=max(air,up);roll=max(roll,abs(s.roll));slip=max(slip,abs(s.beta))
        if t>2.2 and calm is None and abs(s.b.w[1])<.05 and abs(s.beta)<2:calm=t-2.2
    return dict(roll=roll,air=air,slip=slip,calm=calm)
