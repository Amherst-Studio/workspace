"""Greenleaves condominium block, Amherst, toa-16379 (family builder: cloud_apartments.py).

READ (text only, listings of the community): low-rise frame buildings of 2003 to 2010, asphalt shingle roof, balconies, lift, central air;
 one listing names vinyl siding. Units are still being sold and let, so the block stands.
MEASURED (2015 public laser scan): the main hip roof (ridge 11.95 m, eaves 8.0 m), the lower hipped ends, all eight gables, which are lower and flatter than on
 the sister blocks (peaks 10.05 m, 21 degrees), balcony floors at 3.0 and 5.6 m, the entrance canopy on the north side (3.5 m), the tall vent stub; flat ground.
MEASURED (record): outline, balcony rectangles, the paved terrace of 13 by 6 m on the south side.
INFERRED: three storeys, from the balcony floors and the eaves; a glass door behind every balcony; the main entrance under the canopy; a common room behind the terrace.
INVENTED: window sizes and places, colours, casings, belt boards, gable cladding and louvres, base, piers, side and garden doors, lamps, small roof
 vents, downspouts, air conditioning units on the ground, bikes and rack, benches, and all that people add (seeded): furniture, plants, curtains,
 dishes, patches, terrace tables and chairs.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.17 m lower, so the seat is -0.17.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME='cloud_apartments_greenleaves_c';IDS=['toa-16379'];SEAT={'toa-16379':-0.17}
G={0:[-0.06,-0.08],1:[-0.08,-0.08],2:[-0.08,-0.09],3:[-0.09,-0.05],4:[-0.05,-0.04],5:[-0.04,-0.09],6:[-0.09,-0.1],7:[-0.1,-0.04],8:[-0.04,-0.03],9:[-0.03,0.01],10:[0.01,0.01],11:[0.01,0.01,-0.09],
   12:[-0.09,-0.09],13:[-0.09,-0.04],14:[-0.04,-0.05],15:[-0.05,-0.09],16:[-0.09,-0.07],17:[-0.07,-0.08],18:[-0.08,-0.05],19:[-0.05,-0.13],20:[-0.13,-0.14,-0.3],21:[-0.3,-0.12],22:[-0.12,-0.15],
   23:[-0.15,-0.09],24:[-0.09,-0.15],25:[-0.15,-0.13],26:[-0.13,-0.1],27:[-0.1,-0.11],28:[-0.11,-0.14],29:[-0.14,-0,0.05,-0.01,-0.07],30:[-0.07,-0.07],31:[-0.07,-0.02],32:[-0.02,-0.03],
   33:[-0.03,-0.01],34:[-0.01,-0.01],35:[-0.01,-0.12],36:[-0.12,-0.08],37:[-0.08,-0.22],38:[-0.22,-0.07,-0.09],39:[-0.09,-0.06]}
DECKS=[(16.7,-11.0,20.1,-9.4),(-32.1,-10.7,-28.3,-9.1),(28.3,-11.2,32.0,-9.4),(-20.1,-10.9,-16.7,-9.1),(-13.3,-10.9,-9.8,-9.1),(-19.9,9.2,-16.7,10.8),(-32.0,9.2,-28.4,10.9),(-13.2,9.3,-9.8,10.8),(16.8,9.1,20.0,10.6),(28.5,9.1,32.1,10.6)]
P=dict(angle=1,seat=-0.17,G=G,decks=DECKS,
    roof=dict(n=(0.416, 11.98),s=(0.415, 11.94),e=(0.4, 22.58),w=(0.393, 22.53),
        N=[(-24.4, 10.05, 0.39), (-5.9, 10.03, 0.39), (5.5, 10.04, 0.39), (24.05, 10.08, 0.41)],
        S=[(-24.45, 10.07, 0.4), (-5.95, 10.03, 0.39), (5.4, 10.04, 0.39), (24.0, 10.06, 0.39)]),
    ends=(21.12,21.07,10.97,10.95),seed=23.9,deep=(12.0,11.0),floors=(.25,2.98,5.65),
    wall='#d6cdb2',low='#bfae88',gable='#d6cdb2',shingle='#6b6055',spout='#cfc6ac',rail='#54493e',cement=.95,cementslot='stone',stonec='#8b8175',deck='#7d6a55',
    doors=[dict(side='N',u=3.6,w=1.5,z=.27,n=2,color='#2f4a5c',gl=(.12,.93),h=2.2),dict(side='S',u=-1.6,w=1.9,z=.27,n=2,color='#e8e5da',gl=(.08,.94),h=2.2),dict(side='S',u=3.2,w=1.9,z=.27,n=2,color='#e8e5da',gl=(.08,.94),h=2.2),dict(side='E',u=.0,w=1.0,z=.27,color='#2f4a5c',hood=1),dict(side='W',u=0,w=1.0,z=.27,color='#2f4a5c',hood=1)],
    pier='#8b8175',piers='stone',porches=[dict(side='N',u=3.65,top=3.55,half=2.5,v=12.6,rise=.36,floor=.27)],
    vents=[(4.6,-3.0,1.5),(11.4,1.3,.45),(15.3,-2.4,.45),(-11.5,1.9,.6),(-11.6,-1.9,.6),(-15.9,2.6,.5),(15.4,2.7,.45),(-18.7,-2.3,.7),(18.5,-2.3,.8),(-15.9,-2.4,.5)],
    terraces=[(-6.6,6.3,-16.6,-10.0,.23)],tables=[(-4.4,-14.2,.23),(.4,-14.8,.23)],
    units=[(14.0,-10.4,2),(-15.0,-10.3,1),(13.2,10.3,0),(14.5,10.3,2),(-14.9,10.4,1)],
    rack=(8.6,12.0,5),benches=[(-1.2,12.6,3.14),(-6.0,-12.0,1.57)],bz=.0,ac=.02,boxes=.25,dishes=.05,patch=.25)
build=greenleaves(P)
