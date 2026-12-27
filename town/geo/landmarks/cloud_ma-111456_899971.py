"""Bend workshop • charcoal gable, narrow eastern service strip and loft.
Roof and outline measured. Openings, construction details and finishes inferred.
See out/research/ma-111456_899971.md for side-by-side provenance.
"""
from math import radians, pi, sqrt
from mesh import Mesh

IDS = ['ma-111456_899971']
NAME = 'cloud_' + IDS[0].replace('-', '_')
SEAT = {IDS[0]: 0.0}


def build(b, lod, m, pieces):
    body = Mesh()
    trim,glass,ochre='#ebdfc6','#263b43','#ae7745'
    body.extrude([(-4.47,-1.43),(-4.47,4.78),(-.39,6.81),(4.53,4.42),(4.53,-1.43)],
                 -6.32,5.04,'wall_shingle','#8a8a78')
    body.extrude([(-4.7,4.6),(-.39,6.74),(4.75,4.23),(4.75,4.4),(-.39,6.91),(-4.7,4.77)],
                 -6.54,5.21,'roof_asphalt','#47494b')
    body.extrude([(-4.45,-1.41),(4.52,-1.41),(4.52,2.48),(-4.45,3.06)],
                 5.04,6.09,'clapboard','#787d73')
    body.extrude([(-4.57,3.02),(4.61,2.44),(4.61,2.59),(-4.57,3.17)],5.025,6.19,'roof_membrane','#b6b5ad')
    body.box(-6.34,5.055,-4.49,4.55,-1.53,.3,'block','#757670')
    def frame(wall,x,z,w,h,fill,slot='glass'):
        l,r=x-w/2,x+w/2
        wall.box(l,r,-.038,.01,z,z+h,slot,fill,skip='b')
        if lod:
            return
        for u in (l,r):
            wall.box(u-.051,u+.051,-.136,-.004,z,z+h,'paint',trim)
        wall.box(l-.08,r+.08,-.148,0,z+h,z+h+.096,'paint',trim)
        wall.box(l-.075,r+.075,-.175,.012,z-.066,z,'metal',trim)

    def shoplight(wall,x,z,w,h):
        frame(wall,x,z,w,h,glass)
        if not lod:
            for dx in (-w/6,w/6):
                wall.box(x+dx-.021,x+dx+.021,-.095,-.021,z,z+h,'wood',trim,skip='du')
            wall.box(x-w/2,x+w/2,-.11,-.011,z+h*.55,z+h*.55+.045,'wood',trim,skip='lr')
    apron=Mesh()
    frame(apron,2.49,.06,1.13,2.24,ochre,'wood')
    shoplight(apron,-2.54,.96,2.87,1.36)
    shoplight(apron,.21,.96,1.78,1.36)
    shoplight(apron,4.78,.96,1.71,1.36)
    for x in (-3.73,-1.22,1.29,3.8):
        shoplight(apron,x,3.15,1.46,.84)
    apron.box(1.52,3.46,-.91,.02,2.58,2.76,'metal','#474d4c')
    apron.box(1.69,3.29,-.63,.03,-.4,.057,'concrete','#acaa9b')
    if not lod:
        for x in (1.73,3.25):
            apron.tube((x,0,2.18),(x,-.81,2.59),.043,color=ochre)
            apron.box(x-.077,x+.077,-.19,-.022,1.55,1.82,'lit_glass','#ffda97')
        for j in range(3):
            z=1.08+j*.37
            apron.box(2.08,2.9,-.069,-.036,z,z+.31,'glass',glass)
        apron.box(2.84,2.99,-.152,-.03,.92,1.01,'metal','#403f38')
        apron.box(2.13,2.85,-.063,-.033,.26,.76,'wood','#966038')
    body.add(apron,(0,4.53,0),pi)
    bay=Mesh()
    for x in (-2.09,1.89):
        frame(bay,x,.024,3.32,3.18,'#505e58','wood')
        shoplight(bay,x,4.12,1.28,1.14)
        if not lod:
            for j in range(4):
                c=x+(j-1.5)*.77
                bay.box(c-.33,c+.33,-.076,-.03,2.24,2.86,'glass','#699097')
                for h in (.21,1.21):
                    bay.box(c-.31,c+.31,-.062,-.013,h,h+.78,'wood','#627266')
            bay.box(x-.19,x+.19,-.109,-.046,.49,.56,'metal','#252a28')
    body.add(bay,(-6.32,0,0),-pi/2)
    back=Mesh()
    for x in (-4.92,-2.82,.91,3.11):
        shoplight(back,x,1.29,1.46,1.12)
    for x in (-3.92,.02,2.06):
        shoplight(back,x,3.28,1.34,.95)
    frame(back,-.94,.05,1.01,2.15,'#55625a','wood')
    if not lod:
        back.box(-.64,-.49,-.136,-.03,.94,1.02,'metal',trim)
        back.box(-1.28,-.6,-.068,-.033,1.11,1.98,'glass',glass)
        for x in (-6.06,4.73):
            back.tube((x,-.106,.11),(x,-.106,4.62),.069,color=trim)
    body.add(back,(0,-4.47,0))
    end,strip=Mesh(),Mesh()
    shoplight(end,-.37,3.85,2.29,1.39)
    for x in (-2.72,.29,2.86):
        frame(strip,x,1.13,1.68,.84,glass)
    body.add(end,(5.04,0,0),pi/2)
    body.add(strip,(6.09,0,0),pi/2)
    m.add(body,yaw=radians(-4.2))
