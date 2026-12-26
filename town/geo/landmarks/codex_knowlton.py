"""Northeast quadrangle, Knowlton, Arnold and Hamlin.
MEASURED Wings, two link levels, cross gables and cupola profile from lidar.
FOUND Red brick, pale divided lights and pediments, west porches and lantern.
https://www.umass.edu/living/housing-options/residence-directory/traditional-housing/northeast-area
https://www.umass.edu/public-health-sciences/about
https://commons.wikimedia.org/wiki/Category:Arnold_House_(University_of_Massachusetts_Amherst)
INFERRED Spacing from the west photographs and threshold heights from stairs.
MADE UP Courtyard details, vent placement and unseen windows.
"""
import math
import os
import sys
from mesh import Mesh

sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (face, q, bx, wall, W, bays, pitched, chimney,
                               lamp, steps, column, downpipe, louvre)

NAME = 'codex_knowlton'
IDS = ['toa-3548']
CREAM = '#e8e8e4'
BRICK = '#a67660'
COPPER = '#739184'
IRON = '#373536'
SLATE = '#8d898d'


def fan(f, x, z, r, full):
    # Circular attic light or fanlight within the pediment.
    def point(i, radius, depth):
        t = i*math.pi/10
        return (x+radius*math.cos(t), -depth, z+radius*math.sin(t))
    for i in range(20 if full else 10):
        f.poly([(x,-.035,z),point(i,r,.035),point(i+1,r,.035)],'glass','#3d4040')
        f.poly([point(i,r,.05),point(i,r+.12,.05),point(i+1,r+.12,.05),
                point(i+1,r,.05)],'stone',CREAM)
        if i%2==0:
            f.poly([(x,-.07,z),point(i-.15,r,.07),point(i+.15,r,.07)],'wood',CREAM)


def joinery(f, x, center):
    """Inset paired doors inside the existing stone reveal."""
    enamel = CREAM if center else IRON
    brass = '#aa925c'
    bx(f, x-.86, x+.86, -.37, .085, 1.481, 1.521, '#a89c83', 'metal')
    for side in (-1, 1):
        u = x + side*.42
        # Bottom field panel and projecting rails around each upper light.
        bx(f, u-.246, u+.246, -.345, -.312, 1.65, 2.17, enamel, 'wood')
        bx(f, u-.334, u+.334, -.344, -.29, 1.55, 1.64, brass, 'metal')
        for h in (2.29, 3.38):
            bx(f, u-.249, u+.249, -.348, -.30, h, h+.046, enamel, 'wood')
        for t in (-.235, .235):
            bx(f, u+t-.018, u+t+.018, -.347, -.301, 2.338, 3.375, enamel, 'wood')
        if center:
            for h in (2.67, 3.03):
                q(f, u-.219, u+.219, h, h+.035, -.314, enamel, 'wood')
            q(f, u-.019, u+.019, 2.33, 3.38, -.307, enamel, 'wood')
        bx(f, u-.164, u+.164, -.345, -.265, 3.433, 3.523, '#686254', 'metal')
        f.tube((u,.265,3.48), (u+side*.24,.21,3.57), .018,
               n=6, slot='metal', color=brass)
        # The pull in the shared door has a small backing plate.
        h = x+side*.24
        q(f, h-.058, h+.058, 2.37, 2.80, -.342, brass, 'metal')
        bx(f, x+side*.79-.04, x+side*.79+.04, -.36, -.22, 1.53, 3.575, enamel, 'wood')
    bx(f, x-.845, x+.845, -.34, -.19, 3.585, 3.625, enamel, 'wood')
    if not center:
        q(f,x-.74,x+.74,3.665,3.916,.175,'#39332a','glass')
        for j in range(-2,3):
            u=x+j*.26
            bx(f,u-.018,u+.018,.164,.211,3.66,3.925,CREAM,'wood')
    bx(f,x+.877,x+1.01,.16,.223,2.51,2.765,'#344145','metal')
    q(f,x+.898,x+.99,2.697,2.72,.234,'#bbcf94','lit_glass')


