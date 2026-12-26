"""Town house of 1968 north-west of the campus (toa-4824), three blocks round a court. See cloud_northwest_condos_common.py for what is
measured (roof, from the 2015 laser scan, numbers below are this building's own), what is seen and what is invented.
Painted white: seen clearly in the drone pictures."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_condos_common import *

NAME='cloud_northwest_condos_4824';IDS=['toa-4824'];SEAT={'toa-4824':0.}
# each block: centre (u,v), turn, ridge height, low roof at the step[, where the step is]
build=building('toa-4824',[((3.62,15.23),0,6.90,4.74,.35),((-9.83,-.72),1,7.19,5.03,.27),((6.14,-14.19),0,6.89,4.74,.31)],color=WHITE_SIDING,roofc=ROOF_MID,seed=5)
