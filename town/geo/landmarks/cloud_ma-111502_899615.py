"""White packing shed • paired sectional doors on the turning court.
Roof and outline measured. Openings, construction details and finishes inferred.
See out/research/ma-111502_899615.md for side-by-side provenance.
"""
from math import radians, pi, sqrt
from mesh import Mesh

IDS = ['ma-111502_899615']
NAME = 'cloud_' + IDS[0].replace('-', '_')
SEAT = {IDS[0]: 0.0}


def build(b, lod, m, pieces):
    body = Mesh()
    trim, blue, glass = '#e9e6d7','#39576a','#243945'
    body.extrude([(-6.45,-1.4),(-6.45,3.66),(-.17,5.19),(6.45,3.66),(6.45,-1.4)],
                 -12.54,12.54,'metal_panel','#c0c6bb')
    body.extrude([(-6.63,3.62),(-.17,5.15),(6.63,3.62),(6.63,3.77),(-.17,5.29),(-6.63,3.77)],
                 -12.71,12.71,'roof_seam','#e9eae4')
    body.box(-12.74,12.74,-.32,-.02,5.242,5.325,'metal','#b2bdbb')
    if not lod:
        for j in range(-10,11):
            x=1.18*j
            for y in (-6.63,6.63):
                body.tube((x,-.17,5.29),(x,y,3.77),.021,n=5,color='#c4cdca')
    body.box(-12.56,12.56,-6.475,6.475,-1.48,.28,'block','#87887e')
    def frame(wall,x,z,w,h,fill,slot='glass'):
        l,r=x-w/2,x+w/2
        wall.box(l,r,-.038,.01,z,z+h,slot,fill,skip='b')
        if lod:
            return
        for u in (l,r):
            wall.box(u-.051,u+.051,-.136,-.004,z,z+h,'paint',trim)
        wall.box(l-.08,r+.08,-.148,0,z+h,z+h+.096,'paint',trim)
        wall.box(l-.075,r+.075,-.175,.012,z-.066,z,'metal',trim)

    east,west=Mesh(),Mesh()
    for x in (-3.83,.56):
        frame(east,x,.02,3.85,3.33,blue,'metal_panel')
        if lod: continue
        for j in range(1,7):
            z=.02+j*.476
            east.box(x-1.86,x+1.86,-.071,-.035,z,z+.034,'metal','#819499')
        for k in range(-2,3):
            c=x+.73*k
            east.box(c-.319,c+.319,-.079,-.036,1.56,1.82,'glass','#70949e')
        east.box(x-.21,x+.21,-.105,-.033,.31,.36,'metal','#b2ac95')
    frame(east,4.22,.04,1.04,2.14,'#ac5936','paint')
    frame(east,-.6,3.93,1.74,.6,glass)
    if not lod:
        east.box(3.9,4.54,-.061,-.035,1.17,1.95,'glass',glass)
        east.box(4.52,4.69,-.15,-.03,.94,1,'metal','#dec797')
        east.box(3.32,5.12,-.76,.02,2.46,2.57,'metal',blue)
        for x in (3.52,4.92):
            east.tube((x,0,2.05),(x,-.65,2.46),.035,n=6,color=blue)
        for x in (-5.99,-1.64,2.95):
            east.tube((x,-.44,-.46),(x,-.44,.92),.087,color='#e4ad45')
            east.tube((x,-.44,.71),(x,-.44,.82),.091,color='#28292c')
        east.box(5.15,5.42,-.25,.02,2,2.22,'lit_glass','#ffe9be')
    for x in (-4.6,-2.25,2.25,4.6):
        frame(west,x,2.13,1.74,.79,glass)
    for x in (-.65,.65):
        frame(west,x,1.17,.94,1.28,'#414e50','metal')
        if not lod:
            for j in range(8):
                z=1.22+j*.15
                west.box(x-.4,x+.4,-.126,-.03,z,z+.065,'metal',blue)
    body.add(east,(12.54,0,0),pi/2)
    body.add(west,(-12.54,0,0),-pi/2)
    for sign,lights in [(-1,(-10,-6,-2,2,6,10)),(1,(-9,-3,3,9))]:
        wall=Mesh()
        for x in lights:
            frame(wall,x,2.34,2.96,.91,glass)
            if not lod:
                for d in (-.49,.49):
                    wall.box(x+d-.024,x+d+.024,-.097,-.03,2.34,3.25,'paint',trim)
        wall.box(-12.57,12.57,-.111,0,.29,.83,'metal_panel',blue,skip='b')
        if not lod:
            wall.box(-12.72,12.72,-.235,0,3.54,3.69,'metal',trim,skip='b')
            for x in (-12.24,12.24):
                wall.tube((x,-.14,.13),(x,-.14,3.58),.077,color=trim)
        body.add(wall,(0,6.45*sign,0),0 if sign<0 else pi)
    m.add(body,yaw=radians(3.49))
