"""Greenleaves condominium block, Amherst, toa-16391 (family builder: cloud_apartments.py).

READ (text only, listings of the community): low-rise frame buildings of 2003 to 2010, asphalt shingle roof, balconies, lift, central air;
 one listing names vinyl siding. Units are still being sold and let, so the block stands.
MEASURED (2015 public laser scan): the main hip roof (ridge 12.1 m, eaves 8.1 m), the lower hipped ends, all eight gables (peaks 11.35 m, 33 degrees),
 the balcony floors at 3.0 and 5.7 m, the entrance canopy on the south side (3.7 m), the tall vent stub near the middle, flat ground.
MEASURED (record): outline, balcony rectangles, canopy.
INFERRED: three storeys, from the balcony floors and the eaves; a glass door behind every balcony; the main entrance under the canopy.
INVENTED: window sizes and places, colours, casings, belt boards, shingled gables with louvres, stone piers, side and garden doors, lamps, small roof vents,
 downspouts, air conditioning units on the ground, bikes and rack, benches, and all that people add (seeded): furniture, plants, curtains, dishes, patches.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.18 m lower, so the seat is -0.18.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME='cloud_apartments_greenleaves_a';IDS=['toa-16391'];SEAT={'toa-16391':-.18}
G={0:[-0.08,-0.1],1:[-0.1,-0.09],2:[-0.09,-0.11],3:[-0.11,-0.07],4:[-0.07,-0.06],5:[-0.06,-0.05],6:[-0.05,-0.07],7:[-0.07,-0.03],8:[-0.03,-0.03],9:[-0.03,-0.04],10:[-0.04,-0.04],11:[-0.04,-0.07],
   12:[-0.07,-0.08],13:[-0.08,-0.11],14:[-0.11,-0.1],15:[-0.1,-0.1],16:[-0.1,-0.08],17:[-0.08,-0.03],18:[-0.03,-0.05],19:[-0.05,-0.09],20:[-0.09,-0.06],21:[-0.06,-0.12],22:[-0.12,-0.04],
   23:[-0.04,-0.06],24:[-0.06,-0.09,-0.17],25:[-0.17,-0.14],26:[-0.14,-0.17],27:[-0.17,-0.13],28:[-0.13,-0.15],29:[-0.15,0.03],30:[0.03,0.04],31:[0.04,-0.08],32:[-0.08,-0.12],33:[-0.12,-0.12,-0.17,-0.16,-0.21],
   34:[-0.21,-0.17],35:[-0.17,-0.05],36:[-0.05,-0.11],37:[-0.11,0.02],38:[0.02,0.03],39:[0.03,0.03],40:[0.03,0.03],41:[0.03,0.02],42:[0.02,-0.04,-0.09],43:[-0.09,-0.08]}
DK=[(28.2,9.4,31.9,11.3),(28.3,-10.5,32.1,-8.9),(16.7,9.4,19.7,11.2),(9.7,9.4,12.9,11.1),(16.8,-10.6,20.0,-9.0),(9.9,-10.7,13.1,-9.0),(-20.1,9.1,-17.0,10.8),(-19.9,-11.0,-16.7,-9.3),(-32.1,9.0,-29.1,10.7),(-31.8,-11.0,-28.2,-9.4)]
P=dict(angle=-109.6,seat=-.18,seed=3.7,G=G,deep=(11.2,11.7),floors=(.12,2.98,5.72),decks=DK,
    roof=dict(n=(0.415, 12.03),s=(0.418, 12.17),e=(0.404, 22.93),w=(0.398, 22.75),
        N=[(-24.35, 11.39, 0.66), (-5.75, 11.39, 0.66), (5.6, 11.34, 0.65), (24.1, 11.38, 0.65)],
        S=[(-24.2, 11.38, 0.66), (-5.6, 11.39, 0.66), (5.65, 11.37, 0.65), (24.25, 11.39, 0.66)]),
    ends=(21.45,21.3,11.01,11.17),
    wall='#cbbf9f',low='#b5a27c',gable='#a8946c',shingle='#5f5b55',spout='#ddd8c8',cement=1.0,cementslot='stone',stonec='#9c9384',
    doors=[dict(side='S',u=-.4,w=1.9,z=.12,n=2,color='#54382c',gl=(.12,.93),h=2.2),dict(side='N',u=.2,w=1.0,z=.12,color='#54382c',hood=1),dict(side='E',u=2.2,w=1.0,z=.12,color='#54382c',hood=1),dict(side='W',u=-2.2,w=1.0,z=.12,color='#54382c',hood=1)],
    pier='#9c9384',piers='stone',porches=[dict(side='S',u=.2,top=3.75,half=2.05,v=12.8,rise=.42)],
    vents=[(-3.6,3.0,1.5),(15.4,2.4,.5),(-15.5,-2.8,.5),(11.4,-1.6,.45),(15.5,-2.5,.45),(-11.8,1.1,.4),(26.0,3.2,.4),(-27.0,-2.6,.4)],
    units=[(14.4,-10.4,0),(15.6,-10.4,1),(-14.6,10.4,2),(-13.2,10.4,0),(-12.0,-10.6,1),(14.8,10.6,2)],
    rack=(4.6,-13.6,5),benches=[(-3.6,-12.9,0),(3.4,12.4,3.14)],ac=.03,boxes=.3,dishes=.08,patch=.2)
build=greenleaves(P)
