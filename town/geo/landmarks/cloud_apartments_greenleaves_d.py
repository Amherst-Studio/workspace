"""Greenleaves condominium block, Amherst, toa-16408 (family builder: cloud_apartments.py).

READ (text only, listings of the community): low-rise frame buildings of 2003 to 2010, asphalt shingle roof, balconies, lift, central air;
 one listing names vinyl siding. Units are still being sold and let, so the block stands.
MEASURED (2015 public laser scan): the main hip roof (ridge 14.0 m, eaves 10.0 m, one half storey over the sister blocks), the lower hipped ends, all eight gables
 (peaks 12.9 to 13.2 m, 33 degrees), balcony floors at 2.0, 4.8 and 7.5 m, the entrance canopy on the north side (5.2 m), the landings at both ends
 (2.1 and .9 m); the ground, 1.6 m over the zero on the north, level with it on the west and .7 m under it on the south.
MEASURED (record): outline, balcony rectangles, end landings and steps.
INFERRED: three storeys over a lower level that is open on the south side; glass doors behind the balconies; the main entrance under the canopy on the north side.
INVENTED: window sizes and places, colours, casings, belt boards, gable cladding and louvres, base, piers, side and garden doors, lamps, small roof
 vents, downspouts, air conditioning units on the ground, bikes and rack, benches, and all that people add (seeded): furniture, plants, curtains,
 dishes, patches, the lower level: its windows, doors and the car entrance.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.62 m lower, so the seat is -0.62.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_apartments import *

NAME='cloud_apartments_greenleaves_d';IDS=['toa-16408'];SEAT={'toa-16408':-0.62}
G={0:[-1.29,-1.13],1:[-1.13,-1.03],2:[-1.03,-0.76],3:[-0.76,-0.16],4:[-0.16,0.14],5:[0.14,0.93,1.04],6:[1.04,0.98],7:[0.98,1.05],8:[1.05,1.07],9:[1.07,1.12],10:[1.12,1.01],11:[1.01,0.98],
   12:[0.98,1.04],13:[1.04,1.13],14:[1.13,1.05],15:[1.05,1.03],16:[1.03,1.15],17:[1.15,1.22],18:[1.22,1.13],19:[1.13,1.14],20:[1.14,1.07],21:[1.07,1.03],22:[1.03,1],23:[1,0.86],24:[0.86,0.9],
   25:[0.9,0.25],26:[0.25,0.28],27:[0.28,-0.16],28:[-0.16,-0.24],29:[-0.24,-0.55],30:[-0.55,-0.42,-0.7],31:[-0.7,-0.84],32:[-0.84,-1],33:[-1,-1.18],34:[-1.18,-1.19],35:[-1.19,-1.27],
   36:[-1.27,-1.19],37:[-1.19,-1.33],38:[-1.33,-1.35],39:[-1.35,-1.23,-1.21,-1.32,-1.28],40:[-1.28,-1.25],41:[-1.25,-1.2],42:[-1.2,-1.29]}
DECKS=[(28.0,9.5,32.0,11.6),(28.0,-11.2,32.1,-9.3),(16.6,9.4,20.8,11.5),(16.9,-11.2,21.0,-9.4),(5.6,10.4,9.7,12.7),(9.1,-11.3,13.3,-9.4),(1.5,-12.6,5.8,-10.4),(-13.3,9.2,-9.0,11.3),(-21.2,9.1,-16.9,11.2),(-13.1,-11.5,-8.7,-9.5),(-20.7,-11.6,-16.8,-9.6),(-32.2,9.0,-28.0,11.2),(-31.9,-11.7,-27.8,-9.8)]
P=dict(angle=-109.6,seat=-0.62,G=G,decks=DECKS,
    roof=dict(n=(0.411, 13.86),s=(0.416, 14.14),e=(0.399, 24.56),w=(0.399, 24.59),
        N=[(-24.25, 13.18, 0.65), (-5.75, 13.11, 0.64), (5.6, 13.14, 0.65), (24.15, 13.18, 0.65)],
        S=[(-24.25, 13.17, 0.65), (-6.05, 12.86, 0.64), (5.6, 13.16, 0.64), (24.15, 13.18, 0.65)]),
    ends=(23.14,23.15,12.86,13.15),seed=37.1,deep=(11.4,11.2),floors=(2.0,4.78,7.52),lower=-.7,foot=-1.7,
    wall='#97a7af',low='#6f828e',gable='#b9c2c4',shingle='#4f5254',spout='#dcdfdf',cement=1.68,cementslot='stone',stonec='#8f8b84',deck='#8f8a80',
    doors=[dict(side='N',u=-.15,w=1.9,z=2.02,n=2,color='#4a2f3a',gl=(.12,.93),h=2.2),dict(side='S',u=-3.4,w=4.9,z=-.68,h=2.15,color='#d9dad5',garage=1),dict(side='S',u=.35,w=.95,z=-.68,color='#4a2f3a',hood=1),dict(side='E',u=1.7,w=1.0,z=2.1,color='#4a2f3a',hood=1,land=.06,steps=0),dict(side='W',u=-.6,w=1.0,z=.88,color='#4a2f3a',hood=1,land=.06,steps=0)],
    stoops=[(36.3,37.7,.9,2.5,2.1),(-37.5,-36.2,-1.5,.4,.88)],
    pier='#8f8b84',piers='stone',porches=[dict(side='N',u=-.15,top=5.25,half=2.0,v=13.0,rise=.25,floor=2.02)],
    vents=[(3.3,-2.3,1.3),(14.9,2.5,.45),(-15.2,-2.6,.45),(-11.1,1.6,.4),(11.6,-1.5,.4),(26.3,2.9,.4),(-26.8,-3.1,.4)],
    units=[(14.4,-10.6,0),(-14.8,-10.9,1),(14.6,10.7,1),(-15.1,10.5,0)],
    rack=(-7.6,12.4,4),benches=[(3.4,13.9,3.14),(-24.0,-13.0,0)],furn=.5,step=.4,spouts=.3,ac=.04,boxes=.12,dishes=.08,patch=.3)
build=greenleaves(P)
