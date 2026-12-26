"""Town house of 1968 north-west of the campus (toa-4766), three blocks round a court. See cloud_northwest_condos_common.py for what is
measured (roof, from the 2015 laser scan, numbers below are this building's own), what is seen and what is invented.
Painted blue: likely; mostly hidden in the drone pictures."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_condos_common import *

NAME='cloud_northwest_condos_4766';IDS=['toa-4766'];SEAT={'toa-4766':0.}
# each block: centre (u,v), turn, ridge height, low roof at the step[, where the step is]
build=building('toa-4766',[((-6.32,14.37),0,6.73,4.56,.44),((9.76,.98),1,7.03,4.86,.41),((-3.53,-15.02),0,6.72,4.57,.43)],color=SIDING,roofc=ROOF_LIGHT,seed=2)
