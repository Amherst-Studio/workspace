"""Pale roof south of the road junction, measured almost due east.
The end loading leaves, replacement siding and dark vents are inferred."""
from mesh import Mesh

NAME = 'whately_silver_barn'
IDS = ['na312-231']


def build(b, lod, m, pieces):
    shed=Mesh()
    box=shed.box
    base,trim,metal='#877765','#544b43','#d5d3c5'
    shed.extrude([(-5.6,-.58),(5.6,-.58),(5.6,4.64),(-.49,8.42),(-5.6,5.18)],
                 -23.5,23.5,'board_batten',base)
    shed.extrude([(-6.12,4.86),(-.49,8.39),(5.84,4.42),(5.84,4.61),
                  (-.49,8.58),(-6.12,5.05)],-23.81,23.81,'roof_seam',metal)
    box(-23.85,23.85,-.65,-.33,8.51,8.63,'metal','#afaea6')
    for s in (1,-1):
        x=23.5*s
        box(x-.04*s,x+.1*s,-2.79,2.31,-.4,4.41,'wood','#302c29')
        box(x-.08*s,x+.34*s,-5.25,4.87,4.47,4.64,'metal',trim)
        for y in (-2.68,-.2):
            box(x+.08*s,x+.19*s,y,y+2.43,-.2,4.32,'board_batten','#988574')
            if not lod:
                for h in (.19,2.05,3.98):
                    box(x+.17*s,x+.25*s,y+.03,y+2.4,h,h+.14,'wood',trim)
                shed.tube((x+.24*s,y+.15,.28),(x+.24*s,y+2.29,3.99),.09,n=4,slot='wood',color=trim)
        box(x-.06*s,x+.08*s,-1.54,.58,5.45,6.69,'wood','#413833')
        if not lod:
            for j in range(7):
                box(x+.06*s,x+.17*s,-1.48,.52,5.5+j*.16,5.58+j*.16,'wood',base)
    for side,h in ((1,4.55),(-1,5.06)):
        y=side*5.6
        for k in range(16):
            left=-23.45+k*2.93
            box(left,left+.13,y-.03*side,y+.14*side,-.42,h,'wood',trim)
            if not lod:
                for z in (.36,2.55):
                    for dx in (.31,1.62):
                        u=left+dx
                        box(u,u+1.09,y-.02*side,y+.05*side,z,z+1.79,'wood','#443c34')
                        box(u+.09,u+1.13,y+.04*side,y+.13*side,z+.06,z+1.71,
                            'board_batten',('#897464','#746456','#968676')[(k+int(z))%3])
        for z in (.11,2.25,h-.15):
            box(-23.54,23.54,y-.06*side,y+.18*side,z,z+.12,'wood',trim)
    m.add(shed,yaw=.00212766)
