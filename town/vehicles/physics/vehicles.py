"""The table. today() are the two cars of the game, number for number (times that count steps lie between two steps, so that single and
double precision change gear in the same one: 1.5 s -> 1.505, .17 -> .165, .11 -> .113). make() builds a row from figures one can look up."""
import math
clamp=lambda v,a,b:max(a,min(b,v))
TODAY=dict(mass=1490,com=(0,.393,.05),inertia=(2020,2450,690),damping=.018,spin_damping=.2,drag=.56,
  spring=(41800,41800),damper=(5350,5350),rest=(.78,.78),travel=(.31,.31),strut_height=.21,bar=(13000,7000),
  wheel_mass=(28,28),axle_inertia=(0,.9),drive=(.3,1.7),brake_share=(1,1),hand=(0,3100),steer_axles=(1,0),
  torque=1070,reverse_torque=510,fade=47,reverse_fade=10,throttle_rate=5.4,brake=1930,hand_all=890,hold=1200,analog_brake=False,
  rack=(5.2,2.1,6.55,1.44,3.92),steer_gain=10.4,steer_soft=28,steer_extra=2.1,steer_min=4.6,steer_max=35,counter=.6,catch=1.3,spin=4.5,
  grip_x=.96,grip_y=(1.17,1.23),load_fall=.12,load_ref=(3650,3650),load_max=14000,peak_x=.11,peak_y=.14,shape=1.42,relax_x=.11,relax_y=.24,
  rest_damping=8000,rest_load=2000,lat_height=.03,traction=(.17,.42),traction_control=True,abs=.14,shift_gap=1.505,coast=(58,190),governor=0,power=0,stability=0)
def today(name):
    T=dict(TODAY)
    if name=='coupe':
        S=[(.829,.361,1.324),(-.843,.358,1.325),(.824,.358,-1.326),(-.821,.358,-1.325)];R=.359
        T.update(idle=780,redline=6500,cruise_up=2500,shift_cut=.165,peak=1.09,peak_at=.62,fall=.55,launch=.82,gears=(16.5,25,33,40,47,55),reverse_top=13)
    else:
        S=[((1 if i%2==0 else -1)*.975,.3837,1.4857 if i<2 else -1.313) for i in range(4)];R=.3837
        T.update(idle=950,redline=7600,cruise_up=3000,shift_cut=.113,peak=1.13,peak_at=.72,fall=.78,launch=.80,gears=(16.5,24.5,31.5,37.5,43,49,56),reverse_top=13)
    T.update(name=name,sockets=[(x,y+.155,z) for x,y,z in S],radius=(R,R));return T