def portal(f, x, center, ramp):
    joinery(f, x, center)
    bx(f,x-1.44,x+1.44,0,1.25,-1.3,1.48,'#a09783')
    steps(f,x-1.36,x+1.36,1.48,1.25,.29)
    for s in (-1,1):
        column(f,x+s*1.13,.92,1.48,4.02,.21,8,CREAM)
        lamp(f,x+s*1.65,3.2)
    bx(f,x-1.51,x+1.51,0,1.32,4.02,4.25,CREAM,'wood')
    if center:
        # Two-storey projecting bay over the central double doors.
        bx(f,x-1.32,x+1.32,0,1.1,4.25,9.66,CREAM,'wood')
        for h in (4.58,7.56):
            for u in (-.78,0,.78):
                q(f,x+u-.34,x+u+.34,h,h+1.52,1.12,'#3e4546','glass')
                for i in range(1,5):
                    q(f,x+u-.34,x+u+.34,h+i*.3,h+i*.3+.035,1.14,CREAM,'wood')
        bx(f,x-1.44,x+1.44,0,1.26,9.66,9.85,CREAM,'wood')
        bx(f,x-1.42,x+1.42,1.25,1.32,5.06,5.13,IRON,'metal')
        for i in range(15):
            u=x-1.4+i*.2
            bx(f,u,u+.035,1.26,1.31,4.25,5.06,IRON,'metal')
    else:
        roof=Mesh()
        pitched(roof,-1.41,1.41,-1.29,0,4.26,19,'v',over=.11,color=COPPER,gable=CREAM)
        f.add(roof,at=(x,0,0))
    if ramp:
        slab=Mesh()
        slab.extrude([(1.44,-1.25),(14.4,-1.25),(14.4,.55),(1.44,1.48)],-1.98,-.12,'concrete','#b1a998')
        f.add(slab,at=(x,0,0),yaw=math.pi/2)
        # Ramp descends to the left as seen from outside.
        f.tube((x-1.44,-1.9,2.35),(x-14.4,-1.9,1.42),.04,n=6,slot='metal',color=IRON)
        for j in range(7):
            u=x-1.44-j*2.16
            bx(f,u-.03,u+.03,1.87,1.93,1.45-j*.155,2.35-j*.155,IRON,'metal')


def elevation(f,L,lod,brick,n,door=None,center=False,ramp=False,stair=False):
    ops=[]
    positions = bays(L,n,.15)
    if door is not None and not center:
        # Two bays before the projecting three-bay entrance, six beyond.
        offsets = [-11.35,-7.75,-3.65,0,3.65,7.75,11.05,14.35,17.65,20.95,24.25]
        positions = sorted(door + d*(1 if ramp else -1) for d in offsets)
    for j,x in enumerate(positions):
        if door is not None and abs(x-door)<1.35:
            continue
        if stair and j==1:
            ops.append(W(x,1.55,4.85,7.75,arch=True,stonearch=True,bars=(3,3),head=None))
            ops.append(W(x,1.1,.63,2.73,door=True,head=None))
            continue
        for k,(z,h) in enumerate(((1.92,1.76),(4.84,1.48),(7.64,1.46),(10.41,1.12))):
            width=1.04
            if k==0 and door is not None and abs(x-door)<4.0:
                width=2.44
            ops.append(W(x,width,z,z+h,bars=(4 if width>2 else 2,3 if k<3 else 2),
                         head=None,sill=False,frame=CREAM,glass=('#424644','#313a40','#515354')[(j+k)%3]))
    if door is not None:
        ops.append(W(door,1.68,1.48,3.58,door=True,leaf=CREAM if center else IRON,head=None,sill=False))
        if not center:
            for z in (4.84,7.64):
                ops.append(W(door,1.14,z,z+1.5,frame=CREAM,sill=False,head=None,bars=(2,3)))
        ops.append(W(door,1.1,10.41,11.53,frame=CREAM,sill=False,head=None,bars=(2,2)))
    wall(f,L,-1.32,12.04,brick,ops,lod)
    if lod:
        return
    bx(f,0,L,0,.18,11.76,12,CREAM,'wood','blr')
    q(f,0,L,4.14,4.26,.035,'#7c453a')
    for o in ops:
        if not o.get('door'):
            if o['z0'] < 4:
                a,b = o['x0'],o['x1']
                bx(f,a-.075,b+.075,-.035,.162,o['z0']-.103,o['z0']-.008,CREAM,'stone','blr')
                bx(f,a-.05,b+.05,-.016,.045,o['z1']+.008,o['z1']+.17,'#885747','brick','blr')
                if b-a > 2:
                    for t in (-.41,.41):
                        u=(a+b)/2+t
                        bx(f,u-.041,u+.041,-.201,-.11,o['z0'],o['z1'],CREAM,'wood','bdu')
            else:
                q(f,o['x0']-.05,o['x1']+.05,o['z0']-.074,o['z0'],.06,CREAM,'stone')
    if door is not None:
        portal(f,door,center,ramp)
        fan(f,door,12.5 if center else 13.15,1.12 if center else .42,not center)
        if not center:
            for s in (-1,1):
                f.poly([(door,-.25,15.27),(door+s*5.7,-.25,11.93),
                        (door+s*5.7,-.25,12.17),(door,-.25,15.51)][::s],'wood',CREAM)
            bx(f,door-1.09,door+1.09,0,.16,3.62,3.96,CREAM,'stone')
            for s in (-1,1):
                bx(f,door+s*.94-.105,door+s*.94+.105,0,.16,1.48,3.62,CREAM,'stone')
        for s in (-1,1):
            downpipe(f,door+s*5.92,11.84)
    elif not stair:
        louvre(f,L-.98,1.1,.62,1.18)


