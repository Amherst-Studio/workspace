"""Pine Hill • ribbed equipment arch with an apron-facing sliding pair.
Roof and outline measured. Openings, construction details and finishes inferred.
See out/research/ma-111473_899612.md for side-by-side provenance.
"""
from math import radians, pi, sqrt
from mesh import Mesh

IDS = ['ma-111473_899612']
NAME = 'cloud_' + IDS[0].replace('-', '_')
SEAT = {IDS[0]: 0.0}


def build(b, lod, m, pieces):
    body = Mesh()
    # Central transect, including the tighter turn into the south spring.
    arc = [(-5.59,1.13),(-5,1.9),(-4.5,2.49),(-4,2.97),(-3.5,3.55),
           (-3,3.87),(-2,4.35),(-1,4.63),(0,4.73),(1,4.66),(2,4.42),
           (3,4.04),(3.5,3.7),(4,3.27),(4.5,2.71),(5,2.15),(5.59,1.35)]
    silver, rim, green = '#c7cdcc','#858f91','#385850'
    body.extrude([(-5.59,-1.7),*arc,(5.59,-1.7)],-15.16,15.16,'metal_panel',silver)
    for x in ([-15.16,15.08] if lod else [i*1.008-.04 for i in range(-15,16)]):
        for (y,z),(v,h) in zip(arc,arc[1:]):
            body.extrude([(y,z-.015),(v,h-.015),(v,h+.055),(y,z+.055)],x,x+.08,'metal',rim,caps=False)
        if not lod:
            for sign,h in ((-1,1.13),(1,1.35)):
                body.box(x,x+.08,5.58*sign,5.65*sign,.34,h,'metal',rim)
    for sign in [-1,1]:
        body.box(-15.17,15.17,5.58*sign,5.68*sign,-1.72,.36,'concrete','#79776c')
        if not lod:
            for x in range(-14,15,4):
                body.box(x-.55,x+.55,sign*5.59,sign*5.67,.59,1.01,'metal',green,skip='b' if sign<0 else 'f')
                for j in range(4):
                    h=.62+j*.096
                    body.box(x-.49,x+.49,sign*5.66,sign*5.71,h,h+.043,'metal',rim)
    west=Mesh()
    for side in [-1,1]:
        c=side*1.32
        west.box(c-1.31,c+1.31,-.104,0,-.26,3.39,'board_batten',green,skip='b')
        if lod: continue
        for z in [.09,2.07,3.17]:
            west.box(c-1.29,c+1.29,-.15,-.101,z,z+.11,'paint','#698479')
        for dx in [-.85,0,.85]:
            west.box(c+dx-.38,c+dx+.38,-.128,-.1,2.24,3.1,'glass','#273e49')
        for z in [.19,1.99]:
            west.tube((side*.16,-.148,z),(side*2.51,-.148,2.18-z),.049,n=6,color='#94a794')
        for dx in (.09,2.54):
            west.box(side*(dx-.06),side*(dx+.06),-.16,-.098,.2,2.065,'wood','#698479')
        west.box(side*.14,side*.21,-.24,-.096,.87,1.21,'metal',rim)
        west.box(side*3.21,side*3.56,-.19,0,2.47,2.66,'lit_glass','#ffe2ac')
    west.box(-3.3,3.3,-.31,.01,3.4,3.53,'metal','#515e5c')
    west.box(-2.73,2.73,-.43,.02,-1.62,-.23,'concrete','#908c7f')
    body.add(west,(-15.16,0,0),-pi/2)
    east=Mesh()
    for x in [-2.65,0,2.65]:
        east.box(x-.78,x+.78,-.055,.01,1.18,2.55,'metal','#344441')
        if not lod:
            for j in range(10):
                z=1.2+j*.134
                east.box(x-.74,x+.74,-.137,-.05,z,z+.072,'metal',rim)
    body.add(east,(15.16,0,0),pi/2)
    m.add(body,yaw=radians(3.12))
