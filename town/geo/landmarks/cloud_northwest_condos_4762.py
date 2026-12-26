"""Town house of 1968 north-west of the campus (toa-4762), three blocks round a court. See cloud_northwest_condos_common.py for what is
measured (roof, from the 2015 laser scan, numbers below are this building's own), what is seen and what is invented.
Painted blue: likely; mostly hidden in the drone pictures."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_condos_common import *

NAME='cloud_northwest_condos_4762';IDS=['toa-4762'];SEAT={'toa-4762':0.}
# each block: centre (u,v), turn, ridge height, low roof at the step[, where the step is]
# the middle block's scan differs: one half's low roof is flatter, the other half has steep slopes down to both eaves and a middle ridge
NORTH={-1:[(-7.8,2.60),(-3.04,6.73),(.55,5.55),(.55,3.94),(7.8,3.15)],1:[(-7.8,2.90),(-4.0,6.10),(-.2,7.90),(3.5,6.45),(7.8,2.80)]}
build=building('toa-4762',[((-14.32,-6.17),1,6.67,4.45,.25),((-.95,9.96),0,6.73,3.94,.55,NORTH),((15.04,-3.65),1,6.85,4.60,.27)],color=SIDING,roofc=ROOF_MIDDLE,seed=3)
