"""Hipped Colonial with a skewed garage wing and west drive, Amherst."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import turned, uv
from cloud_survey_08_common import angled, assemble, hip

NAME = 'cloud_survey_08_toa_15443'
IDS = ['toa-15443']
ROOF = '#697172'
SLOT = 'roof_asphalt'


def draw(m,b,lod,pieces):
    ring = uv(b['ring'],-16.1)
    volumes = [
        hip((-6.12,5.75,-5.52,14.10),6.63,(.72,.78,.71,.82),SLOT,ROOF),
        hip((-7.77,-1.95,-5.57,3.17),6.77,(1.5,1.85,.48,.50),SLOT,ROOF),
        hip((-6.38,-2.10,3.03,6.25),7.95,(1.05,1.6,.56,.56),SLOT,ROOF),
        hip((-7.06,-2.05,6.13,10.05),7.45,(1.54,1.4,.64,.60),SLOT,ROOF),
        hip((-5.15,-2.1,9.96,14.10),7.08,(1.18,1.5,.74,.72),SLOT,ROOF),
        ((5.50,6.98,-6.76,14.10),[(-.58,0,8.10)],SLOT,ROOF),
        angled(hip((-8.35,.32,-16.20,-4.32),4.65,(.75,.75,.83,1.8),SLOT,ROOF),22.5),
        hip((-5.53,6.21,-18.05,-5.49),4.30,(.62,.62,.62,.50),SLOT,ROOF),
    ]

    def facade(i,L):
        if L<2.45:
            return -.10,[]
        openings=[(L*.5,min(1.26,L*.45),.89,1.30,False)]
        if L>5.5:
            openings=[(L*.30,1.21,.94,1.31,False),(L*.69,1.21,.94,1.31,False)]
        if i in (2,6,14,16,17):
            openings += [(c,w,3.75,1.34,False) for c,w,_,_,_ in openings]
        if i==6:
            openings=[(L*.43,1.18,.12,2.10,True),(L*.75,1.18,.92,1.30,False),
                      (L*.43,1.24,3.78,1.35,False),(L*.75,1.18,3.78,1.35,False)]
        if i in (9,10) and L>4.0:
            openings=[(L*.52,min(3.53,L*.68),.11,2.25,True)]
        return -.10,openings

    assemble(m,ring,lod,volumes,facade,'#c1beb1','#dedcd1')


draw.angle = -16.1
build = turned(draw)
