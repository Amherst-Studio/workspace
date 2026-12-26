"""Town house of 1968 north-west of the campus (toa-4859), three blocks round a court. See cloud_northwest_condos_common.py for what is
measured (roof, from the 2015 laser scan, numbers below are this building's own), what is seen and what is invented.
Painted white: seen clearly in the drone pictures."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_condos_common import *

NAME='cloud_northwest_condos_4859';IDS=['toa-4859'];SEAT={'toa-4859':0.}
# each block: centre (u,v), turn, ridge height, low roof at the step[, where the step is]
build=building('toa-4859',[((3.48,15.06),0,7.02,4.77,.32),((-9.83,-.99),1,6.92,4.72,.13),((6.25,-14.27),0,6.75,4.55,.28)],color=WHITE_SIDING,roofc=ROOF_MID,seed=7)