def lantern(g,lod):
    x=-2.45
    g.box(x-2.58,x+2.58,-2.59,2.59,13.8,17.04,'wood',CREAM,'d')
    g.box(x-2.72,x+2.72,-2.72,2.72,16.9,17.15,'stone','#e6e5df','d')
    g.lathe([(1.93,17.15),(1.93,17.48),(1.68,17.58),(1.68,20.63),
             (1.9,20.73),(1.9,20.94),(1.39,21.15),(1.39,23.1),(1.57,23.22),
             (1.57,23.36)],8,(x,0),'wood',CREAM,False)
    g.lathe([(1.46,23.36),(1.31,24.12),(.92,24.76),(.25,25.06)],8,(x,0),'metal',COPPER,False)
    if lod:
        return
    for angle in range(4):
        rail=Mesh()
        bx(rail,-2.46,2.46,2.48,2.57,17.84,17.94,CREAM,'wood')
        for u in (-2.5,-1.25,0,1.25,2.5):
            if u < 2.5:
                bx(rail,u-.055,u+.055,2.46,2.59,17.15,18.02,CREAM,'wood')
            if u<2.5:
                for start,end in ((17.2,17.84),(17.84,17.2)):
                    rail.tube((u,-2.51,start),(u+1.25,-2.51,end),.04,n=4,slot='wood',color=CREAM,caps=False)
        g.add(rail,at=(x,0,0),yaw=angle*math.pi/2)
    g.tube((x,0,25),(x,0,26.47),.055,n=6,slot='metal',color=IRON)
    g.tube((x-.64,0,26.16),(x+.64,0,26.16),.038,n=6,slot='metal',color=IRON)
    for i in range(8):
        f=Mesh()
        q(f,-.49,.49,17.73,20.48,1.56,'#494437','metal')
        for j in range(14):
            q(f,-.5,.5,17.77+j*.195,17.835+j*.195,1.59,CREAM,'wood')
        q(f,-.37,.37,21.38,22.54,1.3,'#37444a','glass')
        for j in range(8):
            a,b=j*math.pi/8,(j+1)*math.pi/8
            f.poly([(0,-1.3,22.54),(.37*math.cos(a),-1.3,22.54+.37*math.sin(a)),
                    (.37*math.cos(b),-1.3,22.54+.37*math.sin(b))],'glass','#37444a')
        q(f,-.025,.025,21.38,22.89,1.33,CREAM,'wood')
        for z in (21.69,22,22.31,22.54):
            q(f,-.37,.37,z,z+.045,1.32,CREAM,'wood')
        g.add(f,at=(x,0,0),yaw=(i+.5)*math.pi/4)


