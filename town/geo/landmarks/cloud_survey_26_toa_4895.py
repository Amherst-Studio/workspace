"""LOOKS UNPROVEN. Aerial-verified 1987 residence with transverse wings.
The lidar fixes the three ridge directions and levels. Joinery is inferred.
"""
import os
import sys

from shapely.geometry import box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_26_common import house
from old_campus_common import turned, uv

NAME = 'cloud_survey_26_toa_4895'
IDS = ['toa-4895']
ANGLE = -39.64

# Tall central gable and lower wings. The low northern wing cuts across
# the tall gable at its end. The southern wing carries a lower ridge.
SECTIONS = (
    (box(-5.48,-5.48,5.1,4.71), ((.635,0,8.89),(-.66,0,8.57))),
    (box(-7.55,-7.42,5.1,4.3), ((.066,0,3.94),)),
    (box(-5.40,-8.63,5.1,-5.48), ((0,.90,10.65),(.635,0,8.89),(-.66,0,8.57))),
    (box(-12.45,3.45,5.15,12.0), ((0,.65,.53),(0,-.65,10.48))),
    (box(-.72,-12.6,14.6,-5.05), ((0,.62,10.64),(0,-.62,-.27))),
)
GRADES = (-.03,0,.03,-.02,-.15,-.21,-.40,-.22,-.12,-.13,-.17,-.15)
OPENINGS = {
    0: ((2.5,.97,.78,2.18,'window'),(5.9,.97,.78,2.18,'window')),
    1: ((2.25,1.15,.85,2.08,'window'),),
    2: ((1.35,.92,.76,2.16,'window'),(3.22,.92,.76,2.16,'window'),
        (5.00,.92,.76,2.16,'window'),(9.28,.92,.76,2.16,'window'),
        (7.12,1.05,.21,2.31,'entry')),
    3: ((2.5,1.60,-.03,2.07,'entry'),),
    5: ((3.,1.55,.77,1.95,'window'),(7.9,1.02,.04,2.14,'entry'),
        (12.2,1.17,.77,1.95,'window')),
    6: ((2.25,2.4,-.04,2.09,'garage'),(5.03,2.4,-.04,2.09,'garage')),
    10: ((3.4,1.15,.81,2.01,'window'),(7.1,1.15,.81,2.01,'window'),
         (11.4,1.15,.81,2.01,'window')),
    11: ((3.0,1.21,.9,2.05,'window'),(7.5,1.21,.9,2.05,'window'),
         (12.4,1.48,.8,2.06,'window')),
}


def draw(m, b, lod, pieces):
    house(m, uv(b['ring'], ANGLE), SECTIONS, GRADES, OPENINGS,
          ('#8299ae','#f0ebdb','#79766e'), lod, eaves=.32, close_returns=True,
          fronts={2: ('open', '#333a49')})
    m.box(-4.3,-3.79,7.80,8.28,5.27,5.91,'brick','#71645c','d')


draw.angle = ANGLE
build = turned(draw)
