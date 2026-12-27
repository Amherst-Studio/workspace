"""Middle propagation house, Whately.
MEASURED: spring USGS dual return layers, 4.43 m outer cap.
FOUND: MassGIS yard imagery, broad pale striped span.
INFERRED: supply end north and personnel entrance south.
MADE UP: end framing, fan grilles, side gear and metal tones.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'whately_centre_greenhouse'
IDS = ['na312-143']


def build(b, lod, m, pieces):
    bay = Mesh()
    trim, post, slate = '#c2c3b8', '#7e8984', '#495553'
    # The lower layer at 2.45 m is visible through the skin.
    bay.extrude([(-5.43,-.38),(5.43,-.38),(5.43,1.20),(4.82,1.99),
                 (0,4.43),(-4.82,1.97),(-5.43,1.19)],
                -21.9,21.9,'glass','#d6d8d2')
    bay.box(-21.96,21.96,-.094,.094,4.35,4.48,'metal',trim)
    for s in (-1,1):
        bay.box(-21.91,21.91,5.40*s,5.5*s,-.41,.23,'metal_panel','#767364')
        bay.box(-21.92,21.92,5.39*s,5.52*s,1.03,1.17,'metal',post)
        if not lod:
            for i in range(37):
                x = (i-18)*1.214
                bay.tube((x,5.43*s,.16),(x,5.43*s,1.21),.044,n=6,slot='metal',color=post)
                bay.tube((x,5.43*s,1.21),(x,4.82*s,1.99),.037,n=6,slot='metal',color=trim)
                bay.tube((x,4.82*s,1.99),(x,0,4.44),.036,n=6,slot='metal',color='#eaebe5')
            bay.box(20.75,21.21,5.43*s,5.72*s,.42,.97,'metal',slate)
    for s in (-1,1):
        face = Mesh()
        # Different doorways at the two ends of the central span.
        left,right = (-1.52,1.52) if s==1 else (-.59,.59)
        face.box(left-.16,right+.16,-.3,.04,-.36,.13,'concrete','#8b897e')
        face.box(left,right,-.079,.014,.15,2.26,'glass','#7d9396')
        for u in (left,right):
            face.box(u-.055,u+.055,-.147,-.03,.13,2.34,'metal',slate)
        face.box(left-.19,right+.19,-.17,.02,2.29,2.39,'metal',post)
        if not lod:
            face.box(left+.03,right-.03,-.11,-.05,.19,.49,'metal_panel',post)
            if s==1:
                face.box(-.045,.045,-.141,-.03,.14,2.28,'metal',slate)
            p = .15 if s==1 else .41
            face.box(p-.044,p+.044,-.19,-.061,1.02,1.31,'metal',slate)
            for u in (-4.37,-3.65,-1.94,1.94,3.65,4.37):
                face.box(u-.037,u+.037,-.093,.01,.04,4.38-abs(u)*.52,'metal',trim)
            for u in (-2.8,2.8):
                if s==1:
                    face.box(u-.62,u+.62,-.15,.01,.56,1.86,'metal',post)
                    for j in range(9):
                        z = .61+j*.137
                        face.box(u-.55,u+.55,-.23,-.105,z,z+.083,'metal',slate)
                else:
                    face.tube((u,0,1.36),(u,-.25,1.36),.63,n=20,slot='metal',color=post)
                    face.tube((u,-.24,1.36),(u,-.27,1.36),.53,n=20,slot='metal',color=slate)
                    for j in range(-4,5):
                        z = 1.36+j*.104
                        half = (.53**2-(z-1.36)**2)**.5
                        face.box(u-half,u+half,-.31,-.26,z,z+.026,'metal',trim)
            face.box(-1.17,1.17,-.09,.01,2.92,3.42,'glass','#91a2a0')
        bay.add(face,(21.9*s,0,0),s*pi/2)
    m.add(bay,yaw=radians(75.13))
