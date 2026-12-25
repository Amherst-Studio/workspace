"""The table. today() are the two cars of the game, number for number. make() builds a row from figures one can look up."""
import math
TODAY=dict(mass=1490,com=(0,.393,.05),inertia=(2020,2450,690),damping=.018,spin_damping=.2,drag=.56,
  spring=(41800,41800),damper=(5350,5350),rest=(.78,.78),travel=(.31,.31),strut_height=.21,bar=(13000,7000),
  wheel_mass=(28,28),axle_inertia=(0,.9),drive=(.3,1.7),brake_share=(1,1),hand=(0,3100),steer_axles=(1,0),
  torque=1070,reverse_torque=510,fade=47,reverse_fade=10,throttle_rate=5.4,brake=1930,hand_all=890,hold=1200,analog_brake=False,
  rack=(5.2,2.1,6.55,1.44,3.92),steer_gain=10.4,steer_soft=28,steer_extra=2.1,steer_min=4.6,steer_max=35,counter=.6,catch=1.3,spin=4.5,
  grip_x=.96,grip_y=(1.17,1.23),load_fall=.12,load_ref=(3650,3650),load_max=14000,peak_x=.11,peak_y=.14,shape=1.42,relax_x=.11,relax_y=.24,
  rest_damping=8000,rest_load=2000,lat_height=.03,traction=(.17,.42),traction_control=True,abs=.14,shift_gap=1.5,coast=(58,190))
def today(name):
    T=dict(TODAY)
    if name=='coupe':
        S=[(.829,.361,1.324),(-.843,.358,1.325),(.824,.358,-1.326),(-.821,.358,-1.325)];R=.359
        T.update(idle=780,redline=6500,cruise_up=2500,shift_cut=.17,peak=1.09,peak_at=.62,fall=.55,launch=.82,gears=(16.5,25,33,40,47,55),reverse_top=13)
    else:
        S=[((1 if i%2==0 else -1)*.975,.3837,1.4857 if i<2 else -1.313) for i in range(4)];R=.3837
        T.update(idle=950,redline=7600,cruise_up=3000,shift_cut=.11,peak=1.13,peak_at=.72,fall=.78,launch=.80,gears=(16.5,24.5,31.5,37.5,43,49,56),reverse_top=13)
    T.update(name=name,sockets=[(x,y+.155,z) for x,y,z in S],radius=(R,R));return T
