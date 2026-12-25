"""University Crossing, block A, Hadley, toa-16296 (family builder: cloud_apartments.py).

READ (text only): University Crossing, about 80 apartments in three buildings of three storeys, the blocks of 2002; flats are advertised, so it stands.
MEASURED (2015 public laser scan): the hip roof (ridge 12.6 m, eaves 8.1 m), its lower hipped ends, three shallow gables on each long side (peaks 10.15 m, 21 degrees),
 the entrance canopy on the south side (3.7 m), the tall vent stub; flat ground. MEASURED (record): outline.
INFERRED: three storeys, from the pages and the eaves; the main entrance under the canopy; no outside balconies (none in the record, nothing in the scan).
INVENTED: cladding and colours (no page describes them), window sizes and places, shallow railings before glass doors, casings, belt boards, gable
 cladding and louvres, base, piers, side doors, lamps, small roof vents, downspouts, air conditioning units, bikes and rack, benches, and all that
 people add (seeded): curtains, window air conditioners, flower boxes, dishes, patches.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.15 m lower, so the seat is -0.15.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME='cloud_apartments_crossing_a';IDS=['toa-16296'];SEAT={'toa-16296':-0.15}
G={0:[-0.16,-0.15],1:[-0.15,-0.13],2:[-0.13,-0.12],3:[-0.12,-0.1],4:[-0.1,-0.11],5:[-0.11,-0.06,-0.01,-0.08],6:[-0.08,-0.08],7:[-0.08,-0.11],8:[-0.11,-0.09],9:[-0.09,-0.06],10:[-0.06,0.06],
   11:[0.06,0.06],12:[0.06,-0.03],13:[-0.03,-0.02],14:[-0.02,-0.07],15:[-0.07,-0.11],16:[-0.11,-0.12],17:[-0.12,-0.07],18:[-0.07,-0.27],19:[-0.27,-0.16],20:[-0.16,-0.18],21:[-0.18,-0.12,-0.11],
   22:[-0.11,-0.09],23:[-0.09,-0.15],24:[-0.15,-0.12],25:[-0.12,-0.13],26:[-0.13,-0.1],27:[-0.1,-0.08],28:[-0.08,-0.08,-0.09,-0.13,-0.11],29:[-0.11,-0.16]}
P=dict(angle=-80,seat=-0.15,G=G,
    roof=dict(n=(0.416, 12.5),s=(0.417, 12.66),e=(0.379, 18.67),w=(0.378, 18.79),
        N=[(-15.0, 10.15, 0.39), (-0.15, 10.17, 0.39), (14.8, 10.14, 0.39)],
        S=[(-15.2, 10.13, 0.39), (-0.25, 10.16, 0.38), (14.65, 10.14, 0.38)]),
    ends=(18.42,18.51,11.08,11.12),
    seed=5.3,cut=[(-2.3,-13,1.95,-10.62)],deep=(12.4,12.3),floors=(.22,2.92,5.62),
    wall='#c2b59b',low='#9a5b48',lowslot='brick',gable='#ddd6c4',gableslot='board_batten',shingle='#5a5654',spout='#d9d2c0',cement=None,stonec='#a29d92',
    doors=[dict(side='S',u=-.15,w=1.9,z=.24,n=2,color='#2f3d34',gl=(.1,.94),h=2.2),dict(side='N',u=.0,w=1.0,z=.24,color='#2f3d34'),dict(side='E',u=0,w=1.0,z=0.24,color='#2f3d34',hood=1),dict(side='W',u=0,w=1.0,z=0.24,color='#2f3d34',hood=1)],
    pier='#9a5b48',piers='brick',porches=[dict(side='S',u=-.15,top=3.75,half=2.0,v=12.9,rise=.3,floor=.24)],
    vents=[(-2.4,2.4,1.5),(-3.2,1.0,.6),(-7.6,5.0,.5),(7.2,-6.9,.4),(-8.2,-4.5,.45),(7.3,6.3,.45),(22.4,3.8,.4),(-22.2,4.1,.4)],
    units=[(7.9,-11.5,0),(9.0,-11.5,1),(-8.2,-11.4,2),(-8.4,11.6,0),(8.2,11.6,1)],rack=(7.1,-13.8,5),benches=[(-3.2,-12.6,0)],ac=.28,boxes=.08,dishes=.08,patch=.3)
build=crossing(P)
