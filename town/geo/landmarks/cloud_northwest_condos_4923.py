"""Town house of 1968 north-west of the campus (toa-4923), three blocks round a court. See cloud_northwest_condos_common.py for what is
measured (roof, from the 2015 laser scan, numbers below are this building's own), what is seen and what is invented.
Painted blue: seen in the drone pictures."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_condos_common import *

NAME='cloud_northwest_condos_4923';IDS=['toa-4923'];SEAT={'toa-4923':0.}
# each block: centre (u,v), turn, ridge height, low roof at the step[, where the step is]
build=building('toa-4923',[((-14.26,-6.24),1,6.83,4.62),((-1.04,9.95),0,6.85,4.64),((15.12,-3.42),1,7.02,4.81)],color=SIDING,roofc=ROOF_LIGHT,seed=1)
