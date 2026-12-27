"""1989 residence with a tall central hip and lower garage. LOOKS UNPROVEN.

MassGIS shows the driveway along the east walls and a smaller garage hip
at the uphill end. Lidar gives the heights and slopes. Façades are inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from cloud_survey_36_common import corner_caps, entry_canopy, hipped_roofs, residential_wall
from old_campus_common import W, bx, face, q, turned, uv

NAME = 'cloud_survey_36_toa_554'
IDS = ['toa-554']
ANGLE = 11.1
SIDING = '#9eb9ca'
FOUNDATION = '#9fa5a6'
CASING = '#faf2df'
ROOF = '#777973'
TOP = 2.57
WINGS = (
    ((-10.95,-10.78,6.23,3.17),(6.542,.565,.555,.511,.985)),
    ((-14.77,-3.93,8.94,5.27),(3.656,.121,.374,.25,.666)),
    ((-14.77,-3.95,-8.02,4.35),(3.937,.615,.587,.504,.754)),
    ((-4.84,-10.78,4.55,-4.25),(6.638,.979,.795,.688,1.27)),
    ((6.94,2.85,17.76,10.28),(3.358,.93,.86,.898,1.009)),
)


def pane(x,z=.49, width=1.06):
    return W(x,width,z,z+1.56,frame=CASING,bars=(1,1),
             head=None,sill=False,depth=.14,glass='#415059')


def draw(mesh,record,lod,pieces):
    ring = uv(record['ring'],ANGLE)
    front_bay = (((-10.72,-9.1),(-9.65,-10.42),(-7.4,-10.42),
                  (-6.18,-8.58),(-6.18,-5.27),(-10.72,-5.27)),7.31,.82)
    roof_z = hipped_roofs(mesh,ring,WINGS,TOP,lod,ROOF,SIDING,CASING,'clapboard',
                 angled_bays=(front_bay,))
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            centers = {4:(.5,),7:(.5,),11:(.18,.40,.63,.85),12:(.19,.48,.78),
                       17:(.28,.73),20:(.5,),21:(.31,.71),23:(.17,.40,.64,.84),
                       24:(.28,.64)}
            ops = [pane(L*t,width=.95 if L<3 else 1.18)
                   for t in centers.get(i,()) if L*min(t,1-t)>.65]
            if i in (14,23):
                x=L*(.56 if i == 14 else .53)
                ops.append(W(x,1.12,.20,2.30,door=True,frame=CASING,leaf='#394654',
                             head=None,depth=.19))
            if i in (7,11,12,14):
                # The central high volume has a second window level.
                for t in {7:(.5,),11:(.20,.50,.80),12:(.24,.73),14:(.56,)}[i]:
                    x=L*t
                    if lod == 0:
                        bx(f,x-.65,x+.65,.004,.067,3.72,5.39,CASING,'wood','b')
                    q(f,x-.55,x+.55,3.81,5.30,.071,'#415059','glass')
                    if lod == 0:
                        bx(f,x-.55,x+.55,.073,.090,4.51,4.58,CASING,'wood','b')
                        bx(f,x-.031,x+.031,.073,.091,3.81,5.30,CASING,'wood','b')
            garage = ((L*.54-2.54,L*.54+2.54),) if i == 19 else ()
            residential_wall(f,L,-1.44,TOP,SIDING,CASING,FOUNDATION,ops,lod,excluded=garage,
                             corner_heights=corner_caps(roof_z,a,b,L,TOP))
            if i == 19:
                x=L*.54
                bx(f,x-2.54,x+2.54,0,.077,-1.02,2.04,CASING,'wood','b')
                q(f,x-2.45,x+2.45,-1.01,1.96,.081,'#a8a9a0','wood')
                if lod == 0:
                    for z in (-.45,.07,.59,1.12,1.63):
                        q(f,x-2.43,x+2.43,z,z+.017,.087,'#83877d','wood')
            if i in (14,23):
                x = L*(.56 if i == 14 else .53)
                entry_canopy(f,x,.20,width=2.0,depth=1.07 if i == 14 else .47,
                             trim=CASING,roof=ROOF,foundation=FOUNDATION,
                             style='gable' if i == 14 else 'shed',posts=i == 14,lod=lod)
        face(mesh,a,b,facade)


draw.angle = ANGLE
build = turned(draw)
