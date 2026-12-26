"""Town house of 1968 north-west of the campus (toa-4795), three blocks round a court. See cloud_northwest_condos_common.py for what is
measured (roof, from the 2015 laser scan, numbers below are this building's own), what is seen and what is invented.
Painted blue: seen in the drone pictures. The west block's roof is lighter on the aerials."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_condos_common import *

NAME='cloud_northwest_condos_4795';IDS=['toa-4795'];SEAT={'toa-4795':0.}
# each block: centre (u,v), turn, ridge height, low roof at the step[, where the step is]
build=building('toa-4795',[((-15.11,3.68),1,6.94,4.76,.27),((.86,-9.71),0,6.71,4.49,.38),((14.22,6.39),1,6.87,4.64,.26)],color=SIDING,roofc=(ROOF_MIDDLE,ROOF_MID,ROOF_MID),seed=8)
