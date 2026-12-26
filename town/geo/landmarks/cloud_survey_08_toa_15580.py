"""Brick Colonial with a west wing and descending south roofs, Amherst."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import turned, uv
from cloud_survey_08_common import assemble, hip

NAME = 'cloud_survey_08_toa_15580'
IDS = ['toa-15580']
ROOF = '#747873'
SLOT = 'roof_asphalt'


def draw(m,b,lod,pieces):
    ring = uv(b['ring'],-16.7)
    volumes = [
        hip((-5.06,11.09,-5.44,10.76),6.95,(.54,.63,.57,.53),SLOT,ROOF),
        hip((-14.90,-4.78,-2.36,7.27),4.63,(1.76,2.2,.59,.64),SLOT,'#707671'),
        hip((-4.88,6.17,-11.15,-5.26),3.54,(.49,.57,1.24,1.78),SLOT,'#8c9086'),
        hip((-2.45,4.00,-16.19,-10.94),3.33,(.53,.54,.78,.83),SLOT,'#85877e'),
        ((10.99,12.55,.51,4.83),[(-.17,0,5.90)],SLOT,'#70766f'),
    ]

    def facade(i,L):
        if L<2.16:
            return .04,[]
        centers = (L*.26,L*.51,L*.76) if L>=8 else ((L*.34,L*.70) if L>=5 else (L*.5,))
        windows = [(x,1.26,.93,1.36,False) for x in centers]
        if i in (13,15,16,17,10,11):
            windows += [(x,1.22,3.82,1.35,False) for x in centers]
        if i==13:
            openings=[(L*.51,1.20,.15,2.10,True)]
            return .04,openings
        if i==16:
            windows=[(L*.24,1.23,.94,1.34,False),(L*.51,1.20,.94,1.34,False),
                     (L*.75,1.23,.94,1.34,False)]+[(x,1.18,3.83,1.28,False) for x in centers]
        if i==1:
            windows=[(L*.29,2.73,.17,2.22,True),(L*.73,2.73,.17,2.22,True)]
        return .04,windows

    assemble(m,ring,lod,volumes,facade,'#917063','#d7d0bf','brick')


draw.angle = -16.7
build = turned(draw)
