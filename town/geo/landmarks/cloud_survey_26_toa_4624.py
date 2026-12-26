"""LOOKS UNPROVEN. 2003 residence with a hip-roofed diagonal projection."""
import math
import os
import sys

from shapely.affinity import rotate
from shapely.geometry import box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_26_common import house
from old_campus_common import turned, uv

NAME = 'cloud_survey_26_toa_4624'
IDS = ['toa-4624']
ANGLE = -15.56


def diagonal_roof():
    """The survey ridge on the southwest projection is about 57° off the main axis."""
    angle = 57.3
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    planes = ((0,.42,5.84),(0,-.42,3.90),(.72,0,14.64))
    return (rotate(box(-15.62,-5.73,-2.88,.37), angle, origin=(0,0)),
            tuple((a*c-b*s,a*s+b*c,z) for a,b,z in planes))


SECTIONS = (
    (box(-16.2,-4.7,-7.3,5.56), ((.752,0,14.89),(-.752,0,-3.25))),
    (box(-11.92,-2.7,-3.55,4.83), ((0,.62,4.20),(0,-.62,6.25))),
    (box(-4.22,-5.66,9.61,9.50), ((0,.285,7.365),(0,-.279,7.875),(0,-1.24,14.07))),
    (box(-4.14,6.35,9.30,9.57), ((0,-.065,4.16),)),
    (box(8.72,-4.13,15.7,7.10), ((0,.56,5.96),(0,-.399,6.02))),
    (box(5.45,1.5,10.03,6.77), ((.62,0,3.05),(-.62,0,12.69))),
    (box(-4.01,2.9,-.16,6.77), ((.62,0,9.02),(-.62,0,5.98))),
    diagonal_roof(),
)
GRADES = (-.08,-.07,-.03,.06,.15,.18,.19,.17,.13,.08,.06,.03,.06,
          .08,.10,-.10,-.26,-.70,-1.20,-1.06,-.93,-.52,-.33,-.29,-.17)
OPENINGS = {
    2: ((2.15,2.33,.03,2.15,'garage'),(5.53,2.33,.03,2.15,'garage')),
    3: ((3.8,1.28,.90,2.12,'window'),(7.2,1.28,.90,2.12,'window')),
    4: ((3.0,1.46,.88,2.02,'window'),(5.75,1.46,.88,2.02,'window')),
    6: ((1.65,1.00,.35,2.45,'entry'),),
    8: ((2.2,1.20,.83,2.08,'window'),(5.3,1.20,.83,2.08,'window')),
    10: ((1.4,1.1,.83,2.08,'window'),),
    12: ((1.8,1.1,.83,2.08,'window'),),
    14: ((2.5,1.6,.24,2.34,'entry'),),
    15: ((1.8,1.10,.92,2.09,'window'),(5.3,1.54,.80,2.10,'window'),
         (1.85,1.10,3.36,4.53,'window'),(5.4,1.20,3.36,4.53,'window')),
    17: ((3.1,1.55,-.29,1.81,'entry'),),
    18: ((2.65,1.3,.54,1.76,'window'),(6.08,1.3,.54,1.76,'window')),
    21: ((2.6,1.69,.11,2.21,'entry'),),
    23: ((1.65,.94,.72,2.12,'window'),(3.95,.94,.72,2.12,'window'),
         (6.24,.94,.72,2.12,'window'),(8.55,.94,.72,2.12,'window'),
         (11.03,1.10,.10,2.20,'entry')),
}


def draw(m, b, lod, pieces):
    house(m, uv(b['ring'], ANGLE), SECTIONS, GRADES, OPENINGS,
          ('#aab38b','#f2e8d7','#90918d'), lod, eaves=.32,
          fronts={23: ('bracket', '#416452')})
    for x in (-2.47, 7.76):
        if not lod:
            m.box(x-.54,x+.54,6.76,6.83,6.14,7.07,'wood','#f2e8d7','f')
            m.box(x-.43,x+.43,6.83,6.852,6.25,6.97,'glass','#495251','f')
            m.box(x-.43,x+.43,6.852,6.867,6.57,6.62,'wood','#f2e8d7','f')
    m.box(4.08,4.63,-1.97,-1.39,6.77,7.43,'brick','#756f68','d')


draw.angle = ANGLE
build = turned(draw)
