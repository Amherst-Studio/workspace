"""One driving core for everything with two or more axles: today's step (reference/Handling, Drive10, Drivetrain) with every number taken
from a table. The two cars of today are two rows of that table (vehicles.py) and come out the same: test_today.py compares them with the
unchanged C# files. The C# twin is csharp/Vehicle.cs; keep both in step.

Axes as in the game: x right, y up, z forward, metres, seconds, newtons. The origin of a vehicle is on the ground between the axles
(today's cars: the origin of their models). Wheels in pairs: 0 front right, 1 front left, 2 rear right, 3 rear left, and so on.

Drive.step  turns keys and four wheel contacts into forces: this is what the game needs next to its own rigid body and wheel colliders.
Sim         is a rigid body on springs over any ground, for the tests here and for anything the engine does not carry."""
import math
from math import sin,cos,tan,atan,atan2,sqrt,pi
DT=.01;SUB=8;DEG=180/pi;RAD=pi/180
ASPHALT,GRAVEL,GRASS,SAND=range(4)
clamp=lambda v,a,b:a if v<a else b if v>b else v
sat=lambda v:0. if v<0 else 1. if v>1 else v
lerp=lambda a,b,t:a+(b-a)*sat(t)
unlerp=lambda a,b,v:sat((v-a)/(b-a)) if a!=b else 0.
sign=lambda v:1. if v>=0 else -1.
def toward(a,b,d):return b if abs(b-a)<=d else a+sign(b-a)*d
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def add(a,b,k=1.):return(a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k)
def mul(a,k):return(a[0]*k,a[1]*k,a[2]*k)
def unit(a):m=sqrt(dot(a,a));return(a[0]/m,a[1]/m,a[2]/m) if m>1e-5 else (0.,0.,0.)
def qmul(a,b):return(a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]+a[1]*b[3]+a[2]*b[0]-a[0]*b[2],a[3]*b[2]+a[2]*b[3]+a[0]*b[1]-a[1]*b[0],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2])
def turn(q,v):
    x,y,z=q[0]*2,q[1]*2,q[2]*2;xx,yy,zz,xy,xz,yz,wx,wy,wz=q[0]*x,q[1]*y,q[2]*z,q[0]*y,q[0]*z,q[1]*z,q[3]*x,q[3]*y,q[3]*z
    return((1-(yy+zz))*v[0]+(xy-wz)*v[1]+(xz+wy)*v[2],(xy+wz)*v[0]+(1-(xx+zz))*v[1]+(yz-wx)*v[2],(xz-wy)*v[0]+(yz+wx)*v[1]+(1-(xx+yy))*v[2])
def yaw_q(a):return(0.,sin(a/2),0.,cos(a/2))

def ground_grip(surface,wet,shape):
    """-> grip, width of the slip peak, shape, rolling resistance (Drive10Grip)"""
    if surface==GRAVEL:return lerp(.66,.6,wet),2.2,1.22,.035
    if surface==GRASS:return lerp(.56,.42,wet),1.9,1.26,.06
    if surface==SAND:return .55,2.4,1.15,.11
    return lerp(1,.66,wet),1.,shape,.013

def tyre(T,vx,vy,omega,radius,load,mux,muy,px,py,shape,s,h,camber=0.):
    """Combined slip on a friction ellipse with relaxation length (Drive10Pacejka). s=[x,y] is carried between steps. -> fx, fy
    camber: sideways pull of a leaning tyre as a share of the slip peak; it uses up grip like slip does (two wheels only)"""
    slide=omega*radius-vx;transport=max(abs(vx),abs(omega*radius));carried=max(0.,transport-.03)
    s[0]=(s[0]+h*slide/T['relax_x'])/(1+h*carried/T['relax_x']);s[1]=(s[1]+h*vy/T['relax_y'])/(1+h*carried/T['relax_y'])
    wide=sat(transport/6);lx,ly=lerp(px*1.6,2.5,wide),lerp(py*1.6,2.5,wide);s[0]=clamp(s[0],-lx,lx);s[1]=clamp(s[1],-ly,ly)
    nx,ny=s[0]/px,s[1]/py-camber;n=sqrt(nx*nx+ny*ny);fx=fy=0.
    if n>1e-6:g=sin(shape*atan(tan(pi/(2*shape))*n))/n;fx=mux*load*g*nx;fy=-muy*load*g*ny
    rest=1-sat(transport/3)
    if rest>0:
        c=T['rest_damping']*rest*sat(load/T['rest_load']);fx+=c*slide;fy-=c*vy
        ex,ey=fx/(mux*load+1),fy/(muy*load+1);e=ex*ex+ey*ey
        if e>1:k=1/sqrt(e);fx*=k;fy*=k
    return fx,fy

