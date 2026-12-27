"""House of several gabled parts and low wings by Route 9, Hadley (ma-110805_900199), recorded as built 1940. LOOKS UNPROVEN.

MEASURED  2015 laser scan: where each part stands, its ridge and eave heights and which way its roof falls.
          2025 MassGIS aerial picture: brown and dark grey shingle roofs, drive coming in from the south.
FOUND     Record: a conventional house of 1940. No picture of its walls was looked for beyond the aerial view.
INFERRED  The entrance side (south, under the narrow porch roof where the drive ends).
MADE UP   Siding and its colour, every window, door and porch post, trim, skylight places.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
from mesh import Mesh
from old_campus_common import q,bx
from cloud_hadley_route9_middle_safety import gwall

NAME='cloud_hadley_route9_middle_house';IDS=['ma-110805_900199']
SIDE='#c8c9c4';TRIM='#e8e7e2';FR='#4b4d4e';GL=('#2f3d44','#394a52');BROWN='#8a7369';GREY='#6b6765';CONC='#a5a39c';FOOT=-1.3

def window(f,x,w,z0,z1,lod,door=False):
    x0,x1=x-w/2,x+w/2
    if lod:q(f,x0,x1,z0,z1,.02,GL[0],'glass');return
    if door:
        q(f,x0,x1,z0,z1,-.08,'#6e3f38','paint');bx(f,x1-.18,x1-.12,-.08,-.03,1.0,1.1,'#8f9192','metal','b')
        q(f,x-.24,x+.24,1.5,1.9,-.07,GL[1],'glass')
    else:
        q(f,x0,x1,z0,z1,-.08,GL[1],'glass')
        bx(f,x-.025,x+.025,-.08,-.02,z0,z1,TRIM,'paint','bdu')
        bx(f,x0,x1,-.08,-.01,(z0+z1)/2-.03,(z0+z1)/2+.03,TRIM,'paint','b')
        bx(f,x0-.1,x1+.1,0,.08,z0-.09,z0,TRIM,'paint','b')
    bx(f,x0-.1,x1+.1,0,.05,z1,z1+.1,TRIM,'paint','b')
    for a,o in ((x0,-.1),(x1,0)):bx(f,a+o,a+o+.1,0,.045,z0,z1,TRIM,'paint','bdu')
    for a in (x0,x1):
        P=[(a,0,z0),(a,.08,z0),(a,.08,z1),(a,0,z1)];f.poly(P if a<x else P[::-1],'paint',TRIM)

def wall(m,p0,p1,top,lod,wins=(),doors=()):
    """top: (distance along, height) points of the wall's upper edge from p0 to p1. wins (x,w,z0,z1); doors (x,w)."""
    f=Mesh();L=math.dist(p0,p1)
    holes=[(x-w/2,x+w/2,z0,z1) for x,w,z0,z1 in wins]+[(x-w/2,x+w/2,0,2.1) for x,w in doors]
    gwall(f,[(0,FOOT),(L,FOOT)]+list(reversed(top)),SIDE,holes,'clapboard')
    for x,w,z0,z1 in wins:window(f,x,w,z0,z1,lod)
    for x,w in doors:window(f,x,w,0,2.1,lod,True)
    if not lod:
        for x,z in ((0,top[0][1]),(L-.11,top[-1][1])):bx(f,x,x+.11,0,.025,FOOT,z-.02,TRIM,'paint','bu')
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))

def slab(m,pts,color,lod):
    m.poly(pts,'roof_asphalt',color)
    low=[(x,y,z-.13) for x,y,z in pts];m.poly(low[::-1],'paint',TRIM)
    for i in range(len(pts)):
        j=(i+1)%len(pts);m.poly([low[i],low[j],pts[j],pts[i]],'metal',TRIM)

def gable(m,u0,u1,v0,v1,vr,e0,zr,e1,color,lod,S={},N={},E={},W={}):
    """A block with an east-west ridge. S,N,E,W: keyword openings for the four walls (x from the left seen from outside)."""
    w=u1-u0
    wall(m,(u0,v0),(u1,v0),[(0,e0),(w,e0)],lod,**S)
    wall(m,(u1,v1),(u0,v1),[(0,e1),(w,e1)],lod,**N)
    wall(m,(u1,v0),(u1,v1),[(0,e0),(vr-v0,zr-.03),(v1-v0,e1)],lod,**E)
    wall(m,(u0,v1),(u0,v0),[(0,e1),(v1-vr,zr-.03),(v1-v0,e0)],lod,**W)
    o=.25;s0=(zr-e0)/(vr-v0);s1=(zr-e1)/(v1-vr);a,b=u0-.18,u1+.18
    slab(m,[(a,v0-o,e0-s0*o+.03),(b,v0-o,e0-s0*o+.03),(b,vr,zr+.03),(a,vr,zr+.03)],color,lod)
    slab(m,[(a,vr,zr+.03),(b,vr,zr+.03),(b,v1+o,e1-s1*o+.03),(a,v1+o,e1-s1*o+.03)],color,lod)

