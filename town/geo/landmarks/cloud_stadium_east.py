"""McGuirk Alumni Stadium, Amherst: the east stand (field on its west side).
READ (public pages): opened 1965, designed by Gordon Bunshaft of Skidmore, Owings & Merrill; precast concrete; one stand on each side of
 the field, lowest seats raised above the ground; all seats are aluminium benches without backs; stalls under the stands.
MEASURED (2015 laser scan): the arc of the rows (radius about 408 m); 30 levels 0.712 m deep from 2.51 m to 12.46 m, each level by
 itself, so the stand grows steeper to the top; ten aisles about 14 m apart; the walkway along the front with a solid rail 0.75 m high;
 five straight stairs from the ground; two sloped roofs in front of the walkway; the back rail 1.8 m high; the end walls that rise with
 the rows, with the south one running on 5 m towards the field; the places and heights of three light masts; the ground.
INFERRED: no way through the rows shows in the scan, so people come in by the front stairs; seat boards on the edges of the steps (from
 the difference between rows and aisles); the space below is open (ground was scanned under both edges); the sloped roofs are over the
 team benches; the smooth finish and joints of precast walls.
INVENTED: beams, columns and their spacing, everything below the rows (stalls, toilets, lamps), the passage, door,
 lamps and rain pipe of the end walls, pipe rails, joints, the lamps on the masts
 and all colours. No team marks or names."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_stadium_common import *

NAME,IDS,A='cloud_stadium_east',['toa-9849'],-3.97
SEAT={'toa-9849':0.0}
LEVELS=[2.83,3.14,3.43,3.73,4.01,4.34,4.61,4.92,5.21,5.51,5.84,6.20,6.51,6.83,7.16,7.52,7.85,8.17,8.51,8.84,9.23,9.56,9.91,10.29,10.64,11.02,11.39,11.74,12.07,12.46]
AISLES=[-63.4,-49.2,-35.0,-21.2,-6.9,7.2,21.6,35.8,50.0,64.0]
def build(b,lod,m,pieces):
    c,d=math.cos(math.radians(A)),math.sin(math.radians(A));g0=ground(b['id'],b['ring'],0.)
    s=Stand(lod,A,1,407.6,.561,-.42,2.51,-7.2,.712,LEVELS,AISLES,(-70.45,71.05),-10.15,14.5)
    def g(r,a):
        t=a/s.LEN;u=-(s.R+s.u0)+(s.R+r)*math.cos(t);v=s.v0+(s.R+r)*math.sin(t);return g0(u*c-v*d,u*d+v*c)
    s.seating()
    ST=[-55.2,-27.4,.7,28.1,55.6]
    s.parapet(-10.35,-10.15,2.02,3.27,[(x-1.02,x+1.02) for x in ST],low_in=2.51)
    s.parapet(14.5,14.85,12.0,14.24,[],low_in=12.46)
    for x in ST:s.stair(x,-16.2,-10.15,-.32,2.51)
    for x in((-42.3,-29.6),(29.4,42.4)):s.shelter(*x,-10.35,3.2,-11.65,2.18,g)
    TOP=[(-15.4,5.45),(-10.4,6.2),(-5,7.35),(0,8.9),(5,10.5),(10,12.2),(13.5,13.75),(14.85,14.26)]
    W=[(3.2,6.4,.0,2.7)]
    for o,f,T in((-1,-70.45,TOP),(1,71.05,TOP[1:])):
        s.wing(o,f,.38,T,-1.2,W);s.wing_dress(o,f,.38,T,g,W,door=10.1,lamps=((4.8,2.95),(10.1,2.95),(-4,2.95)),pipe=13.9)
    X=sorted(AISLES+[(p+q)/2 for p,q in zip(AISLES,AISLES[1:])])
    for x in (X if lod==0 else X[1::2]):s.frame(x,(-8.2,-1.2,5.6,12.9),g)
    if lod==0:
        for p,q in zip(AISLES,AISLES[1:]):s.box(12.55,13.25,p+.25,q-.25,10.35,10.95,CON2,split=True)
    for a0,a1,k in((-55.6,-43.2,'stall'),(-41.4,-29.0,'wc'),(-13.4,-1.0,'stall'),(1.4,13.8,'stall'),(29.2,41.6,'wc'),(43.6,56.0,'stall')):s.room(6.6,11.9,a0,a1,3.1,g,1,kind=k)
    s.pole(-3.8,-75.9,-.1);s.pole(-4.25,77.3,-.1);s.pole(16.5,.65,.15,33.2,low=22.2)
    s.out(m)