class Gearbox:
    """Automatic gearbox over the torque law (Drivetrain.cs)."""
    def __init__(s,T):s.T=T;s.gear=1;s.rpm=T['idle'];s.age=9.;s.cut=0.;s.demand=0.;s.shifts=0
    def pull(s,v):
        T=s.T;x=s.rpm/T['redline']-T['peak_at'];p=max(.8,T['peak']-T['fall']*x*x);p*=lerp(T['launch'],1,v/7)
        return p*.3 if s.cut>0 else p
    def coast(s):T=s.T;return lerp(T['coast'][0],T['coast'][1],unlerp(T['idle'],T['redline']*.85,s.rpm))
    def step(s,dt,u,pedal,brakes):
        T=s.T;top=T['gears'];red=T['redline'];v=abs(u);press=abs(pedal);s.age+=dt;s.cut=max(0.,s.cut-dt)
        s.demand=toward(s.demand,0. if brakes else sat(pedal),dt*(1.7 if pedal>s.demand else .9))
        if u<-.3 or(v<1 and pedal<-.05):s.gear=-1
        elif v<1 or s.gear<1:
            if s.gear!=1 and v<1:s.gear=1
            elif s.gear<1:s.gear=1
        elif s.age>=T['shift_gap']:
            up=lerp(T['cruise_up'],red*.91,s.demand);now=red*v/top[s.gear-1]
            if not brakes and pedal>.1 and s.gear<len(top) and now>up:s.gear+=1;s.age=0.;s.cut=T['shift_cut'];s.shifts+=1
            elif s.gear>1 and now<(red*.43 if brakes else lerp(T['idle']*2.3,red*.47,s.demand)):
                want=s.gear;ceiling=lerp(red*.6,red*.86,s.demand)
                while want>1 and red*v/top[want-2]<ceiling:
                    want-=1
                    if red*v/top[want-1]>T['idle']*2.6:break
                if want!=s.gear:s.gear=want;s.age=0.;s.cut=T['shift_cut']*.7;s.shifts+=1
        ratio=T['reverse_top'] if s.gear<0 else top[max(1,s.gear)-1];target=max(T['idle'],red*v/ratio)
        if(s.gear==1 or s.gear<0)and not brakes:target=max(target,T['idle']+press*(red*.36-T['idle']))
        target=min(target,red);s.rpm=clamp(s.rpm+(target-s.rpm)*sat(1-math.exp(-dt*14)),T['idle'],red)

class Wheel:
    __slots__=('grounded','point','normal','force','travel','ground_v','surface','omega','load','slip','fx','fy','slide','power','drive','demand','steer','ext')
    def __init__(w):w.ground_v=(0.,0.,0.);w.surface=ASPHALT;w.steer=0.;w.ext=None;w.clear()
    def clear(w):w.grounded=False;w.point=w.normal=(0.,1.,0.);w.force=w.travel=0.;w.rest()
    def rest(w):w.omega=w.load=w.fx=w.fy=w.slide=w.power=w.drive=w.demand=0.;w.slip=[0.,0.]

class Body:
    """What the game keeps in its Rigidbody."""
    def __init__(b,pos=(0.,0.,0.),rot=(0.,0.,0.,1.)):b.pos=pos;b.rot=rot;b.v=b.w=(0.,0.,0.);b.clear()
    def clear(b):b.force=b.torque=b.spin=(0.,0.,0.)
    def push(b,f,p,com):b.force=add(b.force,f);b.torque=add(b.torque,cross(add(p,com,-1),f))

