"""Orchard yard • broken pitch over a low west aisle and south return.
Roof and outline measured. Openings, construction details and finishes inferred.
See out/research/ma-111549_899609.md for side-by-side provenance.
"""
from math import radians, pi, sqrt
from mesh import Mesh

IDS = ['ma-111549_899609']
NAME = 'cloud_' + IDS[0].replace('-', '_')
SEAT = {IDS[0]: 0.0}


def build(b, lod, m, pieces):
    body = Mesh()
    trim,glass,cedar='#d8cfac','#344348','#815039'
    # Rotate the section so the ridge runs north. The west plane changes
    # pitch over the side aisle and continues below the opposite eave.
    section=[(-7.89,3.55),(-1.68,5.98),(3.6,3.82),(8.66,2.46)]
    hall=Mesh()
    hall.extrude([(-7.89,-1.5),*section,(8.66,-1.5)],-4.56,6.76,'board_batten','#98593e')
    roof=[(-8.05,3.49),*section[1:-1],(8.82,2.42)]
    hall.extrude([(x,h-.095) for x,h in roof]+[(x,h+.045) for x,h in reversed(roof)],
                 -4.73,6.91,'roof_seam','#c9ceca')
    body.add(hall,yaw=pi/2)
    body.box(-3.64,7.89,-7.52,-4.56,-1.48,3.14,'wood','#a67050',skip='b')
    body.extrude([(-7.64,3.03),(-4.55,3.16),(-4.55,3.3),(-7.64,3.17)],-3.76,8.02,'roof_seam','#eeeeea')
    def frame(wall,x,z,w,h,fill,slot='glass'):
        l,r=x-w/2,x+w/2
        wall.box(l,r,-.038,.01,z,z+h,slot,fill,skip='b')
        if lod:
            return
        for u in (l,r):
            wall.box(u-.051,u+.051,-.136,-.004,z,z+h,'paint',trim)
        wall.box(l-.08,r+.08,-.148,0,z+h,z+h+.096,'paint',trim)
        wall.box(l-.075,r+.075,-.175,.012,z-.066,z,'metal',trim)

    north=Mesh()
    frame(north,1.52,.04,1.09,2.13,'#42625d','wood')
    frame(north,-2.23,.03,4.48,3.47,cedar,'board_batten')
    frame(north,-1.74,4.05,1.37,.96,glass)
    for x in (3.56,5.22,6.88,-5.99):
        frame(north,x,.97,1.22,1.09,glass)
    if not lod:
        north.box(1.16,1.88,-.079,-.035,1.15,1.94,'glass',glass)
        north.box(1.06,1.26,-.15,-.03,.98,1.04,'metal',trim)
        north.box(.68,2.43,-.69,0,2.46,2.57,'metal','#596358')
        for u in (.87,2.19):
            north.tube((u,0,2.15),(u,-.56,2.46),.041,color=cedar)
        for x in (-4.37,-2.23,-.09):
            north.box(x-.07,x+.07,-.145,-.03,.06,3.45,'wood',trim)
        for sign in (-1,1):
            north.tube((-2.23,-.105,.2),(-2.23+sign*2.11,-.105,3.32),.071,n=5,color=trim)
            north.box(-2.23+sign*.18,-2.23+sign*.25,-.21,-.03,1.11,1.58,'metal','#353432')
        north.box(-4.78,.45,-.25,0,3.65,3.78,'metal','#4c4641')
        for x in (3.56,5.22,6.88,-5.99,-1.74):
            north.box(x-.028,x+.028,-.091,-.03,4.05 if x==-1.74 else .97,5.01 if x==-1.74 else 2.06,'wood',trim)
    body.add(north,(0,6.76,0),pi)
    west,east=Mesh(),Mesh()
    for x in (-5.08,-2.35,.38,3.11):
        frame(west,x,.86,2.13,1.16,glass)
        if not lod:
            for dx in (-.35,.35):
                west.box(x+dx-.025,x+dx+.025,-.09,-.034,.86,2.02,'wood',trim)
    for x in (-6,-3.22,-.43,2.36,5.15):
        frame(east,x,1.78,1.38,.82,glass)
    east.box(-7.49,6.72,-.085,0,.28,.45,'wood',cedar,skip='b')
    body.add(west,(-8.66,0,0),-pi/2)
    body.add(east,(7.89,0,0),pi/2)
    rear=Mesh()
    frame(rear,-6.08,1.09,2.01,1.17,glass)
    frame(rear,1.66,3.76,1.5,1.05,'#433832','wood')
    if not lod:
        for j in range(7):
            z=3.81+.14*j
            rear.box(1.01,2.31,-.118,-.03,z,z+.08,'wood',cedar)
    body.add(rear,(0,-4.56,0))
    lean=Mesh()
    frame(lean,-2.38,.02,1.06,2.09,cedar,'wood')
    for x in (-.45,2.27,5.02):
        frame(lean,x,1.11,1.94,1.2,glass)
    if not lod:
        lean.box(-2.04,-1.94,-.17,-.031,.95,1.03,'metal',trim)
        for x in (-3.45,7.62):
            lean.tube((x,-.083,.2),(x,-.083,3.08),.065,color=trim)
        body.box(-3.8,-3.62,-6.51,-5.78,1.03,1.88,'metal','#616e69')
    body.add(lean,(0,-7.52,0))
    m.add(body,yaw=radians(4.37))
