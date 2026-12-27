"""Eastern broad greenhouse by the turning lane.
MEASURED: 2024 all-return cross sections and continuous 4.43 m crest.
FOUND: MassGIS orthos, milky roof bands and north access.
INFERRED: roll-up side film, twin end sliders.
MADE UP: hardware, framing pitch and vent sizes.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'whately_east_glasshouse'
IDS = ['na312-142']


def build(b, lod, m, pieces):
    row = Mesh()
    zinc, rail = '#bac2bd', '#66736f'
    section = [(-5.55,-.46),(5.55,-.46),(5.55,1.29),(5.06,1.90),
               (.12,4.38),(0,4.44),(-5.07,1.88),(-5.55,1.28)]
    row.extrude(section,-21.96,21.96,'glass','#d4d6cc')
    for s in (-1,1):
        row.box(-21.99,21.99,5.48*s,5.61*s,-.48,.39,'wood','#766e60')
        row.box(-22,22,5.51*s,5.64*s,1.14,1.26,'metal',rail)
        if not lod:
            for j in range(37):
                x = -21.94+j*43.88/36
                row.box(x-.034,x+.034,5.53*s,5.59*s,.33,1.35,'metal',zinc)
                row.tube((x,5.54*s,1.3),(x,5.06*s,1.91),.033,n=6,slot='metal',color=zinc)
                row.tube((x,5.06*s,1.91),(x,0,4.45),.034,n=6,slot='metal',color='#e1e4dd')
    row.box(-22.02,22.02,-.08,.08,4.39,4.49,'metal',zinc)
    for side,width in [(1,3.36),(-1,2.44)]:
        end = Mesh()
        end.box(-width/2-.2,width/2+.2,-.29,.05,-.35,.21,'concrete','#948e82')
        for s in (-1,1):
            end.box(.016*s,width/2*s,-.06,.018,.23,2.61,'glass','#7e9896')
            for y in (.07,width/2):
                end.box((y-.044)*s,(y+.044)*s,-.138,-.036,.216,2.65,'metal',rail)
            if not lod:
                end.box(.10*s,.16*s,-.19,-.055,1.16,1.48,'metal','#414c48')
                end.box(.04*s,(width/2-.03)*s,-.114,-.02,.32,.53,'metal',zinc)
                x = 2.79*s
                end.box(x-.55,x+.55,-.125,.024,.91,1.94,'metal','#3f5051')
                for i in range(8):
                    z = .94+i*.126
                    end.box(x-.57,x+.57,-.194,-.11,z,z+.066,'metal',zinc)
                for y in (2.01,3.7,4.68):
                    end.box((y-.032)*s,(y+.032)*s,-.078,.017,.08,4.39-y*.5,'metal',zinc)
        end.box(-3.4,3.4,-.175,.02,2.64,2.74,'metal',rail)
        row.add(end,(side*21.96,0,0),side*pi/2)
    m.add(row,yaw=radians(75.03))
