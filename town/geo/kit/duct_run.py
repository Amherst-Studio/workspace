# Rectangular duct run of about 4 m on feet: a 2.2 m straight, a square elbow, then a 1.2 m straight turned 90 degrees.
# Duct 0.6 x 0.45 m, bottom 0.3 m above the roof. z=0 is the roof surface.
import math
from mesh import Mesh
NAME='duct_run';SIZE=(2.8,1.8);KIND='unit'
DUCT='#8f969b';FOOT='#5f656a';POST='#6e7377'
PROFILE=[(-.3,.3),(.3,.3),(.3,.75),(-.3,.75)]      # (y,z) section of the duct
def foot(m,x,y):
    m.box(x-.05,x+.05,y-.05,y+.05,-.4,.22,'metal',POST,skip='u')     # post, buried below the roof
    m.box(x-.13,x+.13,y-.13,y+.13,.22,.30,'metal',FOOT,skip='d')     # plate under the duct
def leg_b():
    B=Mesh('duct_b');B.extrude(PROFILE,0,1.2,'metal',DUCT);return B
def build(m,feet):
    m.extrude(PROFILE,-2.0,.2,'metal',DUCT)                           # straight A along +X
    m.box(.2,.8,-.3,.3,.3,.75,'metal',DUCT,skip='lb')                 # elbow block
    m.add(leg_b(),at=(.5,.3,0),yaw=math.pi/2)                         # straight B along +Y
    for x,y in feet:foot(m,x,y)
def lod0(m):build(m,((-1.7,0),(-.5,0),(.5,0),(.5,.9)))
def lod1(m):
    build(m,())
    for x,y in((-1.7,0),(-.5,0),(.5,0),(.5,.9)):m.box(x-.06,x+.06,y-.06,y+.06,-.4,.30,'metal',POST,skip='udb')
