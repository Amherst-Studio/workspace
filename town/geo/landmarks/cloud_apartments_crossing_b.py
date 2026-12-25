"""University Crossing, block B, Hadley, toa-16355 (family builder: cloud_apartments.py).

READ (text only): University Crossing, about 80 apartments in three buildings of three storeys, the blocks of 2002; flats are advertised, so it stands.
MEASURED (2015 public laser scan): the hip roof (ridge 12.65 m, eaves 8.1 m), its lower hipped ends, three shallow gables on each long side (peaks 10.2 m, 21 degrees),
 the entrance canopy on the south side (3.8 m), the tall vent stub; flat ground. MEASURED (record): outline.
INFERRED: three storeys, from the pages and the eaves; the main entrance under the canopy; no outside balconies (none in the record, nothing in the scan).
INVENTED: cladding and colours (no page describes them), window sizes and places, shallow railings before glass doors, casings, belt boards, gable
 cladding and louvres, base, piers, side doors, lamps, small roof vents, downspouts, air conditioning units, bikes and rack, benches, and all that
 people add (seeded): curtains, window air conditioners, flower boxes, dishes, patches.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.24 m lower, so the seat is -0.24.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME='cloud_apartments_crossing_b';IDS=['toa-16355'];SEAT={'toa-16355':-0.24}
G={0:[-0.33,-0.44],1:[-0.44,-0.36],2:[-0.36,-0.23],3:[-0.23,-0.12],4:[-0.12,-0.12],5:[-0.12,-0.13,-0.26],6:[-0.26,-0.22],7:[-0.22,-0.3],8:[-0.3,-0.2],9:[-0.2,-0.24],10:[-0.24,-0.08],
   11:[-0.08,-0.05],12:[-0.05,-0.02,0.1,0,-0.04],13:[-0.04,-0.04],14:[-0.04,-0.09],15:[-0.09,-0.09],16:[-0.09,-0.08],17:[-0.08,-0],18:[-0,-0.01],19:[-0.01,0.06,-0.02],20:[-0.02,-0],
   21:[-0,-0.11],22:[-0.11,-0.16],23:[-0.16,-0.18],24:[-0.18,-0.23],25:[-0.23,-0.21],26:[-0.21,-0.15,-0.22,-0.29],27:[-0.29,-0.33]}
P=dict(angle=7.83,seat=-0.24,G=G,
    roof=dict(n=(0.416, 12.7),s=(0.418, 12.61),e=(0.38, 18.75),w=(0.373, 18.74),
        N=[(-15.1, 10.21, 0.39), (-0.2, 10.24, 0.39), (14.8, 10.23, 0.39)],
        S=[(-15.15, 10.21, 0.39), (-0.15, 10.24, 0.39), (14.7, 10.22, 0.39)]),
    ends=(18.51,18.46,11.14,11.08),
    seed=17.9,deep=(12.4,12.3),floors=(.3,2.98,5.66),
    wall='#8d9a8a',low='#c9c2ae',gable='#c9c2ae',gableslot='wall_shingle',shingle='#4d4f4e',spout='#d9d2c0',cement=.95,cementslot='stone',stonec='#857d72',
    doors=[dict(side='S',u=.1,w=1.9,z=.32,n=2,color='#6b3a2c',gl=(.1,.94),h=2.2),dict(side='N',u=2.0,w=1.0,z=.32,color='#6b3a2c'),dict(side='E',u=2.2,w=1.0,z=0.32,color='#6b3a2c',hood=1),dict(side='W',u=-2.2,w=1.0,z=0.32,color='#6b3a2c',hood=1)],
    pier='#857d72',piers='stone',porches=[dict(side='S',u=0,top=3.85,half=2.0,v=12.2,rise=.32,floor=.32)],
    vents=[(-3.6,2.5,1.5),(3.2,-1.5,.45),(-7.7,-4.0,.5),(7.4,-4.4,.45),(22.6,-4.1,.4),(22.4,4.2,.35),(-7.4,4.6,.4)],
    units=[(-7.9,-11.5,1),(-9.0,-11.5,2),(8.3,-11.5,0),(8.5,11.4,2),(-7.9,11.4,1),(-9.0,11.4,0)],rack=(-10.4,-13.6,5),benches=[(3.1,-12.9,0),(3.4,12.0,3.14)],ac=.22,boxes=.14,dishes=.1,patch=.4)
build=crossing(P)
