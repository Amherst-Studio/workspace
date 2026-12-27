"""Town house of 1968 north-west of the campus (toa-4758), three blocks round a court. See cloud_northwest_condos_common.py for what is
measured (roof, from the 2015 laser scan, numbers below are this building's own), what is seen and what is invented.
Painted blue: seen in the drone pictures."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_condos_common import *

NAME='cloud_northwest_condos_4758';IDS=['toa-4758'];SEAT={'toa-4758':0.}
# each block: centre (u,v), turn, ridge height, low roof at the step[, where the step is]
build=building('toa-4758',[((3.70,15.30),0,6.76,4.60,.30),((-9.83,-.59),1,6.75,4.60,.30),((6.13,-14.12),0,6.73,4.58,.30)],color=SIDING,roofc=ROOF_LIGHT,seed=4)
