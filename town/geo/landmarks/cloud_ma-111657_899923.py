"""Woodlot • weathered carriage barn with a patchwork south pitch.
Roof and outline measured. Openings, construction details and finishes inferred.
See out/research/ma-111657_899923.md for side-by-side provenance.
"""
from math import radians, pi, sqrt
from mesh import Mesh

IDS = ['ma-111657_899923']
NAME = 'cloud_' + IDS[0].replace('-', '_')
SEAT = {IDS[0]: 0.0}


def build(b, lod, m, pieces):
    body = Mesh()
    trim,glass,red='#c5bda6','#293b3e','#773d31'
    body.extrude([(-6.43,-1.68),(-6.43,3.57),(-.14,6.17),(6.43,3.46),(6.43,-1.68)],
                 -9.49,9.49,'board_batten','#896452')
    body.box(-9.51,9.51,-6.45,6.45,-1.72,.56,'stone','#80786b')
    # Keep the scan continuous beneath the bright replacements on the south pitch.
    body.extrude([(-.14,6.14),(6.66,3.34),(6.66,3.48),(-.14,6.28)],-9.66,9.66,'roof_seam','#535957')
    colors=['#a2a6a1','#9d7865','#d4d1bf','#81898b','#e0e1d7','#9e7762',
            '#acaaa4','#b8bab7','#e2e5dd','#e1e3da','#929999','#9a6957']
    for j,color in enumerate(colors):
        x=-9.66+j*1.61
        body.extrude([(-6.65,3.45),(-.14,6.14),(-.14,6.28),(-6.65,3.59)],
                     x,x+1.61,'roof_seam',color)
        if not lod:
            for dx in (0,.805):
                body.tube((x+dx,-6.65,3.59),(x+dx,-.14,6.28),.031,n=5,slot='metal',color='#686760')
    body.box(-9.69,9.69,-.26,-.02,6.22,6.32,'metal','#585552')
    def frame(wall,x,z,w,h,fill,slot='glass'):
        l,r=x-w/2,x+w/2
        wall.box(l,r,-.038,.01,z,z+h,slot,fill,skip='b')
        if lod:
            return
        for u in (l,r):
            wall.box(u-.051,u+.051,-.136,-.004,z,z+h,'paint',trim)
        wall.box(l-.08,r+.08,-.148,0,z+h,z+h+.096,'paint',trim)
        wall.box(l-.075,r+.075,-.175,.012,z-.066,z,'metal',trim)

    lane=Mesh()
    frame(lane,1.68,.48,1.04,2.11,red,'wood')
    for x in (-6.74,-3.69,-.62,4.38,7.22):
        frame(lane,x,1.26,1.48,1.34,glass)
        if not lod:
            for dx in (-.24,.24):
                lane.box(x+dx-.024,x+dx+.024,-.092,-.03,1.26,2.6,'wood',trim)
            lane.box(x-.74,x+.74,-.107,-.02,1.91,1.97,'wood',trim)
            for side in (-1,1):
                u=x+side*1.02
                lane.box(u-.193,u+.193,-.084,0,1.25,2.61,'wood',red,skip='b')
                for z in (1.38,2.39):
                    lane.box(u-.19,u+.19,-.115,-.076,z,z+.084,'wood','#935245')
    lane.box(.81,2.55,-.97,0,2.81,2.96,'wood',trim)
    lane.box(.89,2.47,-.89,.03,-.7,.46,'stone','#969186')
    lane.box(.81,2.55,-1.21,-.89,-.68,.29,'stone','#a29b8b')
    lane.box(.73,2.63,-1.53,-1.21,-.66,.13,'stone','#b0a999')
    if not lod:
        for x in (1.01,2.35):
            lane.tube((x,0,2.39),(x,-.84,2.82),.052,n=6,color=trim)
        for dx in (-.19,.19):
            for z in (1.61,2.04):
                lane.box(1.53+dx,1.83+dx,-.064,-.034,z,z+.36,'glass',glass)
        lane.box(1.24,1.37,-.157,-.032,1.39,1.49,'metal','#d2ae77')
        lane.box(2.49,2.69,-.23,.01,2.01,2.31,'lit_glass','#ffd797')
        for x in (-9.21,9.21):
            lane.tube((x,-.1,.42),(x,-.1,3.45),.075,color=trim)
    body.add(lane,(0,6.43,0),pi)
    west=Mesh()
    for x in (-1.25,1.25):
        frame(west,x,.59,2.42,3.04,red,'board_batten')
        if not lod:
            west.tube((x-1.13,-.083,.71),(x+1.13,-.083,3.54),.077,n=5,color=trim)
            west.tube((x+1.13,-.091,.71),(x-1.13,-.091,3.54),.077,n=5,color=trim)
            u=.24 if x>0 else -.24
            west.box(u-.047,u+.047,-.19,-.03,1.41,1.83,'metal','#33352f')
    west.box(-4.96,4.96,-.24,0,3.8,3.96,'metal','#454540')
    frame(west,0,4.29,1.33,1.03,glass)
    for x in (-4.45,4.45):
        frame(west,x,1.66,1.38,1.16,glass)
    body.add(west,(-9.49,0,0),-pi/2)
    south=Mesh()
    for x in (-7.44,-5.09,-1.7,1.71,5.09,7.44):
        frame(south,x,1.38,1.64,1.02,glass)
        if not lod:
            south.box(x-.042,x+.042,-.093,-.03,1.38,2.4,'wood',trim)
    south.box(-9.55,9.55,-.106,0,.61,.76,'wood','#624d40',skip='b')
    if not lod:
        south.box(-9.67,9.67,-.285,-.01,3.36,3.49,'metal','#65675f',skip='b')
        for x in (-9.25,2.96,9.25):
            south.tube((x,-.163,.24),(x,-.163,3.42),.072,color='#777975')
        for z in (.68,1.1):
            # The lane wall is already placed, so work in body coordinates.
            body.box(-2.06,-1.3,6.46,6.52,z,z+.07,'wood','#99523c')
    body.add(south,(0,-6.43,0))
    woods=Mesh()
    for x in (-3.94,3.94):
        frame(woods,x,1.32,1.66,1.17,glass)
    frame(woods,0,3.15,2.03,1.87,'#3a3432','wood')
    if not lod:
        for j in range(12):
            z=3.18+j*.152
            woods.box(-.95,.95,-.136,-.031,z,z+.085,'wood','#987965')
    body.add(woods,(9.49,0,0),pi/2)
    m.add(body,yaw=radians(17.98))
