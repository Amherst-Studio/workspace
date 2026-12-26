"""Enfield House, Hampshire College: the block of flats of record toa-493.

MEASURED (record ring and 2015 scan): the plan; stepped volumes with flat tops at 6.3 and 9.1 m, the steep slopes at
 their east and west ends and where each ends; ground within 0.36 m of level. The door places follow the stoops and
 the deck in the record.
FOUND and MADE UP: see cloud_hampshire_college_enfield_common.py. INFERRED: three storeys under the high tops, two
 under the low ones. Entrances: three on the east side, two on the west.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hampshire_college_enfield_common import *
from cloud_common import slope,square

NAME='cloud_hampshire_college_enfield_b';IDS=['toa-493']

GROUND={0:(-0.07,-0.07),1:(-0.07,-0.06),2:(-0.06,-0.07),3:(-0.07,-0.05),4:(-0.05,-0.04),5:(-0.04,-0.09),6:(-0.09,0.05),
 7:(0.05,-0.04),8:(-0.04,-0.01),9:(-0.01,0.07),10:(0.07,0.01),11:(0.01,-0.02,-0.1),12:(-0.1,-0.06),
 13:(-0.06,-0.13),14:(-0.13,-0.2),15:(-0.2,-0.17),16:(-0.17,-0.2),17:(-0.2,-0.07),18:(-0.07,-0.1),
 19:(-0.1,-0.04),20:(-0.04,-0.12),21:(-0.12,-0.11),22:(-0.11,-0.22),23:(-0.22,-0.23),24:(-0.23,-0.36),
 25:(-0.36,-0.16),26:(-0.16,-0.18),27:(-0.18,-0.1),28:(-0.1,-0.09),29:(-0.09,-0.11),30:(-0.11,-0.1),
 31:(-0.1,-0.12),32:(-0.12,-0.11),33:(-0.11,-0.12),34:(-0.12,-0.12),35:(-0.12,-0.11),36:(-0.11,-0.11),
 37:(-0.11,-0.14),38:(-0.14,-0.09),39:(-0.09,-0.07),40:(-0.07,-0.07)}

M=[dict(v=(-14.95,-11.37),p=[(-7.38,3.4),(-4.1,6.22),(.9,6.22),(4.58,2.9)],col=BLUE),
   dict(v=(-11.37,-7.64),p=[(-7.38,6.33),(5.8,6.33)],col=BLUE),
   dict(v=(-7.64,-4.96),p=[(-9.25,6.4),(-7.5,9.11),(1.1,9.11),(3.25,5.9),(3.25,3.9),(5.35,2.9)],col=PALE),
   dict(v=(-4.96,-3.61),p=[(-9.25,6.4),(-7.5,9.12),(1.1,9.12),(2.4,7.2),(3.12,6.2)],col=PALE),
   dict(v=(-3.61,.04),p=[(-6.69,4.0),(-5.45,5.9),(-5.45,9.11),(.15,9.11),(.15,5.5),(2.06,2.8)],col=OCHRE),
   dict(v=(.04,.79),p=[(-3.63,9.1),(-1.08,9.1)],col=OCHRE),
   dict(v=(.04,3.66),p=[(-.62,3.7),(.6,5.4),(.6,9.11),(6.2,9.11),(6.2,6.0),(8.05,3.0)],col=SAGE),
   dict(v=(3.66,7.7),p=[(-3.28,6.2),(-1.55,9.13),(7.2,9.13),(9.0,6.2)],col=SAGE),
   dict(v=(7.35,7.7),p=[(-6.26,6.33),(-3.28,6.33)],col=GREY),
   dict(v=(7.7,9.99),p=[(-6.26,6.33),(6.35,6.33),(7.0,3.8),(9.0,2.8)],col=GREY),
   dict(v=(9.99,11.23),p=[(-6.26,6.34),(6.82,6.34)],col=PALE),
   dict(v=(11.23,14.82),p=[(-6.26,3.5),(-3.2,6.32),(1.8,6.32),(5.53,3.0)],col=PALE),
   dict(v=(14.82,15.65),p=[(-1.64,6.31),(.84,6.31)],col=PALE)]

DOORS=[('E',4.58,-12.4,False),('E',2.06,-2.6,True),('E',8.05,2.7,True),('W',-9.25,-6.1,True),('W',-3.28,5.0,True)]
EXTRAS=[('bins','E',5.8,-9.6),('bikes','E',5.8,-8.0),('chairs','E',2.06,-1.2),('bench','W',-7.38,-10.4),
        ('bins','W',-6.26,8.6),('ac','W',-7.38,-9.0),('ac','E',9.0,4.6),
        ('deck','W',-3.28,5.0)]

build=block(M,DOORS,.25,lambda ring:slope(square(ring),GROUND),EXTRAS)
