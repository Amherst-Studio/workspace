"""Woodside farmhouse. USGS spring 2024 roof planes and town image 4590.
Front porch glazing seen through trees, rear and upper fenestration
invented. See out/research/toa-17013.md.
"""
import math
from mesh import Mesh

NAME = 'cloud_toa_17013'
IDS = ['toa-17013']


def build(b, lod, m, pieces):
    house = Mesh()
    B = house.box
    pale, pine, cream = '#e8e5cf', '#304932', '#eeebdf'
    slate, tar = '#74746e', '#343532'
    # Main ridge at y -3.60. West return intersects a shallower transverse roof.
    house.extrude([(-7.65,.49),(1.15,.49),(1.15,6.98),(-3.6,9.57),
                   (-7.65,7.29)],-5.46,7.27,'clapboard',pale)
    B(-5.46,7.27,-7.65,1.15,-.61,.49,'stone','#70685d')
    house.extrude([(0,.45),(7.79,.45),(7.79,6.48),(3.3,8.61),(0,6.94)],
                  -5.49,-2.95,'clapboard',pale)
    B(-2.95,2.27,0,7.79,.45,6.31,'clapboard',pale)
    B(-5.49,2.27,0,7.79,-.37,.45,'stone','#766f64')
    house.extrude([(2.59,.42),(7.79,.42),(7.79,6.44),(3.29,8.54),
                   (2.59,8.16)],-10.11,-5.49,'clapboard','#ddd9c7')
    B(-10.11,-5.49,2.59,7.79,-.19,.42,'stone','#776d5b')
    # Trim the two opposing slopes at their valley (y about 0.6).
    for a,x,y,z,u,v,fascia in [(-5.7,7.52,-3.6,9.61,-7.97,7.14,True),
                         (-5.7,-2.92,-3.6,9.61,.65,7.263,False),
                         (-2.92,7.52,-3.6,9.61,1.47,6.81,True),
                         (-10.35,-5.41,3.28,8.65,8.07,6.36,True),
                         (-5.41,-2.89,3.28,8.65,7.78,6.499,False),
                         (-5.77,-2.89,3.28,8.65,.55,7.262,False),
                         (-10.35,-5.72,3.28,8.65,2.31,8.13,True)]:
        house.extrude([(u,v-.14),(y,z-.14),(y,z),(u,v)],a,x,'roof_asphalt',slate)
        if fascia:
            B(a+.02,x-.02,u-.05,u+.05,v-.23,v-.054,'wood',cream)
    # Measured central run, falling toward the north and east
    joint = Mesh()
    joint.extrude([(-2.31,6.44),(2.96,8.42),(5.44,7.07),
                   (5.44,7.25),(2.96,8.60),(-2.31,6.62)],-1.48,7.89,'roof_asphalt','#686965')
    joint.extrude([(-2.25,5.98),(5.43,5.98),(5.43,7.1),
                   (2.96,8.44),(-2.25,6.48)],1.1,7.77,'clapboard',pale)
    house.add(joint,yaw=math.pi/2)
    # Porch roofs step round the projecting south bay.
    for x,X,y,Y,z in [(7.27,9.22,-6.72,.22,3.93),(2.27,6.49,1.17,2.49,4.06),
                      (2.27,4.31,2.49,7.81,3.99)]:
        B(x,X,y,Y,.38,.57,'wood','#938572')
        B(x,X-.07,y+.02,Y-.02,-.54,.38,'wood',pine)
        B(x-.03,X+.2,y-.17,Y+.17,z-.14,z,'roof_membrane',tar)
        B(X-.03,X+.18,y-.13,Y+.13,z-.31,z-.14,'wood',cream)
    B(2.27,7.26,1.15,1.17,.39,6.91,'clapboard',pale)
    B(2.27,7.26,1.15,1.17,-.48,.39,'stone','#786c58')
    B(3.09,6.08,-8.29,-7.64,-.45,4.05,'clapboard',pale)
    B(2.94,6.23,-8.44,-7.61,4.05,4.18,'roof_membrane',tar)

    def opening(x,y,angle,z,w=.94,t=1.71,screen=False):
        f = Mesh()
        a = w/2
        f.box(-a,a,-.055,.013,0,t,'glass','#374641')
        for u in [-a,a]:
            f.box(u-.052,u+.052,-.145,.021,-.05,t+.07,'wood',pine)
        if not lod:
            f.box(-a-.13,a+.13,-.19,.027,-.112,-.05,'wood',cream)
            f.box(-a-.102,a+.102,-.16,.04,t+.07,t+.17,'wood',pine)
            if screen:
                f.box(-a+.05,a-.05,-.102,-.055,.02,1.03,'wood','#a6a389')
                for v in [.08,.55,1.02,2.04]:
                    f.box(-a+.04,a-.04,-.12,-.06,v,v+.054,'wood',cream)
                f.tube((-.39,-.11,.94),(-.39,-.21,.94),.038,slot='metal',color='#af925a')
            else:
                f.box(-.016,.016,-.087,-.055,.018,t-.018,'wood',cream)
                for v in [.32,.66]:
                    f.box(-a+.04,a-.04,-.103,-.045,v*t,v*t+.037,'wood',cream)
        h = math.radians(angle)
        house.add(f,(x,y,z),h)

    opening(7.27,-3.63,90,.59,1.06,2.31,True)
    for y in [-5.89,-1.06]:
        opening(7.27,y,90,.93,1.04,2.18)
        opening(7.27,y,90,4.74)
    opening(7.27,-3.61,90,7.29,.74,1.24)
    for z in [1.03,4.46]:
        for x in [-8.92,-6.68,-3.42,.48]:
            opening(x,7.79,180,z)
        for y in [-6.02,-3.26,-.44]:
            opening(-5.46,y,-90,z)
        for x in [-3.84,-1.07,1.68,4.95]:
            if x<3 or z>4:
                opening(x,-7.65,0,z)
        for y in [4.21,6.52]:
            opening(-10.11,y,-90,z)
            opening(2.27,y,90,z)
    for x in [3.88,5.27]:
        opening(x,-8.29,0,1.02,.88,1.93)
    for x,y,z in [(9.12,-6.59,3.81),(9.12,-4.84,3.81),(9.12,-2.47,3.81),
                  (9.12,.1,3.81),(6.33,2.35,3.92),(4.17,2.66,3.86),
                  (4.17,5.11,3.86),(4.17,7.68,3.86)]:
        B(x-.084,x+.084,y-.084,y+.084,.57,z,'wood',cream)
        if not lod:
            for u in [.58,z-.26]:
                B(x-.123,x+.123,y-.123,y+.123,u,u+.16,'wood',cream)
    if not lod:
        for y in [-6.59,-4.84,-2.47,.1]:
            B(9.08,9.23,y-.07,y+.07,-.53,.36,'wood',cream)
        for y in [-5.82,-1.22]:
            for k in range(10):
                u = y-.61+k*.127
                B(9.15,9.17,u,u+.044,-.37,.37,'wood','#405347')
        B(7.28,7.41,-2.87,-2.71,2.1,2.45,'metal',pine)
        B(7.41,7.43,-2.85,-2.73,2.14,2.41,'lit_glass','#eddfae')
        for y in [-7.54,1.04]:
            B(7.26,7.38,y-.057,y+.057,.5,6.92,'wood',cream)
        for y in [-5.82,-1.22]:
            for z in [-.07,.09,.25]:
                B(9.166,9.19,y-.63,y+.63,z,z+.032,'wood',pine)
        for x,y,head in [(-9.98,7.84,6.40),(-5.35,-7.7,7.22)]:
            house.tube((x,y,-.27),(x,y,head),.053,n=8,slot='metal',color=cream)
    for j in range(4):
        B(9.22+.31*j,9.53+.31*j,-4.66,-2.6,-.56,.397-.173*j,'wood',pine)
    m.add(house,yaw=math.radians(-29.2))
