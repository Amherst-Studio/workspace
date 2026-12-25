"""Track tests for two wheels."""
import random
from bike import *
MPH,FT=.44704,.3048
def ground_of(surface):return lambda x,z:(0.,(0.,1.,0.),surface)
def hill(slope):n=unit((0,1,-slope));return lambda x,z:(z*slope,n,ASPHALT)
def launch(T,marks,distance=(),limit=60,**k):
    """-> {mph: s}, {metres: (s, mph)}; full throttle from rest after one foot of rolling, as magazines measure"""
    s=Bike(T);t=0;A={};D={};m=sorted(marks);d=sorted(distance)
    while (m or d) and t<limit:
        s.step(1,**k);t+=DT if s.z>=FT else 0
        while m and s.speed>=m[0]*MPH:A[m.pop(0)]=round(t,2)
        while d and s.z-FT>=d[0]:D[d.pop(0)]=(round(t,2),round(s.speed/MPH,1))
    return A,D
def steady(T,slope=0.,v=8.,seconds=200,push=False,stamina=None):
    """Full key for a long time. -> mph"""
    s=Bike(T,hill(slope) if slope else flat);s.reset(v);s.stamina=1 if stamina is None else stamina
    for _ in range(seconds*100):s.step(1,push=push)
    return s.speed/MPH
def coast(T,slope=0.,v=6.,seconds=60):
    s=Bike(T,hill(slope));s.reset(v)
    for _ in range(seconds*100):s.step()
    return s.speed/MPH,s.z
def stop(T,mph,wet=0.,surface=ASPHALT,rear=False):
    s=Bike(T,ground_of(surface));s.wet=wet;s.reset(mph*MPH);w=0
    for i in range(2000):
        s.step(0 if rear else -1,rear=rear);w=min(w,s.pitch)
        if s.speed<.15 or s.down:break
    return dict(feet=s.z/FT,t=i*DT,dive=-w*DEG,down=s.why,yaw=s.yaw*DEG)
def turn_test(T,mph,seconds=6,push=False,wet=0.,surface=ASPHALT,gas=None,brake=0.):
    """Full key at a held speed. -> steady lean, g, counter-steer (bar angle the wrong way first), time to 85 % lean, overshoot, why it fell"""
    s=Bike(T,ground_of(surface));s.wet=wet;s.reset(mph*MPH);P=[];ctr=0
    for i in range(round(seconds*100)):
        s.step(brake if brake and i>200 else clamp((mph*MPH-s.speed)*1.5,0,1),1,push=push);P.append((s.lean*DEG,s.u*s.r/G,s.speed/MPH))
        if i<60:ctr=min(ctr,s.steer*DEG)
        if s.down:break
    top=max(p[0] for p in P);end=P[-60:] if not s.down else P[-1:];mean=sum(p[0] for p in end)/len(end)
    return dict(lean=mean,g=sum(p[1] for p in end)/len(end),counter=ctr,rise=next((i for i,p in enumerate(P) if p[0]>.85*mean),0)*DT,over=top-mean,down=s.why,top=top,scrape=s.scrape,radius=(end[-1][2]*MPH)**2/(abs(end[-1][1])*G+1e-6))
def u_turn(T):
    """Full lock at walking pace, kerb to kerb of the front wheel, feet"""
    s=Bike(T);P=[]
    for i in range(3000):
        s.step(.5 if s.speed<1.6 else 0,1);P.append((s.x+sin(s.yaw)*s.a,s.z+cos(s.yaw)*s.a))
        if s.down:return s.why
        if i>800 and s.yaw>4*pi:break
    P=P[-600:];return max(math.dist(p,q) for p in P[::12] for q in P[::12])/FT
def hammer(T,seconds=600,push=False,wet=0.,surface=ASPHALT,seed=1,top=1.,rear=.04):
    """Random keys, on or off, held for .1 to 2 s, as a wild player. -> falls, worst lean, metres"""
    R=random.Random(seed);s=Bike(T,ground_of(surface));s.wet=wet;falls={};log=[];worst=way=0;left=0
    for i in range(seconds*100):
        if left<=0:left=R.choice((.1,.2,.4,.8,1.5,2.))*100;k=(R.choice((1,1,1,0,-1)),R.choice((-1,0,0,1)),R.random()<rear,push and R.random()<.4)
        left-=1;s.step(k[0]*top if k[0]>0 else k[0],*k[1:]);way+=s.speed*DT;worst=max(worst,abs(s.lean)*DEG if not s.down else 0)
        if s.down:falls[s.why]=falls.get(s.why,0)+1;log.append((round(i*DT,2),k,round(s.u/MPH,1)));s.reset()
    hammer.log=log;return falls,worst,way
def wheelie(T,seconds=4):
    s=Bike(T);s.reset(4.);air=0;top=0
    for i in range(seconds*100):
        s.step(1,push=True);air+=not s.w[0].grounded;top=max(top,s.pitch*DEG)
        if s.down:break
    for j in range(200):
        s.step(.2)
    return dict(air=air*DT,top=top,down=s.why,end=s.pitch*DEG)
def kerb(T,h,v,angle=0.):
    def g(x,z):
        d=(z-12)*cos(angle)+x*sin(angle)
        return (0.,(0,1,0),ASPHALT) if d<0 else (h,(0,1,0),ASPHALT) if d>.2 else (d*h/.2,unit((-sin(angle)*h/.2,1,-cos(angle)*h/.2)),ASPHALT)
    s=Bike(T,g);s.reset(v);p=0
    for _ in range(500):s.step(.2);p=max(p,abs(s.pitch)*DEG)
    return dict(pitch=p,down=s.why,lean=s.lean*DEG,speed=s.speed)
