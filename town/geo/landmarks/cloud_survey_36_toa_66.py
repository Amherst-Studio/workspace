"""1994 hip-roof residence. LOOKS UNPROVEN.

Surveyed roof wings and wrapped footprint, with the driveway and curved
approach seen in MassGIS. Inferred openings and materials below the eaves.
"""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from cloud_survey_36_common import hipped_roofs
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_36_toa_66'
IDS = ['toa-66']
ANGLE = -16.5
SIDING = '#c1b49e'
CASING = '#e4dcc8'
ROOF = '#827f73'
TOP = 2.57
WINGS = (
    ((-8.72,-7.53,4.96,8.65),(3.22,.887,.701,1.12,1.148)),
    ((-11.49,-.61,-3.23,4.58),(4.27,.967,.949,1.597,.859)),
    ((-10.30,-.05,-2.81,8.28),(3.67,.701,1.067,1.194,1.017)),
    ((-6.57,4.85,4.97,12.80),(3.29,.653,.662,1.482,1.066)),
    ((3.56,3.22,7.18,8.27),(3.43,.945,1.121,.588,.601)),
    ((.64,-7.67,5.01,-3.70),(3.44,.88,.304,.629,.8)),
    ((3.31,-11.48,13.47,-3.94),(3.13,.745,.727,.725,.744)),
)


def draw(mesh,record,lod,pieces):
    ring = uv(record['ring'],ANGLE)
    front_bay = (((-4.7,-10.3),(-2.33,-11.21),(-1.37,-11.21),
                  (.84,-10.2),(.84,-5.7),(-4.7,-5.7)),4.14,1.03)
    hipped_roofs(mesh,ring,WINGS,TOP,lod,ROOF,SIDING,CASING,'clapboard',
                 angled_bays=(front_bay,))
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            ops = []
            windows = {3:(.25,.73),4:(.5,),6:(.28,.70),10:(.31,.68),
                       11:(.5,),12:(.52,),13:(.5,),17:(.5,),22:(.4,),
                       23:(.25,.72),24:(.25,.72),26:(.24,.74),30:(.20,.50,.79)}
            for x in windows.get(i,()):
                width = .84 if L<3 else 1.03
                if width/2 < L*min(x,1-x):
                    ops.append(W(L*x,width,.67,2.10,frame=CASING,bars=(0,1),
                                 head=None,sill=False,depth=.15,glass='#414b46'))
            if i in (19,25):
                ops.append(W(L*.53,1.03,.10,2.23,door=True,frame=CASING,
                             head=None,depth=.18))
            wall(f,L,-.90,TOP,SIDING,ops,lod,'clapboard')
            if i == 21:
                for t in (.27,.73):
                    x = L*t
                    bx(f,x-1.67,x+1.67,0,.08,-.28,2.27,CASING,'wood','b')
                    q(f,x-1.59,x+1.59,-.27,2.20,.085,'#a8a28d','wood')
                    if lod == 0:
                        for z in (.12,.63,1.14,1.65):
                            q(f,x-1.58,x+1.58,z,z+.018,.089,'#8a8472','wood')
            if lod == 0 and i in (19,25):
                x=L*.53
                bx(f,x-.75,x+.75,0,.72,-.29,-.07,'#aaa497','stone','bd')
                bx(f,x-.67,x+.67,0,.48,-.07,.095,'#b9b09f','stone','bd')
                if i == 19:
                    bx(f,x-.79,x+.79,0,.73,2.35,2.49,CASING,'wood','b')
                    bx(f,x-.83,x+.83,0,.78,2.49,2.58,ROOF,'roof_asphalt','b')
                    bx(f,x-.14,x+.14,0,.12,2.24,2.32,'#52473d','metal','b')
        face(mesh,a,b,facade)


draw.angle = ANGLE
build = turned(draw)
