"""Two-wheelers: figures one can look up (sources in README.md), ~ estimates, and what the rider may do."""
import math
from vehicles import MPH,FT,LB
SHARED=dict(load_fall=.08,shape=1.42,relax_x=.11,relax_y=.2,rest_damping=600,rest_load=250,peak_x=.11,peak_y=.14,camber=.9,shift_gap=1.005,peak=1.08,peak_at=.68,
  catch=34.,calm=11.,lean_speed=5.,hands=260.,edge_rate=16.,settle=8.,ahead=20.,help=.3,help_push=.12,aid=(40.,10.),feet=(60.,14.),pitch_damp=2.,scrape_grip=.55,stand=7.,rolling=.013,throttle_rate=5.,brake_rate=6.,coast_share=.5,governor=0,spin_damping=0)
TWO={
 'motorcycle':dict(engine=True,gains=(40.,16.,16.,5.),kg=228+80,wheelbase=1.45,front=.47,height=.66,radius=(.319,.321),wheel_inertia=(.55,.8),hz=(1.9,2.1),zeta=.45,travel=(.12,.12),hard=.045,k=(.42,.44,.28),
   lock=33.,lean_key=36.,lean_push=50.,lean_rate=75.,fall_lean=60.,scrape=42.,walk=2.2,wheelie=26.,wheelie_speed=14.,pull=.62,brake=1.15,brake_front=.7,grip=(1.05,1.08),abs=.14,tc=.2,
   torque=700.,power=42000.,rev=(1000,7500,3200),gears=(18,28,37,46,56),shift=.105,cda=.55,fit=dict(t60=4.34,quarter=13.4,top=112,stop60=129)),
 'scooter':dict(engine=True,gains=(40.,16.,16.,5.),kg=133+80,wheelbase=1.315,front=.42,height=.62,radius=(.255,.256),wheel_inertia=(.25,.35),hz=(2.1,2.3),zeta=.45,travel=(.09,.08),hard=.035,k=(.40,.42,.26),
   lock=40.,lean_key=33.,lean_push=46.,lean_rate=85.,fall_lean=56.,scrape=38.,walk=2.,wheelie=0.,wheelie_speed=0.,pull=0.,brake=.95,brake_front=.6,grip=(.98,1.),abs=.14,tc=0,
   torque=130.,power=8500.,rev=(1700,8500,5200),gears=(34,),shift=.105,cda=.5,fit=dict(t37=9.36,top=66.5,stop37=70.3)),
 'bicycle':dict(engine=False,gains=(34.,18.,14.,3.5),kg=15+75,wheelbase=1.07,front=.42,height=1.05,radius=(.34,.34),wheel_inertia=(.11,.12),hz=(3.2,3.2),zeta=.35,travel=(.03,.03),hard=.035,k=(.40,.42,.26),
   lock=50.,lean_key=24.,lean_push=24.,lean_rate=80.,fall_lean=48.,scrape=44.,walk=1.4,wheelie=0.,wheelie_speed=0.,pull=0.,brake=.62,brake_front=.6,grip=(.9,.92),abs=.14,tc=0,
   legs=120.,sprint=650.,stamp=330.,critical=150.,reserve=14000.,recover=.8,spin_out=15.,development=5.2,rolling=.007,cda=.62,fit=dict(cruise=(7,15),stop_both=(.40,.71),stop_rear=(.25,.37))),
}
def make2(name,torque=None,power=None,drag=None,brake=None):
    c=TWO[name];torque=torque or c.get('torque');power=power or c.get('power');m=c['kg'];g=9.81;F=(m*c['front']*g,m*(1-c['front'])*g);k=[(2*math.pi*f)**2*w/g for f,w in zip(c['hz'],F)];T=dict(SHARED)
    T.update({k2:c[k2] for k2 in('engine','wheelbase','front','height','radius','wheel_inertia','travel','hard','lock','lean_key','lean_push','lean_rate','scrape','walk','fall_lean','wheelie','wheelie_speed','pull','brake_front','abs','gears') if k2 in c})
    T.update(name=name,mass=m,front_free=1-c['front'],inertia=[m*x*x for x in c['k'][:1]]+[m*c['k'][1]**2,m*c['k'][2]**2],spring=k,sag=[w/a for w,a in zip(F,k)],damper=[2*c['zeta']*math.sqrt(a*w/g) for a,w in zip(k,F)],
      brake=brake or c['brake'],drag=drag or .6*c['cda'],grip_x=c['grip'][0],grip_y=c['grip'][1],traction_control=c['tc']>0,traction=c['tc'],rest_damping=8.*m,rest_load=.25*m*g,rolling=c.get('rolling',.013))
    T['catch'],T['calm'],T['settle'],T['lean_speed']=c['gains']
    if c['engine']:
        i,r,u=c['rev'];R=c['radius'][1];T.update(torque=torque,power=power,idle=i,redline=r,cruise_up=u,shift_cut=c['shift'],peak=1.08,peak_at=.68,fall=.5,launch=.8,reverse_top=3.,coast=(.03*m*g*R,.12*m*g*R));T['governor']=0
    else:T.update({k2:c[k2] for k2 in('legs','sprint','stamp','critical','reserve','recover','spin_out','development')});T['gears']=()
    return T
