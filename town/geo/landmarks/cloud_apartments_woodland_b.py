"""Woodland Crossing, block B, Hadley, toa-16426 (family builder: cloud_apartments.py).

READ (text only): Woodland Crossing, the sister of University Crossing, built 2000; three storeys; flats are advertised, so it stands.
MEASURED (2015 public laser scan): the hip roof (ridge 12.1 m, eaves 8.5 m), the wide gable through the middle of the block (12.3 m), the side gables (10.5 m), the canopy on the
 south side (3.9 m), the entrance terrace on the north side (.6 to .7 m, with the lawn below its far edge at zero), vent stubs; ground up to .7 m over the zero in the middle. MEASURED (record): outline,
 terrace and steps.
INFERRED: three storeys, from the pages and the eaves; entrances at the canopy and at the terrace; no outside balconies (none in the record, nothing in the scan).
INVENTED: cladding and colours (no page describes them), window sizes and places, shallow railings before glass doors, casings, belt boards, gable
 cladding and louvres, base, piers, side doors, lamps, small roof vents, downspouts, air conditioning units, bikes and rack, benches, and all that
 people add (seeded): curtains, window air conditioners, flower boxes, dishes, patches, terrace railings and ramp.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.28 m lower, so the seat is -0.28.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME='cloud_apartments_woodland_b';IDS=['toa-16426'];SEAT={'toa-16426':-0.28}
G={0:[-0.14,-0.22],1:[-0.22,-0.13],2:[-0.13,-0.11],3:[-0.11,-0.05],4:[-0.05,-0.04],5:[-0.04,0.08,0.1,-0.02],6:[-0.02,0.03],7:[0.03,-0.07],8:[-0.07,-0.14],9:[-0.14,-0.27],10:[-0.27,-0.16],
   11:[-0.16,-0.27],12:[-0.27,0.05,-0.1,-0.3],13:[-0.3,-0.3],14:[-0.3,-0.35],15:[-0.35,-0.26],16:[-0.26,-0.22],17:[-0.22,-0.24],18:[-0.24,-0.29],19:[-0.29,-0.18,0.24,-0.04],20:[-0.04,-0.03],
   21:[-0.03,-0.26],22:[-0.26,-0.25],23:[-0.25,-0.31],24:[-0.31,-0.27],25:[-0.27,-0.3],26:[-0.3,-0.16,-0.07,-0.21],27:[-0.21,-0.14]}
P=dict(angle=-89.31,seat=-0.28,G=G,
    roof=dict(n=(0.418, 12.01),s=(0.415, 12.16),e=(0.408, 19.76),w=(0.407, 19.8),
        N=[(-18.8, 10.49, 0.42), (-0.2, 12.25, 0.41), (18.4, 10.47, 0.4)],
        S=[(-18.6, 10.47, 0.4), (0.05, 12.25, 0.41), (18.65, 10.46, 0.41)]),
    half=27.8,
    seed=53.8,deep=(10.6,10.6),floors=(.65,3.3,5.95),
    wall='#d2cbb8',low='#7f8c93',gable='#7f8c93',gableslot='board_batten',shingle='#5f5d5b',spout='#e0dccf',cement=1.2,cementslot='stone',stonec='#8b867c',
    doors=[dict(side='S',u=.9,w=1.9,z=.67,n=2,color='#5a2328',gl=(.1,.94),h=2.2),dict(side='N',u=-.1,w=1.9,z=.67,n=2,color='#5a2328',gl=(.1,.94),h=2.2,land=.06,steps=0),dict(side='E',u=-1.6,w=1.0,z=0.5,color='#5a2328',hood=1),dict(side='W',u=1.6,w=1.0,z=0.5,color='#5a2328',hood=1)],
    pier='#8b867c',piers='stone',porches=[dict(side='S',u=.9,top=3.9,half=1.9,v=11.6,rise=.3,floor=.67)],terraces=[(-3.2,3.0,9.6,14.3,.65)],rails=[((3.0,14.3),(-3.2,14.3),.65),((3.0,10.2),(3.0,14.3),.65)],plain=[('N',-7.2,-2.8)],ramps=[(-6.9,-3.2,10.7,12.0,.3,.65)],
    vents=[(-3.6,1.4,1.2),(-10.8,1.2,.55),(10.3,1.3,.75),(-.6,-4.2,.65)],
    units=[(-11.0,-9.7,1),(-12.2,-9.7,0),(11.6,-9.4,2),(10.8,9.7,0),(12.0,9.7,2)],rack=(-9.6,-12.4,5),benches=[(-2.2,-11.6,0)],ac=.18,boxes=.12,dishes=.1,patch=.3)
build=crossing(P)
