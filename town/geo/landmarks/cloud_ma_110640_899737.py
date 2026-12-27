"""East-west nursery barn. Measured two pitches and off-centre ridge.
Operator oblique shows weathered north boards, ortho shows rusty gable
and pale roof. Yard opening and end vents are inferred, see research.
"""
from mesh import Mesh
from math import atan2

NAME = 'wanczyk_long_barn'
IDS = ['ma-110640_899737']


def build(b, lod, m, pieces):
    barn=Mesh()
    red='#8b473b'
    grey='#92958e'
    trim='#c4beb0'
    iron='#474743'
    roof='#bdb9b2'
    # Cross section from east-west strips, eave projection included.
    for y,z in [(-4.61,4.32),(4.61,3.89)]:
        barn.extrude([(y,z),(-.29+y*.003,7.21),(-.29+y*.003,7.08),(y,z-.13)],-10.09,10.09,'roof_seam',roof)
        barn.box(-10.1,10.1,y-.048,y+.048,z-.19,z+.015,'wood',trim)
        if not lod:
            for j in range(32):
                x=-9.83+.634*j
                barn.tube((x,y,z+.012),(x,-.29,7.22),.021,n=5,slot='metal',color='#888884')
    barn.tube((-10.12,-.29,7.21),(10.12,-.29,7.21),.095,n=8,slot='metal',color='#c1c2be')
    for side in (-1,1):
        x=9.89*side
        barn.extrude([(-4.36,-.48),(4.36,-.48),(4.36,4.04),(-.29,7.14),(-4.36,4.46)],x-.07,x+.07,'board_batten',red)
        for y,z in [(-4.63,4.3),(4.63,3.87)]:
            barn.extrude([(y,z),(-.29+y*.005,7.2),(-.29+y*.005,6.99),(y,z-.21)],x-.22,x+.22,'wood',trim)
        barn.box(x-.13,x+.13,-.78,.22,5.02,5.93,'wood',iron)
        if not lod:
            for j in range(8):
                z=5.04+j*.11
                barn.box(x-.15,x+.15,-.76,.2,z,z+.048,'wood','#975e4e')
            for j in range(28):
                y=-4.16+.303*j
                barn.box(x-.096,x+.096,y-.018,y+.018,-.22,6.99-.67*abs(y+.29),'wood','#83483f')
    # Narrow yard between this barn and the next building on the west.
    for side in (-1,1):
        y=4.36*side
        top=4.02 if side>0 else 4.44
        bays=[(-9.82,-5.5),(-5.5,-1.8),(-1.8,1.8),(1.8,6.1),(6.1,9.82)]
        for j,(l,r) in enumerate(bays):
            door=side<0 and j==2
            colour=('#959993','#a5a499','#898e87','#999c94','#90928f')[j] if side>0 else red
            barn.box(l,r,y-.065,y+.065,3.35 if door else -.48,top,'board_batten',colour,skip='lr' if not door else '')
            if not door:
                barn.box(l,r,y-.086,y+.086,-.52,.19,'concrete','#79776d',skip='lr')
            if not lod:
                for k in range(12):
                    x=l+(k+.5)*(r-l)/12
                    barn.box(x-.019,x+.019,y-.095,y+.095,3.38 if door else .2,top-.04,'wood',grey if side>0 else '#774337')
        for x in (-9.8,9.8):
            barn.box(x-.11,x+.11,y-.11,y+.11,-.54,top-.025,'wood',trim)
    # Recessed pair of boarded sliders on a single rail.
    start=len(barn.v)
    barn.box(-1.82,1.82,-4.54,-4,-.49,.076,'concrete','#99968a')
    # Grade along edge 2 near the midpoint, 60 mm fall over the central bay.
    for idx in range(start,len(barn.v)):
        x,y,z=barn.v[idx]
        if z>0:
            barn.v[idx]=(x,y,-.042+.016*x)
    for s in (-1,1):
        x=1.8*s
        barn.box(x-.105,x+.105,-4.51,-4.03,-.51,3.56,'wood',trim)
        barn.box(0,x,-4.17,-4.07,-.12,3.39,'board_batten','#693a31')
        for u in (.06,1.64):
            barn.box(s*u-.053,s*u+.053,-4.25,-4.16,-.10,3.34,'wood','#996456')
        for z in (.16,1.18,3.18):
            barn.box(s*.03,s*1.68,-4.27,-4.18,z,z+.11,'wood','#a16854')
        if not lod:
            for z,h in ((.28,1.17),(1.31,3.17)):
                barn.tube((s*.1,-4.224,z),(s*1.6,-4.224,h),.068,n=4,slot='wood',color='#92604c')
            barn.tube((s*.19,-4.28,.84),(s*.19,-4.28,1.205),.025,n=8,slot='metal',color=iron)
            for z in (.85,1.21):
                barn.tube((s*.19,-4.28,z),(s*.19,-4.16,z),.022,n=6,slot='metal',color=iron)
    barn.box(-1.92,1.92,-4.52,-4.02,3.33,3.55,'wood',trim)
    barn.box(-3.75,3.75,-4.56,-4.44,3.55,3.67,'metal',iron)
    m.add(barn,yaw=atan2(.83,19.77))