def draw(m,lod):
    def row(xs,z0=.95,z1=2.25,w=1.0):return tuple((x,w,z0,z1) for x in xs)
    # tall east block, two floors
    gable(m,7.5,15.9,-7.0,2.1,-2.2,6.2,8.8,5.9,GREY,lod,
          S=dict(wins=row((1.6,4.2,6.8),4.25,5.5)),N=dict(wins=row((2.0,6.4))+row((2.0,4.2,6.4),3.8,5.1)),
          E=dict(wins=row((2.6,6.5),4.2,5.5)+row((4.55,),6.4,7.4,.8)),W=dict(wins=row((4.3,),7.15,7.9,.8)))
    # middle part
    gable(m,.2,7.5,-4.0,2.1,-1.2,5.2,6.85,5.0,GREY,lod,
          S=dict(wins=row((1.7,5.0),4.25,4.95,.9)),N=dict(wins=row((1.8,5.4))+row((1.8,5.4),3.2,4.4)))
    # long west part with the entrance
    gable(m,-15.3,.2,-1.0,6.8,2.9,4.6,6.8,4.3,BROWN,lod,
          S=dict(wins=row((1.8,4.4,7.0,13.2)),doors=((10.6,1.0),)),
          N=dict(wins=row((3.0,10.6,13.2))),W=dict(wins=row((3.9,),3.6,4.6,.9)))
    # far west wing
    gable(m,-20.6,-15.3,2.1,7.7,4.4,3.1,3.9,3.0,BROWN,lod,
          S=dict(wins=row((1.5,3.8))),W=dict(wins=row((2.8,))),N=dict(wins=row((2.6,))))
    # low flat bay north of it
    wall(m,(-13.9,7.7),(-13.9,10.8),[(0,3.05),(3.1,3.05)],lod,wins=row((1.55,)))
    wall(m,(-13.9,10.8),(-17.3,10.8),[(0,3.05),(3.4,3.05)],lod,wins=row((1.7,),w=1.6))
    wall(m,(-17.3,10.8),(-17.3,7.7),[(0,3.05),(3.1,3.05)],lod)
    slab(m,[(-17.45,7.7,3.18),(-13.75,7.7,3.18),(-13.75,10.95,3.14),(-17.45,10.95,3.14)],GREY,lod)
    # north lean-to
    wall(m,(-1.4,6.8),(-1.4,11.4),[(0,3.95),(4.6,2.05)],lod,wins=row((1.3,),.9,1.9))
    wall(m,(-1.4,11.4),(-6.6,11.4),[(0,2.05),(5.2,2.05)],lod,wins=row((1.4,3.8),.8,1.7))
    wall(m,(-6.6,11.4),(-6.6,6.8),[(0,2.05),(4.6,3.95)],lod,doors=())
    slab(m,[(-6.75,6.8,4.07),(-1.25,6.8,4.07),(-1.25,11.6,2.1),(-6.75,11.6,2.1)][::1],BROWN,lod)
    # south lean-to wings in front of the middle and east parts
    wall(m,(-1.6,-7.7),(3.5,-7.7),[(0,3.55),(5.1,3.55)],lod,wins=row((1.4,3.6),w=1.2))
    wall(m,(-1.6,-1.0),(-1.6,-7.7),[(0,3.98),(2.99,3.98),(3.0,4.13),(6.7,3.48)],lod,doors=((2.0,.95),),wins=row((4.8,)))
    wall(m,(3.5,-10.5),(15.5,-10.5),[(0,3.2),(12,3.2)],lod,wins=row((1.6,4.4,7.6,10.4),w=1.3))
    wall(m,(3.5,-4.0),(3.5,-10.5),[(0,4.33),(6.5,3.16)],lod)
    wall(m,(15.5,-10.5),(15.5,-7.0),[(0,3.2),(3.5,3.9)],lod,wins=row((1.7,)))
    slab(m,[(-1.8,-7.95,3.56),(3.5,-7.95,3.56),(3.5,-4.0,4.25),(-1.8,-4.0,4.25)],BROWN,lod)
    slab(m,[(3.5,-10.75,3.24),(7.5,-10.75,3.24),(7.5,-4.0,4.45),(3.5,-4.0,4.45)],BROWN,lod)
    slab(m,[(7.5,-10.75,3.24),(15.7,-10.75,3.24),(15.7,-7.0,3.92),(7.5,-7.0,3.92)],BROWN,lod)
    slab(m,[(-1.8,-4.0,4.1),(.2,-4.0,4.1),(.2,-1.0,4.1),(-1.8,-1.0,4.1)],BROWN,lod)
    # east strip toward the road
    wall(m,(15.9,-6.2),(17.6,-6.2),[(0,3.85),(1.7,3.4)],lod)
    wall(m,(17.6,-6.2),(17.6,2.2),[(0,3.4),(8.4,3.4)],lod,wins=row((1.6,4.2,6.8),w=1.3))
    wall(m,(17.6,2.2),(15.9,2.2),[(0,3.4),(1.7,3.85)],lod)
    slab(m,[(15.9,-6.35,3.98),(17.8,-6.35,3.45),(17.8,2.35,3.45),(15.9,2.35,3.98)],GREY,lod)
    # narrow porch roof over the entrance
    slab(m,[(-14.4,-2.3,3.6),(-1.6,-2.3,3.6),(-1.6,-1.0,3.95),(-14.4,-1.0,3.95)],BROWN,lod)
    m.box(-14.4,-1.6,-2.2,-1.0,FOOT,.05,'concrete',CONC,'d')
    for x in (-14.2,-10.2,-6.3,-3.4,-1.8):m.box(x-.07,x+.07,-2.15,-2.01,.05,3.5,'paint',TRIM,'d')
    if not lod:                                                          # skylights seen from the air
        for x,v,vr,zr,v0,e0 in ((4.0,-2.6,-1.2,6.85,-4.0,5.2),(5.2,-2.6,-1.2,6.85,-4.0,5.2),(12.6,-4.4,-2.2,8.8,-7.0,6.2)):
            s=(zr-e0)/(vr-v0);z=lambda y:zr-s*(vr-y)+.09
            m.poly([(x-.4,v-.5,z(v-.5)),(x+.4,v-.5,z(v-.5)),(x+.4,v+.5,z(v+.5)),(x-.4,v+.5,z(v+.5))],'glass','#42545c')

def build(b,lod,m,pieces):
    f=Mesh();draw(f,lod);m.add(f,yaw=math.radians(4.6))
