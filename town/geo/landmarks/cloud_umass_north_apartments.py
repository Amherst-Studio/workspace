"""North Apartments, UMass Amherst: a third of the four L-shaped halls, toa-3610.

The record has no name; the place and the shape fit the North Residential Area. The two halls of the umass-outer batch have the same
 design, so the building code is theirs (cloud_umass_outer_north.shape); this file holds what is measured at this hall.
READ (text only): opened 2006, by Architectural Resources Cambridge; four red brick buildings of five storeys round two quadrangles.
MEASURED (2015 public laser scan): flat top at 19.25 m, the place of every gable, the twin gabled end blocks, the canopy at the outer
 corner (3.4 m), the roof units. MEASURED (record): the outline.
INFERRED: storeys of 2.95 m; windows line up with the gables; five gables on the east wall by the corner, where the scan is thin, stand as at the twin hall.
INVENTED: window sizes, the paler brick of the large bays, trim, doors, lamps, downpipes, colours. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .38 m higher, so the seat is .38.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cloud_umass_outer_north as N

NAME='cloud_umass_north_apartments';IDS=['toa-3610'];SEAT={'toa-3610':.38}
G={0:[1.13,0.97],1:[0.97,1.03],2:[1.03,0.89],3:[0.89,0.9],4:[0.9,0.49,0.55,0.41,0.29,0.28,0.39,0.47,0.48,0.46],5:[0.46,0.37,0.39,0.24,0.24,0.38,-0.06,-0.57],6:[-0.57,-0.56],7:[-0.56,-0.99],
   8:[-0.99,-1.35],9:[-1.35,-1.02],10:[-1.02,-1.21],11:[-1.21,-0.98],12:[-0.98,-0.99],13:[-0.99,-0.15,0.06,0.08,-0.03,0.13,0.15],14:[0.15,0.11],15:[0.11,0.14],16:[0.14,0.17],17:[0.17,0.19],
   18:[0.19,0.21],19:[0.21,0.25],20:[0.25,0.24],21:[0.24,0.34],22:[0.34,0.23],23:[0.23,0.37],24:[0.37,0.43],25:[0.43,0.44],26:[0.44,0.43],27:[0.43,0.46,0.52,0.49,0.51,0.62,0.6,0.53,0.47,0.45,0.45,0.64],
   28:[0.64,0.68],29:[0.68,0.65],30:[0.65,0.68],31:[0.68,0.64],32:[0.64,0.56],33:[0.56,0.69],34:[0.69,0.98],35:[0.98,1.13]}
N.B['toa-3610']=dict(a=23.6,lift=.26,foot=-1.2,
     ring=[(2.3,39.45),(2.3,-7.5),(-34.45,-7.5),(-34.45,-10.95),(-37.83,-10.95),(-37.83,-19.0),(-34.45,-19.0),(-34.45,-22.68),(10.91,-22.68),(10.91,-21.3),(17.75,-21.3),(17.75,39.45),(14.3,39.45),(14.3,42.8),(6.05,42.8),(6.05,39.45)],
     walls={0:('v',(37.15,-1),[(37.05,1),(32.4,0),(27.2,0),(22.5,1),(17.3,0),(12.1,0),(7.6,1),(2.8,0),(-3.4,0)]),
            1:('u',(-1,-32.25),[(-.45,0),(-6.7,0),(-12.5,0),(-17.4,1),(-21.85,0),(-27.55,0),(-32.0,1)]),
            7:('u',(-32.25,0),[(-32.1,1),(-27.7,0),(-22.2,0),(-17.9,1),(-12.7,0),(-7.1,0),(-1.0,0),(4.3,0),(8.8,1)]),
            10:('v',(0,37.15),[(-18.6,1),(-14.1,0),(-8.6,0),(-3.0,0),(2.8,0),(7.6,1),(12.2,0),(17.3,0),(22.4,1),(27.0,0),(32.5,0),(37.1,1)])},
     flat=[(6.28,37.15),(6.28,-11.48),(-32.25,-11.48),(-32.25,-18.7),(10.91,-18.7),(10.91,-18.98),(13.77,-18.98),(13.77,37.15)],
     step=((10.91,-22.68),(10.91,-21.3)),
     ends=[((14.3,39.45),(6.05,39.45),(0,1)),((-34.45,-10.95),(-34.45,-19.0),(-1,0))],
     porch=(10.95,16.7,-24.65,-21.3,3.14),door=9,well=None,
     units=[(-6.9,-4.7,-17.8,-14.8,20.25),(0,1.6,-17.1,-15.3,20.05),(6.9,8.3,-9.8,-8.4,20.35),(9.6,10.8,-10,-8.2,19.6),(9.8,11.8,2.1,5.0,20.05),(9.6,11.9,9.5,12.0,20.25)],
     G={k:[x-.38 for x in r] for k,r in G.items()})
build=N.build