def build(b,lod,m,pieces):
    g=Mesh()
    def facade(p,r,*args):
        face(g,p,r,lambda f,L:elevation(f,L,lod,*args))
    for side in (-1,1):
        a,e=(-8.75,3.7) if side<0 else (-8.38,4.02)
        end=19.94 if side<0 else 20.5
        brick='#aa7d65' if side<0 else '#9f7563'
        y0,y1=sorted((44*side,83.34*side))
        center=side*57.2
        facade((a,y1),(a,y0),brick,13,y1-center,False,side<0,side>0)
        facade((e,min(44*side,71.2*side)),(e,max(44*side,71.2*side)),brick,9)
        facade((a if side>0 else e,44*side),(e if side>0 else a,44*side),brick,3)
        facade((end if side>0 else a,83.34*side),(a if side>0 else end,83.34*side),brick,9)
        facade((e if side>0 else end,71.2*side),(end if side>0 else e,71.2*side),brick,5)
        low,high=sorted((71.2*side,83.34*side))
        facade((end,low),(end,high),brick,3)
        if not lod:
            face(g,(a if side>0 else e,44*side),(e if side>0 else a,44*side),
                 lambda f,L:fan(f,L/2,13.15,.45,True))
            face(g,(end,low),(end,high),lambda f,L:fan(f,L/2,13.15,.45,True))
        pitched(g,a,e,y0,y1,12,29.6,'v',over=.24,color=SLATE,gable=brick,lod=lod)
        pitched(g,(a+e)/2,end,*sorted((71.2*side,83.34*side)),12,29.7,over=.23,color=SLATE,gable=brick,lod=lod,ends=(False,True))
        pitched(g,a,-2.4,center-5.7,center+5.7,12,31,over=.21,color=SLATE,gable=brick,lod=lod,ends=(True,False))
        chimney(g,2,side*48,12.72,16.26,1.08,.85,lod)
        for t,u,h,w in [(29.3,36.4,7.26,11.1),(36.4,44,4.52,9.95)]:
            c,d=sorted((side*t,side*u))
            left,right=-2.3-w/2,-2.3+w/2
            if h>6:
                g.box(left,right,c,d,-1.32,h,'brick',brick,'du')
            else:
                g.box(left+2,right-2,c,d,-1.32,h-.17,'glass','#384242','du')
                for y in bays(d-c,5):
                    g.box(left+1.94,right-1.94,c+y-.04,c+y+.04,-1.3,h-.2,'metal',CREAM,'du')
                for x in (left+.2,right-.2):
                    g.box(x-.095,x+.095,c+.47,c+.66,-1.3,h-.18,'metal',CREAM,'du')
            g.box(left-.12,right+.12,c-.12,d+.12,h-.18,h,'roof_membrane','#676869')
            if not lod:
                for p,r in [((left,d),(left,c)),((right,c),(right,d))]:
                    def link(f,L):
                        if h<6:
                            return
                        for x in bays(L,4):
                            bx(f,x-.72,x+.72,0,.12,1.5,3.96,CREAM,'wood')
                            q(f,x-.64,x+.64,1.61,3.83,.14,'#364147','glass')
                        if h>6:
                            louvre(f,L/2,2,5.24,6.3)
                    face(g,p,r,link)
    facade((-8.79,29.3),(-8.79,-29.3),BRICK,19,29.3,True)
    facade((3.77,-29.3),(3.77,29.3),BRICK,19,29.3,True)
    for y in (-29.3,29.3):
        face(g,((-8.79 if y<0 else 3.77),y),((3.77 if y<0 else -8.79),y),
             lambda f,L:q(f,0,L,-1.32,12,0,BRICK))
    pitched(g,-8.79,3.77,-29.3,29.3,12,29.3,'v',over=.26,color=SLATE,gable=BRICK,lod=lod)
    pitched(g,-8.79,3.77,-5.8,5.8,12,29.9,over=.23,color=SLATE,gable=BRICK,lod=lod)
    chimney(g,-4.3,7.9,13.9,16.92,1,.88,lod)
    lantern(g,lod)
    m.add(g,yaw=math.radians(23.45))
