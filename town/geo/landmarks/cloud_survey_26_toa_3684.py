"""LOOKS UNPROVEN. 1985 residence with dormered center and contrasting roof faces."""
import os
import sys

from shapely.geometry import box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_26_common import house
from old_campus_common import turned, uv

NAME = 'cloud_survey_26_toa_3684'
IDS = ['toa-3684']
ANGLE = -29.35
BRIGHT_CENTER = (-.58,0,8.57)
BRIGHT_SOUTH = (-.065,0,6.62)
BASE_ROOFS = (
    (box(-8.0,-6.65,4.96,6.84), ((.612,0,8.99), BRIGHT_CENTER)),
    (box(-5.02,10.0,3.52,18.93), ((0,.92,-5.30),(0,-1.11,24.19))),
    (box(-5.05,6.4,4.95,11.2), ((.393,0,5.51),(-.81,0,7.75))),
    (box(-1.81,-18.65,7.02,-10.12).union(box(-1.81,-10.12,4.77,-6.38)),
     ((.68,0,5.23), BRIGHT_SOUTH)),
    (box(4.62,-9.37,7.91,-4.26), ((-.24,0,5.22),)),
)
# Three roof windows stand along the west slope. Their transverse ridges
# enter the main pitch upslope, with skirts on the exposed fronts.
DORMERS = tuple(
    (box(-6.42, y-1.03, -3.62, y+1.03), (
        (0,.85,6.68-.85*y), (0,-.85,6.68+.85*y)))
    for y in (-4.03, .31, 4.52)
)
GRADES = (-.23,-.44,-.32,-.25,-.30,-.21,-.19,-.29,-.27,-.20,-.19,-.22,-.15,0.,.08,-.08)
OPENINGS = {
    0: ((2.9,1.08,.68,1.93,'window'),(5.7,1.08,.68,1.93,'window')),
    1: ((2.35,2.34,-.16,2.00,'garage'),(5.64,2.34,-.16,2.00,'garage')),
    2: ((3.1,1.12,.75,1.95,'window'),(8.8,.99,-.08,2.02,'entry')),
    4: ((1.52,.94,.73,2.13,'window'),(3.52,.94,.73,2.13,'window'),
        (6.1,1.10,-.02,2.08,'entry'),(8.76,.94,.73,2.13,'window'),
        (10.75,.94,.73,2.13,'window')),
    6: ((2.85,.91,.65,2.05,'window'),(5.04,.91,.65,2.05,'window'),
        (7.6,1.01,-.09,2.01,'entry')),
    7: ((2.05,1.16,.67,1.87,'window'),(6.25,1.16,.67,1.87,'window')),
    12: ((2.45,1.6,.05,2.15,'entry'),),
    14: ((2.25,1.12,.78,1.99,'window'),(6.1,1.8,.04,2.15,'entry'),
         (10.75,1.45,.78,1.99,'window')),
}


def covering(plane):
    if plane in (BRIGHT_CENTER, BRIGHT_SOUTH):
        return 'roof_seam', '#d7d2c4'
    return 'roof_asphalt', '#85817a'


def draw(m, b, lod, pieces):
    house(m, uv(b['ring'], ANGLE), BASE_ROOFS+DORMERS, GRADES, OPENINGS,
          ('#ce8a75','#fff3df',covering), lod, eaves=.34,
          fronts={4: ('portico', '#7d4338')})
    if not lod:
        for y in (-4.03, .31, 4.52):
            m.box(-6.465,-6.418,y-.38,y+.38,5.72,6.29,'paint','#fff3df','r')
            m.box(-6.480,-6.465,y-.29,y+.29,5.79,6.22,'glass','#40494b','r')
            m.box(-6.488,-6.480,y-.29,y+.29,5.98,6.02,'wood','#fff3df','r')


draw.angle = ANGLE
build = turned(draw)
