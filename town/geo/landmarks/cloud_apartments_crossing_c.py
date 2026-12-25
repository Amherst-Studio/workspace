"""University Crossing leasing office and apartments, Hadley, toa-16325 (family builder: cloud_apartments.py).

READ (text only): University Crossing, about 80 apartments in three buildings of three storeys, the blocks of 2002; flats are advertised, so it stands.
 The map names this block as the leasing office.
MEASURED (2015 public laser scan): the hip roof (ridge 12.6 m, eaves 8.1 m), its lower hipped ends, three shallow gables on each long side (peaks 10.1 m, 21 degrees),
 the entrance canopy on the south side (3.85 m), the tall vent stub; flat ground. MEASURED (record): outline.
INFERRED: three storeys, from the pages and the eaves; the main entrance under the canopy; no outside balconies (none in the record, nothing in the scan).
INVENTED: cladding and colours (no page describes them), window sizes and places, shallow railings before glass doors, casings, belt boards, gable
 cladding and louvres, base, piers, side doors, lamps, small roof vents, downspouts, air conditioning units, bikes and rack, benches, and all that
 people add (seeded): curtains, window air conditioners, flower boxes, dishes, patches, the office windows and terrace furniture.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.21 m lower, so the seat is -0.21.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME='cloud_apartments_crossing_c';IDS=['toa-16325'];SEAT={'toa-16325':-0.21}
G={0:[-0.15,-0.21],1:[-0.21,-0.03],2:[-0.03,-0.06],3:[-0.06,-0.19],4:[-0.19,-0.17],5:[-0.17,-0.09,-0.09,-0.09],6:[-0.09,-0.11],7:[-0.11,-0.19],8:[-0.19,-0.16],9:[-0.16,-0.23],10:[-0.23,-0.17],
   11:[-0.17,-0.2],12:[-0.2,-0.25,-0.43],13:[-0.43,-0.4],14:[-0.4,-0.43],15:[-0.43,-0.29],16:[-0.29,-0.31],17:[-0.31,-0.21],18:[-0.21,-0.19],19:[-0.19,-0.16,0.12,0.06,-0.09],20:[-0.09,-0.11],
   21:[-0.11,-0.18],22:[-0.18,-0.16],23:[-0.16,-0.18],24:[-0.18,-0.13],25:[-0.13,-0.13],26:[-0.13,-0.06,-0.16],27:[-0.16,-0.15]}
P=dict(angle=-95.15,seat=-0.21,G=G,
    roof=dict(n=(0.417, 12.48),s=(0.417, 12.67),e=(0.382, 18.77),w=(0.375, 18.67),
        N=[(-14.9, 10.12, 0.39), (0.05, 10.13, 0.38), (14.95, 10.11, 0.39)],
        S=[(-15.1, 10.12, 0.39), (-0.15, 10.16, 0.39), (14.8, 10.12, 0.38)]),
    ends=(18.5,18.38,11.04,11.14),
    seed=29.4,deep=(12.4,12.3),floors=(.32,3.0,5.68),
    wall='#a9adab',low='#7d3f36',lowslot='brick',gable='#a9adab',shingle='#5d5a58',spout='#e2e1db',rail='#e6e4dc',cement=None,stonec='#a29d92',
    doors=[dict(side='S',u=.0,w=1.9,z=.34,n=2,color='#24435a',gl=(.1,.94),h=2.2),dict(side='N',u=-.8,w=1.9,z=.34,n=2,color='#e6e4dc',gl=(.08,.94),h=2.2),dict(side='E',u=-2.3,w=1.0,z=.34,color='#24435a',hood=1),dict(side='W',u=.0,w=1.0,z=.34,color='#24435a',hood=1)],
    pier='#7d3f36',piers='brick',porches=[dict(side='S',u=.1,top=3.9,half=2.0,v=12.9,rise=.36,floor=.34)],terraces=[(-3.7,2.2,10.2,15.0,.3)],tables=[(-2.2,13.2,.3),(.9,13.0,.3)],
    vents=[(-2.9,2.2,1.5),(7.4,-6.5,.6),(7.4,4.6,.4),(-7.4,6.8,.45),(-8.0,-6.6,.35),(22.9,3.6,.45)],
    units=[(8.4,-11.5,0),(-7.8,-11.4,2),(-9.0,-11.4,1),(7.9,11.5,2),(9.0,11.5,0)],rack=(7.1,-13.6,4),benches=[(-3.1,-12.6,0),(3.5,12.9,3.14)],ac=.2,boxes=.18,dishes=.05,patch=.2)
build=crossing(P)
