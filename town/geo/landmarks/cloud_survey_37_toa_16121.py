"""Tanglewood Road Colonial-form house (toa-16121), 2000.

MEASURED: main and crossing ridges, east link, angled garage, and grade.
FOUND: both MassGIS dates show two garage roof projections, the south
roof array, the angled drive, and a curving walk to the south-facing wall.
INFERRED: array detail, sage clapboard, and the exact main door location.
INVENTED: casing, lamps, porch hood and window spacing.
"""
import math
import os
import sys

sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_37_common import entry, garage, landing, sash, span
from mesh import Mesh

NAME='cloud_survey_37_toa_16121'
IDS=['toa-16121']
P=dict(wall='#a3ad8d',trim='#eee9d4',foundation='#99988c',door='#54654f',roof='#777771')


def build(b,lod,m,pieces):
    r=Mesh()
    span(r,(-12.68,3.58,-3.88,7.25),2.35,10.22,.740,.667,lod,P,(
        (sash(2.05,.94),sash(4.50,.95),entry(7.08,.21),sash(9.81,1.0),
         sash(13.63,1.0,1.20),sash(2.1,3.76),sash(4.47,3.76),sash(8.73,3.79)),
        (sash(3.2,1.39),sash(7.2,1.39),sash(11.52,1.3),
         sash(7.14,4.08),sash(11.48,4.12)),
        (sash(7.6,1.2,1.1),sash(7.6,4.01)),(),
    ),foot=-1.39)
    span(r,(-17.06,-12.65,-2.68,5.99),2.31,9.71,.718,.741,lod,P,(
        (sash(2.19,1.05,1.26),sash(2.19,3.77,1.11)),
        (sash(1.49,1.31),sash(3.25,1.31)),
        (), (sash(2.24,.9,1.02),sash(5.10,1.16,1.32),sash(4.10,4.03,.92)),
    ),foot=-1.39)
    north=Mesh()
    span(north,(-3.73,9.58,-3.56,5.29),1.42,9.87,.832,.831,lod,P,(
        (), (sash(10.7,1.4,1.1),),
        (sash(2.28,1.39),sash(6.25,1.32),sash(4.11,4.14,1.13)), (),
    ),foot=-.86,foundation_top=.035)
    r.add(north,yaw=math.pi/2)
    span(r,(3.51,8.33,-3.79,.65),-1.59,6.77,.62,.61,lod,P,(
        (sash(2.14,1.04,1.28),), (sash(2.79,1.14),),(),(),
    ),over=.32,foot=-.35)

    angled=Mesh()
    span(angled,(7.15,19.44,1.52,9.67),5.57,7.57,.735,.704,lod,P,(
        (garage(3.82,.07),garage(7.55,.07),sash(10.5,.95,.76)),
        (sash(3.52,1.13),sash(7.8,1.03)),
        (sash(2.25,1.11,1.09),sash(5.78,1.09),),(),
    ),foot=-.56)
    # The two small gabled projections face the drive.
    for x in (12.37,15.17):
        out=Mesh()
        span(out,(2.42,4.75,-x-.79,-x+.79),-x,6.91,.84,.84,lod,P,
             over=.15,wall=False)
        z=6.91-.84*.79
        out.poly([(2.42,-x+.79,5.01),(2.42,-x-.79,5.01),
                  (2.42,-x-.79,z),(2.42,-x+.79,z)],'clapboard',P['wall'])
        for y, high in ((-x-.79,False),(-x+.79,True)):
            cheek=[(2.42,y,5.22),(3.82,y,z),(2.42,y,z)]
            out.poly(cheek[::-1] if high else cheek,'clapboard',P['wall'])
        angled.add(out,yaw=math.pi/2)
    r.add(angled,yaw=math.radians(-44))
    # Grid visible on the sun-facing main pitch in both aerials.
    y0,y1=-2.78,.98
    for i in range(8):
        x0=-12.45+i*1.14
        for j in range(3):
            a=y0+(y1-y0)*j/3
            c=y0+(y1-y0)*(j+1)/3-.022
            za=10.22-.74*(2.35-a)+.041
            zc=10.22-.74*(2.35-c)+.041
            r.poly([(x0,a,za),(x0+1.11,a,za),(x0+1.11,c,zc),(x0,c,zc)],
                   'glass','#454d50')
    landing(r,-5.60,-3.88,.21,math.pi,P,lod)
    if not lod:
        r.box(-15.96,-13.02,5.78,7.03,.13,.32,'wood','#aaa18d')
    m.add(r,yaw=math.radians(-3.22))
