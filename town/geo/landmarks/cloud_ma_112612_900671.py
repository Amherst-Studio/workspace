"""Hadley retail parcel. Measured shallow double pitch and pale street edge.
Designed mid-century showroom, return lights and downhill receiving side.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_ma_112612_900671'
IDS = ['ma-112612_900671']
ink, zinc, ochre = '#263e46', '#bdc3ba', '#cf7639'


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    box(-9.14,9.14,-4.86,4.86,-1.2,.32,'concrete','#988e81')
    box(-9.14,9.14,-4.86,4.86,.32,4.39,'block','#c1b69d')
    a.extrude([(-4.86,4.38),(4.86,4.38),(0,4.71)],-9.14,9.14,'metal_panel',ink)
    for y in [-5,5]:
        a.extrude([(0,4.7),(y,4.36),(y,4.49),(0,4.83)],-9.28,9.28,'roof_membrane','#838484')
    box(-9.29,9.29,4.87,5.13,4.05,4.51,'metal_panel',zinc)
    box(-9.2,9.2,4.86,5.04,3.23,4.06,'metal_panel',ink)
    box(-9.22,9.22,4.92,5.76,3.07,3.24,'metal',ochre)

    # Bronze storefront with independent transoms and paired pull doors.
    def screen(x,y,w,n,yaw,z=.49,door=False):
        f = Mesh()
        F = f.box
        F(-w,w,-.075,-.02,z+.026,2.98,'glass','#355362')
        for i in range(n+1):
            u = w*(2*i/n-1)
            F(u-.044,u+.044,-.19,-.04,z+.015,2.99,'metal',ink)
        for h in [z,2.34,2.96]:
            F(-w-.06,w+.06,-.2,-.05,h,h+.065,'metal',zinc if h==z else ink)
        if not lod:
            if door:
                for u in [-.16,.16]:
                    F(u-.021,u+.021,-.29,-.2,.89,1.42,'metal',zinc)
                    for h in [.9,1.39]:
                        F(u-.025,u+.025,-.26,-.06,h,h+.035,'metal',zinc)
                F(-w,w,-.14,-.08,z+.07,.34,'metal',ink)
            else:
                F(-w-.1,w+.1,-.26,0,z-.1,z,'stone','#d3cbba')
                F(-w,w,-.11,-.07,2.43,2.88,'glass','#63808b')
        a.add(f,(x,y,0),yaw)

    for x,w,n in [(-6.51,1.85,3),(-1.94,2.14,4),(5.97,2.34,4)]:
        screen(x,4.86,w,n,pi)
    screen(2,4.86,1.06,2,pi,.105,True)
    box(.63,3.37,4.83,6,-.46,.105,'concrete','#bdb8ab')
    for x in [.59,3.41]:
        box(x-.12,x+.12,4.86,5.56,-.25,3.06,'metal_panel',ochre)
    screen(9.14,2.55,1.63,3,pi/2)
    screen(-9.14,2.9,1.26,2,-pi/2)
    for x in [-9.14,9.14]:
        screen(x,-1.92,1.54,3,pi/2 if x>0 else -pi/2,1.98)
    screen(-5.86,-4.86,1.9,3,0,1.78)
    # Roll-up shutter and service light.
    box(2.3,5.9,-4.96,-4.85,-.31,2.99,'metal_panel','#758483')
    for x in [2.24,5.96]:
        box(x-.09,x+.09,-5.1,-4.85,-.49,3.17,'metal',ink)
    box(2,6.2,-5.26,-4.84,3,3.35,'metal',ink)
    a.extrude([(-6.46,-.94),(-4.84,-.94),(-4.84,-.29),(-6.46,-.51)],1.9,6.3,'concrete','#a39c90')
    if not lod:
        for i in range(14):
            h=.21*i
            box(2.29,5.91,-5,-4.95,h,h+.03,'metal',ink)
        for x in [-8.86,8.86]:
            box(x-.08,x+.08,-5.09,-4.85,-.44,4.49,'metal',zinc)
        for x in [-6.5,-2,2,6]:
            box(x-.41,x+.41,5.24,5.46,3.02,3.08,'lit_glass','#ffeaca')
        for i in range(11):
            box(-1,1,-5.06,-4.85,1.23+i*.1,1.29+i*.1,'metal',ink)
        for x in [1.74,6.46]:
            a.tube((x,-5.41,-.62),(x,-5.41,.73),.098,color=ochre)
        for i in range(23):
            x=i*.79-8.69
            box(x,x+.035,5.03,5.1,3.27,4.04,'metal','#465b5c')
    m.add(a,yaw=.315)
