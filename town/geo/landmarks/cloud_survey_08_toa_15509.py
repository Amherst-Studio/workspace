"""Clapboard Colonial with an angled drive wing and east terrace, Amherst."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import turned, uv
from cloud_survey_08_common import angled, assemble, hip

NAME = 'cloud_survey_08_toa_15509'
IDS = ['toa-15509']
ROOF = '#747b75'
SLOT = 'roof_asphalt'


def draw(m,b,lod,pieces):
    ring = uv(b['ring'],-4.1)
    volumes = [
        hip((-4.44,6.03,2.38,13.89),6.39,(.60,1.25,2.80,2.80),SLOT,ROOF),
        hip((4.55,11.79,2.43,13.88),5.95,(2.80,2.30,.85,.74),SLOT,'#707770'),
        hip((-4.08,5.97,-10.04,4.32),5.71,(.70,.97,1.05,2.80),SLOT,'#777e76'),
        angled(hip((-16.20,-3.01,-10.99,-2.0),3.80,(.79,.83,2.80,2.80),SLOT,'#798075'),22.4),
        hip((-13.98,3.12,-16.35,-4.10),3.17,(.48,1.73,.69,1.63),SLOT,'#757c73'),
    ]

    def facade(i,L):
        if L<2.10:
            return -.07,[]
        centers=(L*.28,L*.72) if L>5.5 else (L*.51,)
        openings=[(x,min(1.57,L*.42),.96,1.29,False) for x in centers]
        if i in (0,1,2,3,8,14,15):
            openings += [(x,min(1.41,L*.40),3.79,1.21,False) for x in centers]
        if i==4:
            openings=[(L*.46,1.15,.14,2.10,True),(L*.47,1.31,3.70,1.31,False)]
        if i==10:
            openings=[(L*.26,2.64,.06,2.23,True),(L*.72,2.64,.06,2.23,True)]
        if i in (13,14) and L>5:
            openings=[(L*.42,2.04,.12,2.12,True),(L*.76,1.18,1.04,1.20,False)]
        return -.07,openings

    assemble(m,ring,lod,volumes,facade,'#bbbcb1','#dcdcd1')


draw.angle = -4.1
build = turned(draw)
