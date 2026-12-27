"""Single-storey 2001 club/lodge record. Survey controls ridge, side
extensions and rear shed. Designed as a small hall with a sheltered entry.
"""
from math import pi, sin, cos
from mesh import Mesh

NAME = 'cloud_ma_112466_900642'
IDS = ['ma-112466_900642']
cream, sage, rust = '#f0dfba', '#809083', '#c36233'
dark, oak = '#354741', '#865339'


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    yaw = .549
    ring = [(x*cos(yaw)+y*sin(yaw),y*cos(yaw)-x*sin(yaw)) for x,y in b['ring']]

    def height(x):
        return 6.15-.412*abs(x-.29)

    for p,q in zip(ring,ring[1:]+ring[:1]):
        a.poly([(*p,-1.2),(*q,-1.2),(*q,.31),(*p,.31)],'stone','#928274')
        wall = [(*p,.31),(*q,.31),(*q,height(q[0])-.09)]
        if p[0]*q[0]<0:
            wall.append((.29,q[1]+(.29-q[0])*(p[1]-q[1])/(p[0]-q[0]),6.06))
        a.poly(wall+[(*p,height(p[0])-.09)],'clapboard',sage)
        if not lod:
            x,y=p
            box(x-.07,x+.07,y-.07,y+.07,.3,height(x)-.11,'paint',cream)

    roof = Mesh()
    for x,X,l,r in [(-7.39,.29,-11.86,11.44),(.29,7.24,-11.86,11.44),
                    (-8.91,-7.39,6,9),(7.24,8.47,2.67,9.04)]:
        z,Z=height(x),height(X)
        roof.extrude([(-x,z),(-X,Z),(-X,Z-.15),(-x,z-.15)],l,r,'roof_seam',rust)
        if not lod:
            for j in range(round((r-l)/.51)):
                t=l+.22+j*.51
                roof.extrude([(-x-.024,z+.037),(-X+.024,Z+.037),(-X+.024,Z-.02),(-x-.024,z-.02)],
                             t,t+.032,'metal','#914429')
        for t in [l,r]:
            roof.extrude([(-x+.012,z-.04),(-X-.012,Z-.04),(-X-.012,Z-.23),(-x+.012,z-.23)],
                         t-.04,t+.04,'paint',cream)
    a.add(roof,yaw=pi/2)

    def light(x,y,angle,w=.65,z=.81,h=1.41,door=False):
        f = Mesh()
        F = f.box
        F(-w,w,-.072,-.015,z+.04,z+h-.02,'glass','#384b50')
        for u in [-w,w]:
            F(u-.07,u+.07,-.16,.03,z,z+h,'wood',cream)
        for v in [z,z+h]:
            F(-w-.11,w+.11,-.21,.02,v-.025,v+.055,'wood',cream)
        F(-w,w,-.13,-.068,z+h*.57,z+h*.57+.055,'paint',dark)
        if not lod:
            for u in ([-.035,.035] if door else [0]):
                F(u-.025,u+.025,-.148,-.062,z+.06,z+h-.01,'wood',oak if door else cream)
            if door:
                F(-w,w,-.173,-.05,z+.073,z+.67,'wood',oak)
                for u in [-.16,.16]:
                    F(u-.025,u+.025,-.24,-.07,z+.86,z+1.15,'metal','#be9652')
            else:
                F(-w,w,-.126,-.061,z+h*.79,z+h*.79+.035,'paint',cream)
        a.add(f,(x,y,0),angle)

    for x in [-5.16,-3.42,3.42,5.16]:
        light(x,11.13,pi)
    light(0,11.13,pi,1,.11,2.24,True)
    light(.28,11.13,pi,.77,3.77,1.22)
    box(-2,2,11.1,12.84,-.5,.104,'concrete','#b5ab99')
    a.extrude([(11.06,2.93),(12.94,2.56),(12.94,2.71),(11.06,3.08)],-2.15,2.15,'roof_seam',rust)
    for x in [-1.78,1.78]:
        box(x-.11,x+.11,12.46,12.68,.09,2.66,'wood',oak)
        box(x-.18,x+.18,12.39,12.75,.1,.57,'stone','#a19581')
        if not lod:
            a.tube((x,12.55,1.92),(x*.6,12.55,2.63),.078,n=4,slot='wood',color=oak)
            box(x-.12,x+.12,11.12,11.31,1.64,2.02,'metal',dark)
            box(x-.081,x+.081,11.3,11.36,1.7,1.94,'lit_glass','#ffdf99')
    for y in [-8,-5.9,-1.1,1,4.53]:
        light(-7.14,y,-pi/2)
    light(-8.75,7.51,-pi/2,.72)
    for y in [-8.83,-4.8,-.77]:
        light(7.01,y,pi/2,1.05,1.05,1.22)
    for y in [4.22,5.86,7.5]:
        light(8.28,y,pi/2,.52)
    for x in [-5.4,-3.14,-.88]:
        light(x,-11.55,0,.6,1.22,.94)
    light(3.83,-11.55,0,.94,-.115,2.13,True)
    a.extrude([(-13.52,2.86),(-11.51,3.14),(-11.51,3.28),(-13.52,3)],1.95,5.85,'metal_panel',rust)
    for x in [2.12,5.68]:
        box(x-.07,x+.07,-13.43,-13.29,-.44,2.94,'metal',dark)
    box(2,5.81,-13.55,-11.49,-.62,-.13,'concrete','#a19689')
    if not lod:
        for x in [-7.34,7.19]:
            for y in [-10.92,1.92]:
                box(x-.09,x+.09,y-.08,y+.08,.03,height(x)-.11,'metal',dark)
        for i in range(9):
            box(-.47,1.04,-11.72,-11.54,3.88+i*.106,3.96+i*.106,'wood',dark)
    m.add(a,yaw=yaw)
