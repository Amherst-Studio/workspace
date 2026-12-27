"""Enfield House, Hampshire College: the block of flats of record toa-504.

MEASURED (record ring and 2015 scan): the plan; stepped volumes with flat tops at 6.4 and 9.35 m, the steep slopes
 at their east and west ends, the steps in them and where each ends; ground within 0.36 m of level.
 The door places on the east and west follow the stoops in the record.
FOUND and MADE UP: see cloud_hampshire_college_enfield_common.py. INFERRED: three storeys under the high tops, two
 under the low ones. Most entrances are on the east side.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hampshire_college_enfield_common import *
from cloud_common import slope,square

NAME='cloud_hampshire_college_enfield_a';IDS=['toa-504']

GROUND={0:(-0.06,-0.14),1:(-0.14,-0.03),2:(-0.03,-0.04),3:(-0.04,-0.0),4:(-0.0,0.0),5:(0.0,0.0),6:(0.0,0.01),
 7:(0.01,0.0),8:(0.0,-0.04),9:(-0.04,-0.14),10:(-0.14,-0.19),11:(-0.19,-0.09),12:(-0.09,-0.05),13:(-0.05,-0.17),
 14:(-0.17,-0.2),15:(-0.2,-0.14),16:(-0.14,-0.17),17:(-0.17,-0.05),18:(-0.05,-0.06),19:(-0.06,0.01),
 20:(0.01,0.03),21:(0.03,-0.01),22:(-0.01,-0.05),23:(-0.05,-0.01),24:(-0.01,-0.02),25:(-0.02,0.01),
 26:(0.01,-0.03),27:(-0.03,0.04),28:(0.04,0.03),29:(0.03,0.02),30:(0.02,0.01),31:(0.01,0.0),32:(0.0,-0.01),
 33:(-0.01,-0.03),34:(-0.03,-0.04),35:(-0.04,-0.04),36:(-0.04,-0.05),37:(-0.05,-0.04),38:(-0.04,-0.04),
 39:(-0.04,-0.01),40:(-0.01,-0.01),41:(-0.01,-0.07),42:(-0.07,-0.08),43:(-0.08,-0.23),44:(-0.23,-0.15),
 45:(-0.15,-0.19),46:(-0.19,-0.22),47:(-0.22,-0.09),48:(-0.09,-0.16),49:(-0.16,-0.07),50:(-0.07,-0.09),
 51:(-0.09,-0.01),52:(-0.01,-0.04),53:(-0.04,-0.12),54:(-0.12,-0.13),55:(-0.13,-0.06)}

# v: across the block, south to north; u: flat top from a to b. w=(u where the slope meets the top, height at the edge u0)
# v: across the block, south to north. p: the roof line along u, west to east (u, height); a u given twice is a step
M=[dict(v=(-20.39,-16.71),p=[(.6,3.4),(3.5,6.42),(9.2,6.42),(12.47,3.3)],col=PALE),
   dict(v=(-16.71,-12.97),p=[(-.64,6.42),(12.47,6.42)],col=PALE),
   dict(v=(-12.97,-8.99),p=[(-1.67,3.4),(.35,4.5),(.35,6.2),(2.3,9.33),(10.9,9.33),(13.2,5.9)],col=BLUE),
   dict(v=(-8.99,-5.35),p=[(1.51,3.2),(3.1,6.0),(3.1,9.33),(8.45,9.33),(8.65,6.1),(10.64,3.3)],col=BLUE),
   dict(v=(-5.35,-1.77),p=[(-4.47,3.3),(-2.9,5.9),(-2.9,9.33),(2.75,9.33),(2.75,6.0),(4.84,3.1)],col=OCHRE),
   dict(v=(-1.77,-.71),p=[(-5.54,5.1),(-3.75,9.35),(4.9,9.35),(7.06,5.9)],col=OCHRE),
   dict(v=(-.71,2.15),p=[(-7.63,3.6),(-5.9,4.8),(-3.75,9.35),(4.9,9.35),(7.06,5.9)],col=OCHRE),
   dict(v=(2.15,5.69),p=[(-7.63,6.46),(5.75,6.46)],col=SAGE),
   dict(v=(5.69,9.39),p=[(-6.23,3.5),(-3.3,6.42),(2.7,6.42),(5.75,3.2)],col=SAGE),
   dict(v=(9.26,13.07),p=[(-13.57,9.33),(-6.2,9.33),(-3.4,6.4),(-2.94,4.7)],col=PALE),
   dict(v=(13.07,16.88),p=[(-15.7,9.34),(-5.0,9.34),(-1.56,5.8)],col=PALE),
   dict(v=(16.88,20.67),p=[(-9.92,9.32),(-1.8,9.32)],col=GREY),
   # the small things of the outline
   dict(v=(8.64,9.26),p=[(-8.79,9.33),(-6.23,9.33)],col=PALE),
   dict(v=(-6.29,-5.35),p=[(-1.19,9.33),(1.51,9.33)],col=BLUE),
   dict(v=(-5.35,-4.58),p=[(4.84,9.33),(7.46,9.33)],col=BLUE),
   dict(v=(-21.16,-20.39),p=[(5.18,6.42),(7.99,6.42)],col=PALE),
   dict(v=(9.39,10.19),p=[(-1.62,6.4),(1.01,6.4)],col=SAGE),
   dict(v=(13.64,16.88),p=[(-17.54,3.3),(-15.7,3.9)],col=GREY),
   dict(v=(17.3,19.9),p=[(-1.8,9.32),(-1.0,9.32),(-.55,6.4)],col=GREY)]

# (side, wall line, position along it, with a hood)
DOORS=[('E',12.47,-13.9,True),('E',13.2,-10.1,True),('E',7.06,.3,True),('E',-1.56,15.0,True),('E',5.75,3.9,True),
       ('W',-4.47,-2.9,False),('W',-7.63,3.9,True),('W',-13.57,11.2,False)]
EXTRAS=[('bins','E',12.47,-16.4),('chairs','E',13.2,-12.2),('bikes','E',5.75,7.4),('bench','W',-7.63,4.9),
        ('bins','W',-7.63,1.2),('ac','E',12.47,-15.2),('ac','W',-13.57,10.0)]

build=block(M,DOORS,.43,lambda ring:slope(square(ring),GROUND),EXTRAS)
