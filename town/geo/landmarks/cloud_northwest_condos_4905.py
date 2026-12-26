"""Town house of 1968 north-west of the campus (toa-4905), three blocks round a court. See cloud_northwest_condos_common.py for what is
measured (roof, from the 2015 laser scan, numbers below are this building's own), what is seen and what is invented.
Painted blue: a guess from its neighbours; trees hide it in the drone pictures."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_condos_common import *

NAME='cloud_northwest_condos_4905';IDS=['toa-4905'];SEAT={'toa-4905':0.}
# each block: centre (u,v), turn, ridge height, low roof at the step[, where the step is]
# one half of the middle block has no step in the scan: one long slope from the ridge to the eave
NORTH={1:[(-7.8,2.55),(-2.4,6.90),(7.8,3.15)]}
build=building('toa-4905',[((-14.26,-6.19),1,6.82,4.57,.40),((-1.20,9.80),0,6.73,4.52,.30,NORTH),((15.14,-3.52),1,6.85,4.58,.38)],color=SIDING,roofc=ROOF_MID,seed=6)
