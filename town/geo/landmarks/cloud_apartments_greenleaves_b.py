"""Greenleaves condominium block, Amherst, toa-16370 (family builder: cloud_apartments.py).

READ (text only, listings of the community): low-rise frame buildings of 2003 to 2010, asphalt shingle roof, balconies, lift, central air;
 one listing names vinyl siding. Units are still being sold and let, so the block stands.
MEASURED (2015 public laser scan): the main hip roof (ridge 12.2 m, eaves 8.1 m), the lower hipped ends, all eight gables (peaks 11.1 to 11.4 m,
 33 degrees), the balcony floors at 3.0 and 5.7 m, the entrance canopy on the south side (3.45 m), the tall vent stub; ground falling .3 m to the north.
MEASURED (record): outline, balcony rectangles, canopy.
INFERRED: three storeys, from the balcony floors and the eaves; a glass door behind every balcony; the main entrance under the canopy.
INVENTED: window sizes and places, colours, casings, belt boards, gable cladding and louvres, base, piers, side and garden doors, lamps, small roof
 vents, downspouts, air conditioning units on the ground, bikes and rack, benches, and all that people add (seeded): furniture, plants, curtains,
 dishes, patches.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.35 m lower, so the seat is -0.35.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME='cloud_apartments_greenleaves_b';IDS=['toa-16370'];SEAT={'toa-16370':-0.35}
G={0:[-0.11,-0.14],1:[-0.14,-0.06],2:[-0.06,-0.09],3:[-0.09,-0.14],4:[-0.14,-0.14],5:[-0.14,-0.16],6:[-0.16,-0.15],7:[-0.15,-0.15],8:[-0.15,-0.15],9:[-0.15,-0.14],10:[-0.14,-0.13],11:[-0.13,-0.13],
   12:[-0.13,-0.12],13:[-0.12,-0.2],14:[-0.2,-0.19],15:[-0.19,-0.2],16:[-0.2,-0.17],17:[-0.17,-0.11],18:[-0.11,-0.18],19:[-0.18,-0.28],20:[-0.28,-0.27],21:[-0.27,-0.33],22:[-0.33,-0.24],
   23:[-0.24,-0.36],24:[-0.36,-0.19,-0.22],25:[-0.22,-0.18],26:[-0.18,0.13],27:[0.13,-0.29],28:[-0.29,0.06],29:[0.06,-0.33],30:[-0.33,-0.3],31:[-0.3,-0.17],32:[-0.17,-0.14],33:[-0.14,-0.14,-0.37,-0.31,-0.31],
   34:[-0.31,-0.31],35:[-0.31,-0.35],36:[-0.35,-0.36],37:[-0.36,-0.36],38:[-0.36,-0.34],39:[-0.34,-0.27],40:[-0.27,-0.3],41:[-0.3,-0.3],42:[-0.3,-0.15,-0.19],43:[-0.19,-0.11]}
DECKS=[(28.2,9.6,31.9,11.3),(16.8,9.4,19.8,11.2),(28.5,-11.0,32.1,-9.3),(9.7,9.4,13.2,11.3),(16.8,-11.1,20.1,-9.4),(9.8,-11.2,13.1,-9.4),(-20.2,9.4,-16.8,11.3),(-32.2,9.4,-28.6,11.2),(-20.2,-11.2,-16.7,-9.4),(-32.1,-11.3,-28.4,-9.5)]
P=dict(angle=-120,seat=-0.35,G=G,decks=DECKS,
    roof=dict(n=(0.415, 12.14),s=(0.415, 12.3),e=(0.405, 22.97),w=(0.394, 22.66),
        N=[(-24.3, 11.43, 0.66), (-5.6, 11.42, 0.66), (6.05, 11.14, 0.64), (24.25, 11.38, 0.65)],
        S=[(-24.15, 11.39, 0.65), (-5.65, 11.36, 0.65), (5.75, 11.35, 0.65), (24.25, 11.37, 0.64)]),
    ends=(21.53,21.19,11.15,11.28),seed=11.3,deep=(11.3,12.0),floors=(.3,3.0,5.72),
    wall='#a3b09c',low='#7d8f7e',gable='#cdc8b4',gableslot='board_batten',shingle='#565759',spout='#e3e1d8',cement=1.15,cementslot='brick',stonec='#8a5a48',deck='#8c8478',
    doors=[dict(side='S',u=-.35,w=1.9,z=.32,n=2,color='#7a2f2a',gl=(.12,.93),h=2.2),dict(side='N',u=-1.8,w=1.0,z=.32,color='#7a2f2a',hood=1),dict(side='E',u=-2.4,w=1.0,z=.32,color='#7a2f2a',hood=1),dict(side='W',u=2.4,w=1.0,z=.32,color='#7a2f2a',hood=1)],
    pier='#8a5a48',porches=[dict(side='S',u=.2,top=3.5,half=2.0,v=13.0,rise=.2,floor=.32)],
    vents=[(-3.2,2.9,1.1),(14.8,-2.6,.45),(-15.8,2.4,.45),(10.9,1.7,.4),(-11.4,-1.8,.4),(27.2,-3.0,.4),(-26.4,3.0,.4)],
    units=[(14.6,-10.5,1),(-14.4,-10.5,0),(-15.6,-10.5,2),(14.2,10.6,0),(15.4,10.6,1),(-14.0,10.5,2)],
    rack=(-8.8,-13.0,6),benches=[(3.9,-13.4,0),(-6.0,12.2,3.14)],ac=.05,boxes=.15,dishes=.08,patch=.35)
build=greenleaves(P)
