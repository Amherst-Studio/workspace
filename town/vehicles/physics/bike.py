"""Two wheels: bicycle, scooter, motorcycle. Same tyres, ground and gearbox as core.py; the C# twin is csharp/Bike.cs.

The vehicle is one body with a heading, a lean and a pitch over two wheels on springs. Nothing holds it up: the lean is an inverted
pendulum, and only the sideways tyre forces, that is steering, can catch it. The player's key asks for a bend; the rider in here turns that
into a lean and steers for it, first the other way (counter-steering), then into the bend. Below walking pace the rider's feet and body help.
Wheelies, a rising rear wheel under braking, slides and falls come out of the forces. Lean is positive to the right, pitch with the nose up."""
from math import asin
from core import *
SUB2=8;G=9.81
class Bike:
    def __init__(s,T,ground=flat,pos=(0.,0.),yaw=0.):
        s.T=T;s.ground=ground;s.wet=0.;s.x,s.z=pos;s.yaw=yaw;s.box=Gearbox(T) if T['gears'] else None
        wb=T['wheelbase'];s.a=wb*(1-T['front']);s.b=wb*T['front'];s.w=[Wheel(),Wheel()];s.stamina=1.;s.crank=0.;s.reset()
    def reset(s,speed=0.):
        """Upright again where it is."""
        s.u,s.v,s.r,s.p,s.q,s.vy=speed,0.,0.,0.,0.,0.;s.lean=s.pitch=s.want=s.steer=s.throttle=s.braking=0.;s.down=s.hit=s.back=False;s.why='';s.foot=speed==0;s.scrape=False;s.power=s.help=0.;s.still=1.;s.look();s.pitch=s.slope;s.y=s.under+s.T['height']
        for w,R in zip(s.w,s.T['radius']):w.rest();w.omega=speed/R;w.force=0.;w.grounded=True
    def fall(s,why):s.down=True;s.why=why;s.throttle=s.braking=0.
    def step(s,gas=0.,way=0.,rear=False,push=False,dt=DT):
        """gas, way: -1..1 (S and A negative). rear: rear brake alone (Space). push (Shift): lean to the edge, lift the front wheel, or on a bicycle stand up and sprint."""
        T=s.T
        if s.down:return s.slide(dt)
        s.look();u=s.u;v=abs(u);sn,cs=sin(s.lean),cos(s.lean);L=T['wheelbase'];s.throttle=toward(s.throttle,max(0.,gas),dt*T['throttle_rate']);s.still=s.still+dt if v<.5 else 0.;back=s.back=gas<0 and(s.back or u<.4 and s.still>.405)
        s.braking=toward(s.braking,-gas if gas<0 and not back else 0.,dt*T['brake_rate']);wf,wr=s.w
        grip=min(ground_grip(w.surface,s.wet,T['shape'])[0] for w in s.w)
        # ---- how far the key may lean: what this ground holds, less a margin; with push the rider trusts the player
        most=T['lean_push']*RAD if push and T['engine'] else min(T['lean_key']*RAD,atan(.66*grip*T['grip_y']))
        bend=way*min(tan(T['lock']*RAD)/L,G*tan(most)/max(v*v,.01));aim=atan(v*v*bend/G);rush=clamp((aim-s.want)*T['lean_speed'],-T['lean_rate']*RAD,T['lean_rate']*RAD);
        if push and abs(s.want)>T['lean_key']*RAD and rush*s.want>0:rush=clamp(rush,-T['edge_rate']*RAD,T['edge_rate']*RAD)      # over the edge slowly enough to let go
        s.want+=rush*dt;s.want=clamp(s.want,s.lean-T['ahead']*RAD,s.lean+T['ahead']*RAD)
        s.help=T['help_push'] if push and T['engine'] else T['help'];s.help*=G/T['height']
        slow=1-sat((v-T['walk'])/T['walk']);s.foot=v<.5 and gas<=0;rest=-T['stand']*RAD if s.foot else s.want
        # ---- the rider's hands: steer so that the tyres push the wheels under the falling body
        h=max(.2,(s.y-s.under)/max(cs,.3));I=T['inertia'];ask=T['catch']*(s.want-s.lean)-T['calm']*(s.p-.6*rush)
        curve=(G*sn-ask*(h*h+I[2]/T['mass'])/h)/max(cs,.3)                                         # sideways acceleration of the tyre track that turns the lean as asked
        gf,gr=(ground_grip(w.surface,s.wet,T['shape']) for w in s.w);W=T['mass']*G;mf,mr=max(wf.load,W*T['front']*.2)*gf[0],max(wr.load,W*T['front_free']*.2)*gr[0]
        force=T['mass']*(curve+h*ask)*s.b/L+I[1]*T['settle']*(curve/max(v,2.)-s.r)/s.a                   # what the front tyre has to give
        share=clamp(force/(mf*T['grip_y']),-.92,.92);path=atan2(s.v-h*cs*s.p+s.a*s.r,max(u,1.));lock=T['lock']*RAD
        slip=tan(asin(share)/gf[2])/tan(pi/(2*gf[2]))-T['camber']*sn/(gf[0]*T['grip_y']*2.84)
        track=lerp(G*tan(s.want)/max(v,.8)**2,bend,sat((1.6-v)/.8))                                    # near walking pace the bars follow the lean, not the key
        s.steer=toward(s.steer,clamp(lerp(path+slip*T['peak_y']*gf[1],atan(L*track),slow),-lock,lock),dt*T['hands']*RAD)
        # ---- engine or legs, wheel torque
        torque=0.
        if T['engine']:
            torque=min(T['torque'],T['power']*T['radius'][1]/max(v,1.))*s.throttle*s.box.pull(v)
            if T['governor']:torque*=sat((T['governor']-v)/.6)
            if push and abs(way)<.2 and v<T['wheelie_speed'] and s.throttle>.52:                     # weight back, bars up; the throttle hand holds the angle
                lift=T['wheelie']*RAD-s.pitch;heave=clamp(lift*5-s.q*1.2,-.6,1)*T['mass']*G*T['pull'];torque*=clamp(.75+lift*4-s.q*.8,0,1)
            else:
                heave=0.
                if not push:                                                                    # keeps the front wheel down: no more than leaves a fifth of its weight
                    torque=min(torque,.8*T['mass']*G*max(.1,T['front']*L/T['height']-s.slope)*T['radius'][1])*(sat((wf.load/(T['mass']*G*T['front'])-.01)/.09) if v>1 else 1)
        else:heave=0.;torque=s.pedal(s.throttle,push,v,dt)
        hold=0.
        if back:                                                                                # paddling back with the feet
            torque=-T['mass']*T['radius'][1]*.8*sat((u+1.2)/.4)
        elif gas<=0 and v<.5:hold=T['mass']*G*.35*T['radius'][1]
        drag=T['mass']*G*T['radius'][1]
        # the rider brakes and opens the throttle only as far as the bend leaves grip; with push they do as told
        left=1. if push else sqrt(1-share*share);back_left=1. if push else sqrt(max(0.,1-(wr.fy/(mr*T['grip_y']))**2))*sat(2-abs(wr.slip[1])/(T['peak_y']*gr[1]))
        easing=1. if push else sat((wr.load/(T['mass']*G*T['front_free'])-.05)/.15)               # ease the front brake before the rear wheel lifts
        stop=s.braking*T['brake']*drag;front=stop*T['brake_front']*easing;rearb=stop*(1-T['brake_front'])
        if not push:front=min(front,.92*mf*T['grip_x']*left*T['radius'][0]);rearb=min(rearb,.9*mr*T['grip_x']*back_left*T['radius'][1]);torque=min(torque,.95*mr*T['grip_x']*back_left*T['radius'][1])
        if rear:rearb=max(rearb,drag*.8);torque=0.
        if hold:front=max(front,hold);rearb=max(rearb,hold)
        coast=s.box.coast()*T['coast_share']*(1. if push else back_left) if s.box and gas<=0 and v>=.5 and not rear else 0.
        n=dt/SUB2;s.lateral=0.
        for _ in range(SUB2):s.sub(n,torque,front,rearb+coast,heave,slow,rest,rear,lock)
        s.after(dt)
    def pedal(s,effort,sprint,v,dt):
        """Legs: a steady power for ever, more of it for a while. Stamina is the work above the steady power that is left."""
        T=s.T;hill=sat(s.slope/.05);tired=sat(s.stamina/.15);easy=T['legs']*(1+.7*hill+1.3*sat(1-v/5));P=effort*(lerp(easy,T['sprint'],tired) if sprint else easy)
        F=min(P/max(v,.6),(T['stamp'] if sprint else T['stamp']*.62)*effort);F*=sat((T['spin_out']-v)/1.5);s.power=F*max(v,.6)
        s.stamina=clamp(s.stamina-(s.power-T['critical'])*dt/T['reserve']*(1 if s.power>T['critical'] else T['recover']),0,1);return F*T['radius'][1]
    def look(s):
        """The ground under both wheels, once a step; between the steps it is a plane there."""
        s.spot=[]
        for d in(s.a,-s.b):X,Z=s.x+sin(s.yaw)*d,s.z+cos(s.yaw)*d;s.spot.append((X,Z,*s.ground(X,Z)))
        A,B=s.spot[0][2],s.spot[1][2];s.slope=clamp((A-B)/s.T['wheelbase'],-1,1);s.under=(A*s.b+B*s.a)/s.T['wheelbase']
    def sub(s,h,torque,front,rearb,heave,slow,rest,rear,lock):
        T=s.T;m=T['mass'];sn,cs=sin(s.lean),max(.25,cos(s.lean));fx,fz=sin(s.yaw),cos(s.yaw);tall=T['height'];FX=FY=NZ=MY=MP=ML=0.;I=T['inertia'];land=[g-(n[0]*(s.x+fx*d-X)+n[2]*(s.z+fz*d-Z))/n[1] for d,(X,Z,g,n,_) in zip((s.a,-s.b),s.spot)];up=max(.2,s.y-(land[0]*s.b+land[1]*s.a)/T['wheelbase'])
        for i,w in enumerate(s.w):
            d=s.a if i==0 else -s.b;g=land[i];n,surface=s.spot[i][3:];R=T['radius'][i];w.surface=surface
            ext=(s.y+d*s.pitch-g)/cs;c=tall-ext;rate=0. if w.ext is None else(w.ext-ext)/h;w.ext=ext;k=T['spring'][i]
            f=k*(c+T['sag'][i])+T['damper'][i]*clamp(rate,-3,3)
            if c>T['travel'][i]:f+=k*8*(c-T['travel'][i])
            if c-T['travel'][i]>T['hard']:s.hit=True
            if c<-T['sag'][i]*1.6:f=0.
            f=max(0.,f);w.force=f;w.grounded=f>0;N=max(0.,(f-w.fy*sn)/cs);N=min(N,m*G*6);w.load=N;J=T['wheel_inertia'][i]
            drive=torque if i==1 else 0.;demand=front if i==0 else rearb
            if N<=0:
                w.omega+=h*drive/J;e=h*demand/J;w.omega=0. if abs(w.omega)<=e else w.omega-sign(w.omega)*e;w.slip=[0.,0.];w.fx=w.fy=0.;w.slide=0.;continue
            ang=s.steer if i==0 else 0.;ca,sa=cos(ang),sin(ang);side=s.v-up*s.p+d*s.r;vx=s.u*ca+side*sa;vy=side*ca-s.u*sa
            grip,peak,shape,rolling=ground_grip(surface,s.wet,T['shape']);loaded=grip*clamp(1-T['load_fall']*(N/(m*G*.5)-1),.8,1.1);mux,muy=loaded*T['grip_x'],loaded*T['grip_y']
            camber=T['camber']*sin(s.lean)/(muy*2.84)*sat(abs(vx)/2)
            tx,ty=tyre(T,vx,vy,w.omega,R,N,mux,muy,T['peak_x']*peak,T['peak_y']*peak,shape,w.slip,h,camber)
            if drive>0 and T['traction_control']:drive*=sat(1-(w.slip[0]-T['traction']*peak)/.12)
            w.omega+=h*(drive-R*tx)/J
            if T['abs'] and not(rear and i==1) and abs(vx)>2 and w.slip[0]*sign(vx)<-T['abs']*peak:demand=0.
            e=h*demand/J;w.omega=0. if abs(w.omega)<=e else w.omega-sign(w.omega)*e
            w.fx,w.fy=tx,ty;w.slide=sqrt((w.omega*R-vx)**2+vy*vy)
            tx-=(rolling-.013+T['rolling'])*N*clamp(vx,-1,1)
            ax=tx*ca-ty*sa;ay=tx*sa+ty*ca;along=(n[0]*fx+n[2]*fz)/n[1];across=(n[0]*fz-n[2]*fx)/n[1];bx=ax+N*along;by=ay+N*across   # the ground pushes along its normal
            FX+=bx;FY+=by;NZ+=N;MY+=d*by;MP+=d*N+ax*up;ML+=N*up*sn/cs-by*up
        air=T['drag']*s.u*abs(s.u);MP+=heave*s.b*2;MY+=FX*up*sn/cs
        s.u+=h*((FX-air)/m+s.v*s.r);s.v+=h*(FY/m-s.u*s.r);s.r+=h*MY/I[1];s.q+=h*MP/I[0];s.vy+=h*(NZ/m-G)
        aid=clamp(T['aid'][0]*(s.want-s.lean)-T['aid'][1]*s.p,-s.help,s.help)*(1-slow)*(1+m*up*up/I[2])*sat(NZ/(m*G*.5))             # the rider's body, limited: help .3 can hold what 17 degrees of missing balance pull
        s.p+=h*(ML/I[2]*(1-slow)+aid+slow*(T['feet'][0]*(rest-s.lean)-T['feet'][1]*s.p))        # slow: body and feet hold it
        s.r+=slow*(s.u*tan(clamp(s.steer,-1.2,1.2))/T['wheelbase']-s.r)*min(1.,20*h);s.r*=1-.4*h;s.q*=1-T['pitch_damp']*h
        s.yaw+=h*s.r;s.lean+=h*s.p;s.pitch+=h*s.q;s.y+=h*s.vy;low=s.v-up*s.p;s.x+=h*(s.u*fx+low*fz);s.z+=h*(s.u*fz-low*fx);s.lateral+=FY/m/SUB2
    def after(s,dt):
        T=s.T
        if s.box:s.box.step(dt,s.u,s.throttle,s.braking>0)
        s.crank+=dt*s.u/T['development']*2*pi if s.throttle>0 and not T['engine'] else 0.
        s.scrape=abs(s.lean)*DEG>T['scrape'];tilt=s.pitch-atan(s.slope)
        if abs(s.lean)*DEG>T['fall_lean']:s.fall('lean')
        elif s.hit:s.fall('kerb')
        elif tilt*DEG>62:s.fall('over backwards')
        elif tilt*DEG<-42:s.fall('over the bars')
        elif s.u>4 and abs(s.v)>s.u:s.fall('slide')
    def slide(s,dt):
        """Lying on its side: scrapes to a halt."""
        v=sqrt(s.u*s.u+s.v*s.v);k=max(0.,1-dt*G*s.T['scrape_grip']/max(v,1e-6));s.u*=k;s.v*=k;s.r*=max(0.,1-3*dt);s.yaw+=dt*s.r;s.x+=dt*(s.u*sin(s.yaw)+s.v*cos(s.yaw));s.z+=dt*(s.u*cos(s.yaw)-s.v*sin(s.yaw))
        way=sign(s.lean);s.lean=toward(s.lean,way*84*RAD,dt*4);s.pitch=toward(s.pitch,0.,dt*3);g=s.ground(s.x,s.z)[0];s.y=toward(s.y,g+.3,dt*3) if s.y>g+.3 else g+.3;s.p=s.q=s.vy=0.
    @property
    def speed(s):return sqrt(s.u*s.u+s.v*s.v)
    @property
    def place(s):k=(s.a-s.b)/2;return s.x+sin(s.yaw)*k,s.ground(s.x,s.z)[0],s.z+cos(s.yaw)*k   # the model's origin: on the ground midway between the axles
