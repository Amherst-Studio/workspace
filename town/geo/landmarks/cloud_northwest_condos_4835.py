"""Town house of 1968 north-west of the campus (toa-4835), three blocks round a court. See cloud_northwest_condos_common.py for what is
measured (roof, from the 2015 laser scan, numbers below are this building's own), what is seen and what is invented.
Painted blue: its south wall shows in the complex's drone pictures."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_condos_common import *

NAME='cloud_northwest_condos_4835';IDS=['toa-4835'];SEAT={'toa-4835':0.}
# each block: centre (u,v), turn, ridge height, low roof at the step[, where the step is]
build=building('toa-4835',[((-6.18,14.47),0,6.84,4.70),((9.77,.88),1,6.85,4.71),((-3.74,-14.93),0,6.83,4.69)],color=SIDING,roofc=ROOF_LIGHT,seed=0)
