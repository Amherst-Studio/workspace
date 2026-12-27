"""Hipped Georgian Colonial mass on the west drive, Amherst.

MEASURED: Tall central hip with lower north and south roofs and stepped east
wings. MassGIS imagery verifies the charcoal roof and west drive.
INFERRED: Wall finish and individual openings.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import turned, uv
from cloud_survey_08_common import assemble, hip

NAME = 'cloud_survey_08_toa_15398'
IDS = ['toa-15398']
ROOF = '#747a78'
SLOT = 'roof_asphalt'


def draw(m,b,lod,pieces):
    ring = uv(b['ring'],-3.1)
    volumes = [
        hip((-7.08,3.60,-7.15,6.56),6.59,(.65,.70,.65,.64),SLOT,ROOF),
        hip((-6.10,7.80,5.96,13.61),3.88,(2.2,.68,.57,.67),SLOT,ROOF),
        hip((-5.1,2.71,5.51,11.71),4.09,(.63,.64,1.5,1.38),SLOT,ROOF),
        hip((-6.13,5.50,-14.37,-6.76),3.80,(1.28,.57,.82,.69),SLOT,ROOF),
        hip((-5.28,4.75,-11.65,-6.70),3.85,(.62,.60,1.95,2.00),SLOT,ROOF),
        hip((3.40,6.80,-6.85,-.74),3.84,(2.0,2.0,.56,.78),SLOT,ROOF),
        ((3.36,5.34,-.83,6.10),[(-.28,0,5.33)],SLOT,ROOF),
        ((-8.00,-6.61,-2.53,1.86),[(.33,0,6.78)],SLOT,ROOF),
    ]

    def facade(i,L):
        if L<2.7:
            return -.05,[]
        windows=[(L*.52,min(1.35,L*.40),.91,1.32,False)]
        if L>5.2:
            windows=[(L*.29,1.20,.92,1.28,False),(L*.70,1.20,.92,1.28,False)]
        if i in (3,4,7,8,14,16,17):
            windows += [(c,w,3.73,1.22,False) for c,w,_,_,_ in windows]
        if i==5 and L>3:
            windows=[(L*.50,1.10,.10,2.10,True)]
        if i in (11,12) and L>4:
            windows=[(L*.49,min(3.50,L*.68),.13,2.38,True)]
        return -.05,windows

    assemble(m,ring,lod,volumes,facade,'#b5b6a9','#dedbd0')


draw.angle = -3.1
build = turned(draw)
