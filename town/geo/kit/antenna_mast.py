# Four-metre mast on a base plate with three sector panels at 120 degrees, centred at 3 m. z=0 is the roof surface; the plate reaches 0.4 m below it.
import math
from mesh import Mesh
NAME='antenna_mast';SIZE=(1.0,1.0);KIND='unit'
PLATE='#6e7377';MAST='#8a9095';RADOME='#e6e8e5';ARM='#7d8287'
R=.16;ZP=3.0
def panel(lod):
    P=Mesh('panel')
    if lod==0:P.box(-.25,.25,-.06,.06,-.6,.6,'paint',RADOME,skip='b')                    # 0.5 x 0.12 x 1.2 sector panel, face toward -Y
    else:P.poly([(-.25,-.06,-.6),(.25,-.06,-.6),(.25,-.06,.6),(-.25,-.06,.6)],'paint',RADOME)
    return P
def build(m,lod):
    m.box(-.2,.2,-.2,.2,-.4,.08,'metal',PLATE,skip='d')                                    # base plate
    m.tube((0,0,.08),(0,0,4.0),.035,n=8 if lod==0 else 5,slot='metal',color=MAST,caps=(lod==0))
    for k in range(3):
        phi=k*2*math.pi/3;c,s=math.cos(phi),math.sin(phi)
        if lod==0:m.tube((0,0,ZP),((R-.06)*c,(R-.06)*s,ZP),.02,n=6,slot='metal',color=ARM)  # mounting arm
        m.add(panel(lod),at=(R*c,R*s,ZP),yaw=phi+math.pi/2)                               # yaw turns -Y to the radial direction
def lod0(m):build(m,0)
def lod1(m):build(m,1)
