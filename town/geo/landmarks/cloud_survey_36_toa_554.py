"""1989 residence with a tall central hip and lower garage. LOOKS UNPROVEN.

MassGIS shows the driveway along the east walls and a smaller garage hip
at the uphill end. Lidar gives the heights and slopes. Façades are inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from cloud_survey_36_common import hipped_roofs
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_36_toa_554'
IDS = ['toa-554']
ANGLE = 11.1
SIDING = '#8d989c'
CASING = '#dbdcd0'
ROOF = '#777973'
TOP = 2.57
WINGS = (
    ((-10.95,-10.78,6.23,3.17),(6.542,.565,.555,.511,.985)),
    ((-14.77,-3.93,8.94,5.27),(3.656,.121,.374,.25,.666)),
    ((-14.77,-3.95,-8.02,4.35),(3.937,.615,.587,.504,.754)),
    ((-4.84,-10.78,4.55,-4.25),(6.638,.979,.795,.688,1.27)),
    ((6.94,2.85,17.76,10.28),(3.358,.93,.86,.898,1.009)),
)


def pane(x,z= .58, width=.94):
    return W(x,width,z,z+1.37,frame=CASING,bars=(0,1),
             head=None,sill=False,depth=.14,glass='#415059')


def draw(mesh,record,lod,pieces):
    ring = uv(record['ring'],ANGLE)
    front_bay = (((-10.72,-9.1),(-9.65,-10.42),(-7.4,-10.42),
                  (-6.18,-8.58),(-6.18,-5.27),(-10.72,-5.27)),7.31,.82)
    hipped_roofs(mesh,ring,WINGS,TOP,lod,ROOF,SIDING,CASING,'clapboard',
                 angled_bays=(front_bay,))
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            centers = {4:(.5,),7:(.5,),11:(.22,.51,.78),12:(.23,.74),
                       17:(.58,),20:(.5,),21:(.31,.71),23:(.17,.40,.64,.84),
                       24:(.28,.64)}
            ops = [pane(L*t,width=.89 if L<3 else 1.03)
                   for t in centers.get(i,()) if L*min(t,1-t)>.48]
            if i in (14,23):
                x=L*(.56 if i == 14 else .53)
                ops.append(W(x,1.08,.10,2.24,door=True,frame=CASING,
                             head=None,depth=.19))
            if i in (11,12):
                # The central high volume has a second window level.
                for t in ((.20,.50,.80) if i == 11 else (.24,.73)):
                    x=L*t
                    if lod == 0:
                        bx(f,x-.54,x+.54,0,.063,3.84,5.32,CASING,'wood','b')
                    q(f,x-.46,x+.46,3.92,5.24,.067,'#415059','glass')
                    if lod == 0:
                        bx(f,x-.46,x+.46,.068,.084,4.55,4.61,'#b8bdb0','wood','b')
            wall(f,L,-1.44,TOP,SIDING,ops,lod,'clapboard')
            if i == 19:
                x=L*.54
                bx(f,x-2.54,x+2.54,0,.077,-1.02,2.04,CASING,'wood','b')
                q(f,x-2.45,x+2.45,-1.01,1.96,.081,'#a8a9a0','wood')
                if lod == 0:
                    for z in (-.45,.07,.59,1.12,1.63):
                        q(f,x-2.43,x+2.43,z,z+.017,.087,'#83877d','wood')
            if lod == 0 and i in (14,23):
                bx(f,x-.71,x+.71,0,.64,-.27,-.066,'#a3a59c','concrete','bd')
                bx(f,x-.65,x+.65,0,.41,-.066,.095,'#afb0a9','concrete','bd')
                if i == 14:
                    bx(f,x-.78,x+.78,0,.67,2.35,2.48,CASING,'wood','b')
                    bx(f,x-.81,x+.81,0,.73,2.48,2.56,ROOF,'roof_asphalt','b')
        face(mesh,a,b,facade)


draw.angle = ANGLE
build = turned(draw)