LB,INCH,MPH,FT=.45359,.0254,.44704,.3048
# What is looked up (sources in README.md) or, where marked ~, estimated from vehicles of the same class.
#   kg: mass on the road in the test (kerb weight + driver)   size: length width height   front: share of the weight on the front axle   cg: ~height of the centre
#   hz: ~ride frequency front, rear   zeta: ~damping   lean: ~degrees of roll per g   cda: ~drag area   wheel: radius, mass   driven: share front, rear
#   lat: ~the turn the steering allows at speed, m/s2   gears: ~road speed at the red line   fit: what tune.py must reach
CLASS={
 'hatchback':dict(rollout=FT,kg=2820*LB+80,size=(4.15,1.735,1.44),wheelbase=98.9*INCH,track=(1.513,1.494),front=.61,cg=.54,hz=(1.45,1.6),zeta=.5,lean=5.2,cda=.66,wheel=(.317,17),driven=(1,0),lat=8.4,
   rev=(820,6200,2600),gears=(14.5,26,38,48,58),fit=dict(t60=10.6,mark=(77,18.0),top=121,turn=35.1,skid=.76,stop70=192),guess=('skid','stop70')),
 'sedan':dict(rollout=FT,kg=3409*LB+80,size=(4.895,1.84,1.445),wheelbase=111.2*INCH,track=(1.59,1.60),front=.61,cg=.55,hz=(1.4,1.55),zeta=.5,lean=4.4,cda=.62,wheel=(.335,24),driven=(1,0),lat=9.4,
   rev=(700,6700,2200),gears=(14,23,33,44,53,62,72,85),fit=dict(t60=7.9,mark=(100,20.5),top=133,limited=True,turn=37.4,skid=.88,stop70=175)),
 'suv':dict(rollout=FT,kg=3690*LB+80,size=(4.6,1.865,1.7),wheelbase=105.9*INCH,track=(1.60,1.62),front=.58,cg=.66,hz=(1.4,1.55),zeta=.5,lean=5.2,cda=.83,wheel=(.369,26),driven=(.75,.25),lat=8.8,
   rev=(700,6800,2200),gears=(14,23,33,44,53,62,72,85),fit=dict(t60=8.0,mark=(88,16.3),top=120,limited=True,turn=37.4,skid=.82,stop70=175),guess=('skid','stop70','top')),
 'pickup':dict(stability=12.,rollout=FT,shift=.075,kg=4721*LB+80,size=(5.89,2.03,1.92),wheelbase=145*INCH,track=(1.717,1.717),front=.58,cg=.70,hz=(1.4,1.8),zeta=.5,lean=5.0,cda=1.25,wheel=(.405,34),driven=(0,1),lat=8.2,
   rev=(650,6000,1900),gears=(11,18,25,30,36,44,52,60,70),fit=dict(t60=5.9,mark=(100,14.8),top=103,limited=True,turn=47.8,skid=.79,stop70=167)),
 'van':dict(rollout=FT,kg=5423*LB+80,size=(5.98,2.06,2.52),wheelbase=147.6*INCH,track=(1.732,1.743),front=.56,cg=.86,hz=(1.4,1.8),zeta=.5,lean=5.6,cda=1.55,wheel=(.356,30),driven=(0,1),lat=6.8,
   rev=(700,6000,2000),gears=(12.5,22,33,44,56,70),fit=dict(t60=6.8,mark=(90,15.3),top=100,limited=True,turn=47.8,skid=.60,stop70=171),guess=('top',)),
 'taxi':dict(rollout=FT,kg=3113*LB+80,size=(4.54,1.76,1.475),wheelbase=106.3*INCH,track=(1.53,1.54),front=.61,cg=.54,hz=(1.4,1.55),zeta=.5,lean=5.0,cda=.55,wheel=(.316,20),driven=(1,0),lat=8.8,
   rev=(900,5200,1900),gears=(80,),fit=dict(t60=10.5,mark=(100,30.6),top=114,turn=33.5,skid=.82,stop70=180)),
 'police':dict(kg=5090*LB+80,size=(5.05,2.0,1.78),wheelbase=119.1*INCH,track=(1.70,1.70),front=.53,cg=.67,hz=(1.6,1.7),zeta=.6,lean=3.8,cda=1.0,wheel=(.382,32),driven=(.4,.6),lat=9.6,
   rev=(700,6500,2400),gears=(12.5,21,28,34,42,50,58,64,72,82),fit=dict(t60=6.26,mark=(100,14.57),top=148,limited=True,turn=38.9,skid=.86,stop60=129.7),guess=('skid',)),
 'ambulance':dict(kg=13000*LB,size=(6.9,2.42,2.8),wheelbase=158*INCH,track=(69.4*INCH,73.2*INCH),front=.36,cg=1.15,hz=(1.4,1.6),zeta=.5,lean=5.4,cda=3.4,wheel=(.372,(34,68)),driven=(0,1),lat=5.2,
   rev=(650,4800,1900),gears=(9,16,23,29,34,40),grip=.8,fit=dict(t55=13,mark=(65,19.5),top=78,limited=True,turn=54.1,stop60=165),guess=('t55','mark','top','stop60')),
 'fire_engine':dict(kg=45000*LB,size=(9.4,2.5,3.1),wheelbase=187.5*INCH,track=(85.86*INCH,1.86),front=.42,cg=1.35,hz=(1.45,1.6),zeta=.45,lean=5.0,cda=5.6,wheel=(.538,(110,210)),driven=(0,1),lat=4.5,
   rev=(600,2100,1350),gears=(6.8,12.7,16.8,23.6,31.8),grip=.72,fit=dict(t35=13,mark=(55,32),top=68,limited=True,turn=52.7,stop60=205),guess=('t35','mark','stop60')),
 'bus':dict(kg=34760*LB,size=(12.47,2.6,3.28),wheelbase=284*INCH,track=(85.7*INCH,75.2*INCH),front=10720/34760,cg=1.15,hz=(1.15,1.2),zeta=.4,lean=5.5,cda=4.6,wheel=(.485,(95,190)),driven=(0,1),lat=4.0,
   rev=(650,2200,1350),gears=(6,11.2,14.8,20.8,27.8,32),grip=.72,fit=dict(t30=16.23,mark=(50,37.96),top=65,limited=True,turn=88,stop60=225),guess=('top','stop60')),
}
def make(name,torque=1000.,power=1e5,grip_x=1.,grip_y=1.,lock=36.,drag=None):
    """A row of the table from the figures of a class. The five arguments are what tune.py finds."""
    c=CLASS[name];m=c['kg'];wb=c['wheelbase'];L,W,H=c['size'];R,wm=c['wheel'];wm=wm if isinstance(wm,tuple) else(wm,wm);g=9.81;F=(m*c['front']*g/2,m*(1-c['front'])*g/2)
    k=[(2*math.pi*f)**2*w/g for f,w in zip(c['hz'],F)];d=[2*c['zeta']*math.sqrt(a*w/g) for a,w in zip(k,F)];still=[w/a for w,a in zip(F,k)];up=.10 if R<.45 else .11
    need=m*g*(c['cg']-.03)/math.radians(c['lean'])+m*g*c['cg']-sum(a*t*t/2 for a,t in zip(k,c['track']));share=.62;bar=[max(0.,need*q/t**2) for q,t in zip((share,1-share),c['track'])]
    big=m*R/(1490*.36);yaw=.13*m*L*wb;fr,re=c['driven'];idle,red,cruise=c['rev'];lat=c['lat'];T=dict(TODAY)
    T.update(name=name,mass=m,com=(0,c['cg'],(c['front']-.5)*wb),inertia=(.93*yaw,yaw,.07*m*(W*W+H*H)),damping=0.,drag=drag or .6*c['cda'],spring=k,damper=d,rest=(.9,.9),travel=[(up+s)/.9 for s in still],bar=bar,
      sockets=[((1 if i%2==0 else -1)*c['track'][i//2]/2,R+up,wb/2 if i<2 else -wb/2) for i in range(4)],radius=(R,R),wheel_mass=wm,axle_inertia=(.9*big*fr,.9*big*re),drive=(2*fr,2*re),
      torque=torque,reverse_torque=torque*.45,fade=1e6,power=power,reverse_fade=8.,throttle_rate=5.4 if m<4000 else 3.,brake=1.5*m*g*R/4,brake_share=(1.25,.85),hand=(0,1.75*F[1]*R),hand_all=.6*m*R,hold=2.2*m*R,coast=(.108*m*R,.35*m*R),analog_brake=True,
      steer_gain=lat,steer_soft=clamp(wb*lat/math.tan(math.radians(lock+1))-8,6,28),steer_extra=1.2 if m<4000 else .6,steer_min=max(1.4,math.degrees(math.atan(wb*lat/42**2))),steer_max=lock,rack=TODAY['rack'] if m<4000 else (4.,1.7,4.6,1.1,2.8),
      grip_x=grip_x,grip_y=(1.17*grip_y,1.23*grip_y),load_ref=F,load_max=4*max(F),relax_x=.11*R/.36,relax_y=.24*R/.36,rest_damping=8000*m/1490,rest_load=.55*min(F),
      stability=c.get('stability',4. if re>.5 else 0),traction=(.14,.17),idle=idle,redline=red,cruise_up=cruise,shift_cut=c.get('shift',.195 if m<4000 else .345),peak=1.08,peak_at=.65,fall=.5,launch=.82 if m<4000 else .9,gears=c['gears'],reverse_top=9.,
      governor=c['fit']['top']*MPH+.3 if c['fit'].get('limited') else 0)
    return T
