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
#   wheelbase, track, wheel radius: those of the models (shape in ../specs.json; test_shape.py compares), not of the car that was tested
#   weak: brakes too weak to use the tyres, which then have this grip   lat: ~the turn the steering allows at speed, m/s2   gears: ~road speed at the red line   fit: what tune.py must reach
CLASS={
 'hatchback':dict(rollout=FT,kg=2820*LB+80,size=(4.2,1.79,1.49),wheelbase=2.578,track=(1.526,1.526),front=.61,cg=.54,hz=(1.45,1.6),zeta=.5,lean=5.2,cda=.66,wheel=(0.316,18),driven=(1,0),lat=8.4,
   rev=(820,6200,2600),gears=(14.5,26,38,48,58),fit=dict(t60=10.6,mark=(77,18.0),top=121,turn=35.1,skid=.76,stop70=192),guess=('skid','stop70')),
 'sedan':dict(rollout=FT,kg=3409*LB+80,size=(4.8,1.82,1.46),wheelbase=2.776,track=(1.58,1.58),front=.61,cg=.55,hz=(1.4,1.55),zeta=.5,lean=4.4,cda=.62,wheel=(0.334,24),driven=(1,0),lat=9.4,
   rev=(700,6700,2200),gears=(14,23,33,44,53,62,72,85),fit=dict(t60=7.9,mark=(100,20.5),top=133,limited=True,turn=37.4,skid=.88,stop70=175)),
 'sedan3':dict(rollout=FT,kg=3483*LB+80,size=(4.89,1.795,1.365),wheelbase=2.745,track=(1.555,1.535),front=.62,cg=.53,hz=(1.4,1.55),zeta=.5,lean=4.6,cda=.63,wheel=(0.3234,24),driven=(1,0),lat=9.0,
   rev=(700,6600,2200),gears=(37,61,92,127,165),fit=dict(t60=7.5,mark=(100,19.5),top=140,turn=36.8,skid=.80,stop70=185),guess=('mark','top','skid','stop70')),
 'suv':dict(rollout=FT,kg=3690*LB+80,size=(4.53,1.82,1.66),wheelbase=2.619,track=(1.565,1.565),front=.58,cg=.66,hz=(1.4,1.55),zeta=.5,lean=5.2,cda=.83,wheel=(0.362,26),driven=(.75,.25),lat=8.8,
   rev=(700,6800,2200),gears=(14,23,33,44,53,62,72,85),fit=dict(t60=8.0,mark=(88,16.3),top=120,limited=True,turn=37.4,skid=.82,stop70=175),guess=('skid','stop70','top')),
 'pickup':dict(stability=4.,rollout=FT,shift=.075,kg=4721*LB+80,size=(5.885,2.0,1.93),wheelbase=3.67,track=(1.7,1.7),front=.58,cg=.70,hz=(1.4,1.8),zeta=.5,lean=5.0,cda=1.25,wheel=(0.39,33),driven=(0,1),lat=8.2,
   rev=(650,6000,1900),gears=(11,18,25,30,36,44,52,60,70),fit=dict(t60=5.9,mark=(100,14.8),top=103,limited=True,turn=47.8,skid=.79,stop70=167)),
 'van':dict(rollout=FT,kg=5423*LB+80,size=(5.98,2.07,2.75),wheelbase=3.75,track=(1.735,1.735),front=.56,cg=.90,hz=(1.4,1.8),zeta=.5,lean=5.6,cda=1.55,wheel=(0.356,30),driven=(0,1),lat=6.8,
   rev=(700,6000,2000),gears=(12.5,22,33,44,56,70),fit=dict(t60=6.8,mark=(90,15.3),top=100,limited=True,turn=47.8,skid=.60,stop70=171),guess=('top',)),
 'taxi':dict(rollout=FT,kg=3113*LB+80,size=(5.385,1.99,1.48),wheelbase=2.91,track=(1.6,1.6),front=.57,cg=.54,hz=(1.4,1.55),zeta=.5,lean=5.0,cda=.55,wheel=(0.345,24),driven=(0,1),lat=8.8,
   rev=(900,5200,1900),gears=(80,),fit=dict(t60=10.5,mark=(100,30.6),top=114,turn=40,skid=.82,stop70=180),guess=('turn',)),
 'police':dict(kg=3745*LB+80,size=(5.385,1.99,1.48),wheelbase=2.91,track=(1.6,1.6),front=.57,cg=.55,hz=(1.55,1.65),zeta=.6,lean=3.8,cda=.68,wheel=(0.345,26),driven=(0,1),lat=9.4,
   rev=(700,7000,2400),gears=(19,30,46,64,82,100),fit=dict(t60=7.46,mark=(100,18.72),top=149,limited=True,turn=38,skid=.85,stop60=132.7),guess=('skid',)),
 'ambulance':dict(kg=8500*LB,size=(5.98,2.07,2.85),wheelbase=3.75,track=(1.735,1.735),front=.46,cg=.95,hz=(1.4,1.7),zeta=.5,lean=5.4,cda=1.75,wheel=(0.356,32),driven=(0,1),lat=6.0,
   rev=(700,6000,2000),gears=(12.5,22,33,44,56,70),grip=.85,fit=dict(t55=9,mark=(65,12.5),top=90,limited=True,turn=47.8,stop60=150),guess=('t55','mark','top','stop60')),
 'fireengine':dict(kg=45000*LB,size=(9.88,2.5,3.15),wheelbase=5.0,track=(2.08,1.804),front=.42,cg=1.35,hz=(1.45,1.6),zeta=.45,lean=5.0,cda=5.6,wheel=(.52,(105,200)),driven=(0,1),lat=4.5,
   rev=(600,2100,1350),gears=(6.8,12.7,16.8,23.6,31.8),grip=.72,fit=dict(t35=13,mark=(55,32),top=68,limited=True,turn=52.7,stop60=205),guess=('t35','mark','stop60')),
 'townbus':dict(kg=34760*LB,size=(12.51,2.6,3.36),wheelbase=7.1,track=(2.16,1.9158),front=10720/34760,cg=1.15,hz=(1.15,1.2),zeta=.4,lean=5.5,cda=4.6,wheel=(.485,(95,190)),driven=(0,1),lat=4.0,
   rev=(650,2200,1350),gears=(6,11.2,14.8,20.8,27.8,32),grip=.72,fit=dict(t30=16.23,mark=(50,37.96),top=65,limited=True,turn=88,stop60=225),guess=('top','stop60')),
 'schoolbus':dict(kg=27800*LB,size=(11.43,2.44,3.2),wheelbase=6.8,track=(2.06,1.8076),front=.36,cg=1.2,hz=(1.4,1.5),zeta=.4,lean=5.5,cda=4.4,wheel=(.5,(90,180)),driven=(0,1),lat=4.0,
   rev=(650,2600,1600),gears=(6.5,11.5,16.5,22.5,30.5),grip=.72,fit=dict(t27=14.4,mark=(38,27.3),top=65,limited=True,turn=77.7,stop60=225),guess=('top','stop60')),
 'wagon':dict(rollout=FT,kg=3878*LB+80,size=(4.79,1.82,1.61),wheelbase=2.745,track=(1.53,1.53),front=.581,cg=.57,hz=(1.4,1.5),zeta=.5,lean=4.8,cda=.734,wheel=(0.351,25),driven=(1,0),lat=9.0,
   rev=(700,6500,2100),gears=(15.6,27.3,41.6,55.9,76,94),fit=dict(t60=7.5,mark=(90,15.5),top=133,limited=True,turn=36.7,skid=.83,stop70=178)),
 'muscle':dict(rollout=FT,kg=3915*LB+80,size=(4.856,1.933,1.297),wheelbase=2.794,track=(1.53,1.53),front=.57,cg=.54,hz=(1.2,1.35),zeta=.4,lean=6.0,cda=.98,weak=1.12,wheel=(0.342,26),driven=(0,1),lat=8.0,
   rev=(800,6000,2400),gears=(25.4,34,43.7,64),fit=dict(t60=5.4,mark=(104,13.8),top=133,turn=42.0,skid=.74,stop80=272),guess=('skid',)),
}
def make(name,torque=1000.,power=1e5,grip_x=1.,grip_y=1.,lock=36.,drag=None,brake=1.):
    """A row of the table from the figures of a class. The arguments are what tune.py finds."""
    c=CLASS[name];m=c['kg'];wb=c['wheelbase'];L,W,H=c['size'];R,wm=c['wheel'];wm=wm if isinstance(wm,tuple) else(wm,wm);g=9.81;F=(m*c['front']*g/2,m*(1-c['front'])*g/2)
    k=[(2*math.pi*f)**2*w/g for f,w in zip(c['hz'],F)];d=[2*c['zeta']*math.sqrt(a*w/g) for a,w in zip(k,F)];still=[w/a for w,a in zip(F,k)];up=.10 if R<.45 else .11
    need=m*g*(c['cg']-.03)/math.radians(c['lean'])+m*g*c['cg']-sum(a*t*t/2 for a,t in zip(k,c['track']));share=.62;bar=[max(0.,need*q/t**2) for q,t in zip((share,1-share),c['track'])]
    big=m*R/(1490*.36);yaw=.13*m*L*wb;fr,re=c['driven'];idle,red,cruise=c['rev'];lat=c['lat'];T=dict(TODAY)
    T.update(name=name,mass=m,com=(0,c['cg'],(c['front']-.5)*wb),inertia=(.93*yaw,yaw,.07*m*(W*W+H*H)),damping=0.,drag=drag or .6*c['cda'],spring=k,damper=d,rest=(.9,.9),travel=[(up+s)/.9 for s in still],bar=bar,
      sockets=[((1 if i%2==0 else -1)*c['track'][i//2]/2,R+up,wb/2 if i<2 else -wb/2) for i in range(4)],radius=(R,R),wheel_mass=wm,axle_inertia=(.9*big*fr,.9*big*re),drive=(2*fr,2*re),
      torque=torque,reverse_torque=torque*.45,fade=1e6,power=power,reverse_fade=8.,throttle_rate=5.4 if m<4000 else 3.,brake=1.5*m*g*R/4*brake,brake_share=(1.25,.85),hand=(0,1.75*F[1]*R),hand_all=.6*m*R,hold=2.2*m*R,coast=(.108*m*R,.35*m*R),analog_brake=True,
      steer_gain=lat,steer_soft=clamp(wb*lat/math.tan(math.radians(lock+1))-8,6,28),steer_extra=1.2 if m<4000 else .6,steer_min=max(1.4,math.degrees(math.atan(wb*lat/42**2))),steer_max=lock,rack=TODAY['rack'] if m<4000 else (4.,1.7,4.6,1.1,2.8),
      grip_x=grip_x,grip_y=(1.17*grip_y,1.23*grip_y),load_ref=F,load_max=4*max(F),relax_x=.11*R/.36,relax_y=.24*R/.36,rest_damping=8000*m/1490,rest_load=.55*min(F),
      stability=c.get('stability',4. if re>.5 else 0),traction=(.14,.17),idle=idle,redline=red,cruise_up=cruise,shift_cut=c.get('shift',.195 if m<4000 else .345),peak=1.08,peak_at=.65,fall=.5,launch=.82 if m<4000 else .9,gears=c['gears'],reverse_top=9.,
      governor=c['fit']['top']*MPH+.3 if c['fit'].get('limited') else 0)
    return T
