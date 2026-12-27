"""Tanglewood Road contemporary house (toa-16102), 2001.

MEASURED: long north–south main span, east and south wings, two west
cross gables and the lower eave profile. FOUND: two MassGIS dates confirm
the grey roofs, dense cover on the east and approach from the northwest.
INFERRED: clapboard and an entry opening on the west-facing long wall.
INVENTED: sashes, trim, hood, and doors obscured by trees.
"""
import math
import os
import sys

sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_37_common import entry, landing, sash, span
from mesh import Mesh

NAME='cloud_survey_37_toa_16102'
IDS=['toa-16102']
P=dict(wall='#819092',trim='#eee9da',foundation='#9a9688',door='#465451',roof='#6e6d66')


def build(b,lod,m,pieces):
    r=Mesh()
    core=Mesh()
    span(core,(-7.63,11.26,-3.64,8.86),1.84,9.14,.914,.713,lod,P,(
        (sash(3.3,.86),sash(13.4,.91),sash(16.2,.92)),
        (entry(7.02,.18),sash(2.15,.9,1.32),sash(4.54,.9),
         sash(9.76,.88),sash(13.3,.91,1.29),sash(16.39,.89)),
        (sash(3.13,1.06,1.29),sash(7.9,1.01),),
        (sash(2.1,1.02),sash(9.03,1.04,1.21)),
    ))
    r.add(core,yaw=math.pi/2)
    span(r,(.55,13.57,-2.68,5.84),1.67,8.32,.885,.667,lod,P,(
        (sash(8.2,1.03),sash(10.48,1.0),sash(10.48,3.05,.86,1.18)),
        (sash(2.1,1.0),sash(4.6,1.0),sash(4.6,3.08,.89,1.17)),
        (sash(2.22,1.02),sash(5.63,.98,1.28),sash(4.1,4.35,1.31,1.26)),(),
    ))
    tail=Mesh()
    span(tail,(-14.19,-7.23,-2.45,4.42),1.0,7.38,1.02,.87,lod,P,(
        (sash(2.2,.89),sash(4.7,1.0)),(sash(2.05,1.01),sash(4.24,1.02)),
        (), (sash(2.12,1.03),sash(4.52,1.03),sash(3.40,4.19,1.12)),
    ))
    r.add(tail,yaw=math.pi/2)
    # Low western turn and two cross gables visible above the long eave.
    r.box(-8.84,-4.38,-9.94,-7.58,-.46,4.22,'clapboard',P['wall'])
    r.poly([(-8.87,-9.97,4.22),(-4.36,-9.97,4.22),
            (-4.36,-7.57,4.68),(-8.87,-7.57,4.68)],'roof_asphalt',P['roof'])
    for x,right in ((-8.84,False),(-4.38,True)):
        cap=[(x,-9.94,4.22),(x,-7.58,4.22),(x,-7.58,4.68)]
        r.poly(cap if right else cap[::-1],'clapboard',P['wall'])
    for c, d, crest, peak in ((-7.04,.38,-3.13,8.50),(3.66,10.18,7.08,8.50)):
        span(r,(-7.34,-2.94,c,d),crest,peak,.82,.90,lod,P,over=.29,wall=False)
        # Close the exposed west end down to the primary roof.
        base=min(peak-.82*(crest-c),peak-.90*(d-crest))
        r.poly([(-7.34,d,5.0),(-7.34,c,5.0),(-7.34,c,base),(-7.34,d,base)],
               'clapboard',P['wall'])
    # A long, lower shed between the west cross gables.
    r.poly([(-7.06,-.62,6.45),(-2.75,-.62,8.17),(-2.75,5.15,8.17),
            (-7.06,5.15,6.45)],'roof_asphalt',P['roof'])
    r.poly([(-7.06,5.15,5.02),(-7.06,-.62,5.02),(-7.06,-.62,6.45),
            (-7.06,5.15,6.45)],'clapboard',P['wall'])
    for y,north in ((-.62,False),(5.15,True)):
        seam=[(-7.06,y,5.32),(-3.75,y,7.77),(-7.06,y,6.45)]
        r.poly(seam if not north else seam[::-1],'clapboard',P['wall'])
    landing(r,-8.87,4.24,.18,math.pi/2,P,lod)
    m.add(r,yaw=math.radians(2.70))
