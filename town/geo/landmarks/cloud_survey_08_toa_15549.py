"""Wood-shingle farmhouse with a russet roof and north drive, Amherst."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import turned, uv
from cloud_survey_08_common import assemble, hip

NAME = 'cloud_survey_08_toa_15549'
IDS = ['toa-15549']
ROOF = '#a97061'
SLOT = 'roof_asphalt'


def draw(m,b,lod,pieces):
    ring = uv(b['ring'],13.45)
    volumes = [
        hip((-.55,13.63,-10.36,4.69),2.74,(2.80,2.80,.72,.75),SLOT,ROOF),
        hip((-15.45,-.27,-7.18,.47),3.37,(.53,2.80,.77,.81),SLOT,'#a36e60'),
        hip((-14.06,-7.96,-11.36,1.75),3.35,(.98,.93,2.80,2.80),SLOT,'#ae7665'),
        hip((-8.57,4.46,6.50,14.88),4.42,(2.80,2.80,.78,.78),SLOT,'#a16c60'),
        hip((-.44,4.46,.33,7.21),3.49,(.72,.77,2.80,2.80),SLOT,'#a97462'),
        hip((2.98,8.50,-8.30,4.69),5.65,(.67,1.52,2.80,2.00),SLOT,'#ad7667'),
    ]

    def facade(i,L):
        if L<2.15:
            return -.16,[]
        centers=(L*.29,L*.71) if L>5.25 else (L*.48,)
        openings=[(x,min(1.37,L*.43),.92,1.38,False) for x in centers]
        if i in (0,11,17,18,19) and L>5:
            openings += [(x,1.18,3.54,1.18,False) for x in centers]
        if i==1 and L>6:
            openings=[(L*.24,2.70,.06,2.21,True),(L*.70,2.70,.06,2.21,True)]
        if i==4:
            openings=[(L*.62,1.07,.10,2.10,True)]
        if i==19:
            openings += [(L*.48,1.08,.11,2.10,True)]
        return -.16,openings

    assemble(m,ring,lod,volumes,facade,'#9f9482','#cbc1ab','wall_shingle')


draw.angle = 13.45
build = turned(draw)