class Drive:
    def __init__(s,T):
        s.T=T;s.n=len(T['radius'])*2;s.wheels=[Wheel() for _ in range(s.n)];s.box=Gearbox(T);S=T['sockets']
        s.wheelbase=.5*(S[0][2]+S[1][2]-S[-2][2]-S[-1][2]) if 'steer_base' not in T else T['steer_base'];s.half=.5*(S[0][0]-S[1][0])/s.wheelbase;s.reset()
    def reset(s):s.steering=s.throttle=s.steer=s.delay=s.rack_way=s.rack_age=0.;s.braking=False;s.fresh=True;[w.rest() for w in s.wheels]
    @staticmethod
    def slide(f,r):return 0. if f<3 else atan2(r,f)*DEG                      # degrees, positive when the car slides to its right
    def rack(s,way,v,slide,dt):
        T=s.T;command=0. if way==0 else sign(way);s.rack_age=min(.1,s.rack_age+dt) if command==s.rack_way else dt;s.rack_way=command;r=T['rack']
        rate=r[0] if way*s.steering<0 else lerp(r[1],r[2],s.rack_age*10) if way==0 else lerp(r[3],r[4],s.rack_age*10)
        s.steering=toward(s.steering,way,dt*rate);limit=clamp(atan(s.wheelbase*T['steer_gain']/(v*v+T['steer_soft']))*DEG+T['steer_extra'],T['steer_min'],T['steer_max'])
        s.steer=limit*s.steering;over=abs(slide)-4                             # counter-steer help
        if over>0:
            if s.steering*slide>0:s.steer=s.steering*max(limit,min(abs(slide)*1.1,32))
            m=max(37,T['steer_max']+2);s.steer=clamp(s.steer+sign(slide)*min(over*T['counter'],24),-m,m)
        t=tan(s.steer*RAD);k=s.half*t                                          # Ackermann: the front axles meet on the line of the rear axle
        s.wheels[0].steer=atan(t/(1-k));s.wheels[1].steer=atan(t/(1+k))
        for a in range(1,s.n//2):
            f=T['steer_axles'][a]
            if f:s.wheels[2*a].steer=s.wheels[0].steer*f;s.wheels[2*a+1].steer=s.wheels[1].steer*f
    def step(s,b,gas,way,hand,wet=0.,dt=DT,grip_scale=1.):
        """Adds this step's drag and tyre forces to the body b. The contacts in s.wheels are those of the last step of the body."""
        T=s.T;com=add(b.pos,turn(b.rot,T['com']));ahead,side,up=turn(b.rot,(0,0,1)),turn(b.rot,(1,0,0)),turn(b.rot,(0,1,0));u=dot(b.v,ahead);v=abs(u);slide=s.slide(u,dot(b.v,side))
        s.rack(way,v,slide,dt);opposite=gas*u<-.12;s.delay=.205 if opposite else 0. if gas==0 else max(0.,s.delay-dt)
        s.braking=hand or opposite or s.delay>0;s.throttle=toward(s.throttle,0. if s.braking else gas,dt*(22 if s.braking else T['throttle_rate']))
        back=s.throttle<0;torque=s.throttle*(T['reverse_torque'] if back else T['torque'])*sat(1-v/(T['reverse_fade'] if back else T['fade']))
        if T['power']:cap=T['power']*T['radius'][-1]/(4*max(v,1));torque=clamp(torque,-cap,cap)
        brake=T['brake']*(abs(gas) if T['analog_brake'] else 1) if opposite or s.delay>0 else (T['hold'] if v<.5 else 92.) if gas==0 else 0.
        if hand:brake=max(brake,T['hand_all'])
        if torque>0 and s.box.gear>0:torque*=s.box.pull(v)
        if torque>0 and T['governor']:torque*=sat((T['governor']-v)/.6)
        if T['stability'] and not hand:torque*=sat(1-(abs(slide)-T['stability'])/6)   # stability control: less engine in a slide
        if gas==0 and not hand and v>=.5:brake=s.box.coast()
        speed=sqrt(dot(b.v,b.v));b.force=add(b.force,b.v,-T['drag']*speed);wheels=s.wheels;S=T['sockets'];down=False;h=dt/SUB
        for i,w in enumerate(wheels):                                          # spring travel for the anti-roll bars: where the body is now over the contact it had
            far=T['travel'][i>>1];w.travel=(1-sat((dot(up,add(add(b.pos,turn(b.rot,S[i])),w.point,-1))-T['radius'][i>>1])/far))*far if w.grounded else 0.
        for i,w in enumerate(wheels):
            a=i>>1;p=wheels[i^1];bar=(w.travel-p.travel)*T['bar'][a] if w.grounded and p.grounded else 0.
            if bar:b.push(mul(up,bar),add(b.pos,turn(b.rot,S[i])),com)
            R=T['radius'][a];c,z=cos(w.steer),sin(w.steer);way3=turn(b.rot,(z,0,c)) if w.steer else ahead
            if s.fresh:w.omega=dot(b.v,way3)/R
            drive=0. if s.braking else torque*T['drive'][a];demand=brake*T['brake_share'][a]
            if hand:
                if T['hand'][a]:demand+=T['hand'][a]
                elif not opposite and v>1:demand=0.                            # only the rears lock
            I=.5*T['wheel_mass'][a]*R*R+T['axle_inertia'][a];w.drive=drive;w.demand=demand
            if not w.grounded:
                w.omega+=dt*drive/I;stop=dt*demand/I;w.omega=0. if abs(w.omega)<=stop else w.omega-sign(w.omega)*stop;w.omega=clamp(w.omega,-180,180)
                w.slip=[0.,0.];w.load=w.fx=w.fy=w.slide=w.power=0.;continue
            down=True;n=w.normal;k=dot(way3,n);f=unit(add(way3,n,-k));r=cross(n,f);now=clamp(w.force+bar,0.,T['load_max']);w.load=now if w.load<=0 else lerp(w.load,now,.6)
            pv=add(add(b.v,cross(b.w,add(w.point,com,-1))),w.ground_v,-1);vx,vy=dot(pv,f),dot(pv,r)
            grip,peak,shape,rolling=ground_grip(w.surface,wet,T['shape']);loaded=grip*clamp(1-T['load_fall']*(w.load/T['load_ref'][a]-1),.75,1.15);mux,muy=loaded*T['grip_x'],loaded*T['grip_y'][a]*grip_scale
            px,py=T['peak_x']*peak,T['peak_y']*peak;allowed=T['traction'][1 if abs(way)>.5 and gas>0 else 0]*peak;locking=hand and T['hand'][a]>0;sx=sy=0.
            for _ in range(SUB):
                fx,fy=tyre(T,vx,vy,w.omega,R,w.load,mux,muy,px,py,shape,w.slip,h);sx+=fx;sy+=fy;engine=drive
                if engine and not hand and T['traction_control']:
                    spin=w.slip[0]*sign(engine)
                    if spin>allowed:engine*=sat(1-(spin-allowed)/.12)
                w.omega+=h*(engine-R*fx)/I;hold=demand
                if not locking and hold>200 and abs(vx)>2.5 and T['abs'] and w.slip[0]*sign(vx)<-T['abs']*peak:hold=0.
                stop=h*hold/I;w.omega=0. if abs(w.omega)<=stop else w.omega-sign(w.omega)*stop
            w.fx,w.fy=sx/SUB,sy/SUB;q=w.omega*R-vx;w.slide=sqrt(q*q+vy*vy);w.power=sqrt(w.fx*w.fx+w.fy*w.fy)*w.slide
            b.push(mul(f,w.fx-rolling*w.load*clamp(vx,-1,1)),w.point,com);b.push(mul(r,w.fy),add(w.point,up,T['lat_height']),com)
        s.fresh=False;slide=abs(slide)
        if not hand and slide>6 and down:                                      # catching a slide
            k=(T['catch']*sat((slide-6)/10) if way==0 else 0.)+T['spin']*sat((slide-28)/15)
            if k>0 and grip_scale>=1:b.spin=add(b.spin,(0.,-b.w[1]*k,0.))
    def after(s,b,dt=DT):s.box.step(dt,dot(b.v,turn(b.rot,(0,0,1))),s.throttle,s.braking)

def flat(x,z):return 0.,(0.,1.,0.),ASPHALT
class Sim:
    """Rigid body, one strut per wheel, semi-implicit Euler. ground(x,z) -> height, normal, surface."""
    def __init__(s,T,ground=flat,pos=(0.,0.,0.),yaw=0.,settle=1.2):
        s.T=T;s.d=Drive(T);s.b=Body(pos,yaw_q(yaw));s.ground=ground;s.wet=0.
        for _ in range(round(settle/DT)):s.step(0,0,False)
    def step(s,gas=0.,way=0.,hand=False,grip_scale=1.):s.d.step(s.b,gas,way,hand,s.wet,DT,grip_scale);s.simulate();s.d.after(s.b)
    def push(s,v):s.b.v=mul(turn(s.b.rot,(0,0,1)),v);s.d.reset();[w.rest() for w in s.d.wheels]
    def simulate(s,dt=DT):
        T,b=s.T,s.b;up=turn(b.rot,(0,1,0));com=add(b.pos,turn(b.rot,T['com']))
        for i,w in enumerate(s.d.wheels):
            a=i>>1;top=add(b.pos,turn(b.rot,T['sockets'][i]));height,n,surface=s.ground(top[0],top[2]);k=max(.05,dot(up,n));along=(top[1]-height)*n[1]/k;ext=along-T['radius'][a];far=T['travel'][a]
            if ext>far:w.grounded=False;w.ext=None;w.force=0.;continue
            rate=0. if w.ext is None else(w.ext-ext)/dt;w.ext=ext;f=T['spring'][a]*(T['rest'][a]*far-ext)+T['damper'][a]*rate
            if ext<0:f+=T['spring'][a]*9*-ext
            f=max(0.,f);w.grounded=True;w.point=add(top,up,-along);w.normal=n;w.force=f;w.surface=surface
            b.push(mul(n,f),add(w.point,up,T['strut_height']),com)
        k=max(0.,1-T['damping']*dt);b.v=mul((b.v[0]+b.force[0]/T['mass']*dt,b.v[1]+(b.force[1]/T['mass']-9.81)*dt,b.v[2]+b.force[2]/T['mass']*dt),k)
        q=b.rot;t=turn((-q[0],-q[1],-q[2],q[3]),b.torque);I=T['inertia'];t=turn(q,(t[0]/I[0],t[1]/I[1],t[2]/I[2]));k=max(0.,1-T['spin_damping']*dt)
        b.w=mul(add(b.w,add(t,b.spin),dt),k);m=sqrt(dot(b.w,b.w))
        if m>9:b.w=mul(b.w,9/m)
        c=add(com,b.v,dt);d=qmul((b.w[0]*dt,b.w[1]*dt,b.w[2]*dt,0.),q);q=[q[i]+d[i]*.5 for i in range(4)];m=sqrt(sum(x*x for x in q));b.rot=q=tuple(x/m for x in q)
        b.pos=add(c,turn(q,T['com']),-1);b.clear()
    # ---- what tests and cameras ask for
    @property
    def speed(s):return sqrt(s.b.v[0]**2+s.b.v[2]**2)
    @property
    def yaw(s):f=turn(s.b.rot,(0,0,1));return atan2(f[0],f[2])*DEG
    @property
    def roll(s):return math.asin(clamp(turn(s.b.rot,(1,0,0))[1],-1,1))*DEG
    @property
    def pitch(s):return math.asin(clamp(turn(s.b.rot,(0,0,1))[1],-1,1))*DEG
    @property
    def beta(s):f=dot(s.b.v,turn(s.b.rot,(0,0,1)));return 0. if s.speed<2 else atan2(dot(s.b.v,turn(s.b.rot,(1,0,0))),abs(f))*DEG
