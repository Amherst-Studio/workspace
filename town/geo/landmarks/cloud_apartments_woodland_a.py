"""Woodland Crossing, block A, Hadley, toa-16456 (family builder: cloud_apartments.py).

READ (text only): Woodland Crossing, the sister of University Crossing, built 2000; three storeys; flats are advertised, so it stands.
MEASURED (2015 public laser scan): the hip roof (ridge 12.2 m, eaves 8.5 m), the wide gable through the middle of the block (12.3 m), the side gables (10.6 m), the canopy on the
 south side (3.9 m), the entrance terrace on the north side (.6 to .7 m, with the lawn below its far edge at zero), vent stubs; ground up to .7 m over the zero in the middle. MEASURED (record): outline,
 terrace and steps.
INFERRED: three storeys, from the pages and the eaves; entrances at the canopy and at the terrace; no outside balconies (none in the record, nothing in the scan).
INVENTED: cladding and colours (no page describes them), window sizes and places, shallow railings before glass doors, casings, belt boards, gable
 cladding and louvres, base, piers, side doors, lamps, small roof vents, downspouts, air conditioning units, bikes and rack, benches, and all that
 people add (seeded): curtains, window air conditioners, flower boxes, dishes, patches, terrace furniture, railings and ramp.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.42 m lower, so the seat is -0.42.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME='cloud_apartments_woodland_a';IDS=['toa-16456'];SEAT={'toa-16456':-0.42}
G={0:[-0.16,-0.25],1:[-0.25,-0.11],2:[-0.11,-0.07],3:[-0.07,-0.06],4:[-0.06,-0.04],5:[-0.04,0.14,0.11,-0.06],6:[-0.06,-0.06],7:[-0.06,-0.05],8:[-0.05,-0.1],9:[-0.1,-0.34],10:[-0.34,-0.26],
   11:[-0.26,-0.36],12:[-0.36,-0.11,-0.15,-0.33],13:[-0.33,-0.29],14:[-0.29,-0.34],15:[-0.34,-0.27],16:[-0.27,-0.25],17:[-0.25,-0.3],18:[-0.3,-0.31],19:[-0.31,-0.33,-0.19,-0.15],20:[-0.15,-0.17],
   21:[-0.17,-0.26],22:[-0.26,-0.28],23:[-0.28,-0.36],24:[-0.36,-0.3],25:[-0.3,-0.32],26:[-0.32,-0.11,-0.06,-0.23],27:[-0.23,-0.16]}
P=dict(angle=-97.56,seat=-0.42,G=G,
    roof=dict(n=(0.417, 12.08),s=(0.414, 12.29),e=(0.412, 19.96),w=(0.405, 19.85),
        N=[(-18.7, 10.58, 0.41), (-0.1, 12.37, 0.42), (18.5, 10.58, 0.4)],
        S=[(-18.65, 10.57, 0.4), (0.0, 12.37, 0.42), (18.55, 10.58, 0.4)]),
    half=27.8,
    seed=41.2,deep=(10.6,10.6),floors=(.75,3.4,6.05),
    wall='#b7a58a',low='#8f7a61',gable='#8f7a61',gableslot='wall_shingle',shingle='#4f4a47',spout='#e0dccf',cement=1.3,cementslot='brick',stonec='#7c5145',
    doors=[dict(side='S',u=1.2,w=1.9,z=.77,n=2,color='#3b2f2a',gl=(.1,.94),h=2.2),dict(side='N',u=.0,w=1.9,z=.77,n=2,color='#3b2f2a',gl=(.1,.94),h=2.2,land=.06,steps=0),dict(side='E',u=1.6,w=1.0,z=0.6,color='#3b2f2a',hood=1),dict(side='W',u=-1.6,w=1.0,z=0.6,color='#3b2f2a',hood=1)],
    pier='#7c5145',piers='brick',porches=[dict(side='S',u=1.2,top=3.95,half=1.9,v=12.0,rise=.22,floor=.77)],terraces=[(-3.0,3.0,9.7,14.3,.75)],rails=[((3.0,14.3),(-3.0,14.3),.75),((3.0,10.2),(3.0,14.3),.75)],plain=[('N',-7.2,-2.8)],ramps=[(-6.9,-3.0,11.0,12.4,.38,.75)],tables=[(1.5,13.0,.75)],
    vents=[(-3.4,1.3,1.1),(-10.5,.8,.65),(10.2,1.0,.75),(-.8,-4.2,.75)],
    units=[(11.0,-9.6,0),(12.2,-9.6,1),(-11.4,-9.7,2),(11.4,9.8,1),(-11.2,9.6,0)],rack=(6.4,-12.6,5),benches=[(-1.9,-11.6,0)],ac=.3,boxes=.08,dishes=.07,patch=.45)
build=crossing(P)
