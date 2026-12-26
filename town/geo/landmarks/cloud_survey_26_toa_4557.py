"""LOOKS UNPROVEN. Aerial-verified residence built in 2005.
Main ridge, west gable, east hip and south projection fitted to the survey.
Walls, openings and door hardware are inferred.
"""
import os
import sys

from shapely.geometry import box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_26_common import house
from old_campus_common import turned, uv

NAME = 'cloud_survey_26_toa_4557'
IDS = ['toa-4557']
ANGLE = 7.99
COLORS = ('#e1c388', '#f5eddb', '#998b80')

# Overlapping planar masses. The west ridge runs across the main house ridge.
SECTIONS = (
    (box(-11.4,-8.1,0.0,11.3), ((.73,0,11.53),(-.73,0,2.85),(0,.79,6.05))),
    (box(-9.0,-8.1,14.1,4.2), ((0,.76,9.11),(0,-.76,6.93),(-.72,0,13.94),(.88,0,11.10))),
    (box(-5.8,-10.2,.47,-5.3), ((.75,0,7.52),(-.75,0,3.40))),
)
GRADES = (0.,-.08,-.10,-.10,-.04,-.45,-1.10,-1.32,-.65,-.15,.04,.02,-.04,0.)
OPENINGS = {
    0: ((2.15,1.05,.88,2.05,'window'),(6.4,1.4,.88,2.05,'window')),
    3: ((1.4,1.1,.85,2.05,'window'),(4.3,1.1,.85,2.05,'window')),
    5: ((2.8,1.65,.04,2.15,'entry'),(6.2,1.2,.72,1.95,'window')),
    8: ((2.8,1.12,.67,1.93,'window'),(6.05,1.12,.67,1.93,'window')),
    9: ((1.68,.93,.83,2.22,'window'),(4.05,.93,.83,2.22,'window'),
        (6.38,.93,.83,2.22,'window'),(8.06,.93,.83,2.22,'window'),
        (11.45,1.11,.11,2.21,'entry')),
    11: ((2.7,2.4,.05,2.17,'garage'),(6.75,2.4,.05,2.17,'garage')),
    12: ((4.5,1.15,.88,2.00,'window'),),
}


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    house(m, ring, SECTIONS, GRADES, OPENINGS, COLORS, lod, eaves=.34, fronts={9: ('portico', '#8c4c3c')})
    m.box(-2.55,-1.92,-2.69,-2.12,7.05,8.02,'brick','#72605a','d')


draw.angle = ANGLE
build = turned(draw)
