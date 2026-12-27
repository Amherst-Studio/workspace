"""1963 Colonial.
MEASURED parallel high and low gables and shallow eastern porch.
FOUND vinyl, asphalt and attached garage on Amherst card 2693. Town Vision
photo shows an earlier blue finish. Card photo shows tan siding, octagon,
white casings and a new covered entrance.
INFERRED porch hip from aerial. MADE UP back deck rail and return windows.
"""
from math import radians, pi, cos, sin
from pathlib import Path
import sys
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_toa_16236 import face, plane, flue

NAME = 'cloud_toa_16234'
IDS = ['toa-16234']


def build(b,lod,m,pieces):
    h = Mesh()
    blue, white, asphalt = '#d4d0b8', '#efefe2', '#645e58'
    def wall(*args, **opts):
        face(h,lod,*args,blue,white,grid=(2,2),solid=True,**opts)

    # The garage roof dies into the north gable. The door is wider than
    # the setback between the front walk and the paved drive.
    for a,c,s,n,r,z,e in [(-4.68,3.98,-8.52,1.04,-.27,7.51,5.64),
                           (-4.65,3.84,1.01,9.04,-.43,4.87,3.04)]:
        s -= .31
        n += .36
        plane(h,[(a-.32,s,e-.14),(r,s,z),(r,n,z),(a-.32,n,e-.14)],
              asphalt,white,'roof_asphalt',[0,1,3])
        plane(h,[(r,s,z),(c+.32,s,e-.14),(c+.32,n,e-.14),(r,n,z)],
              asphalt,white,'roof_asphalt',[1,2,3])
    def pipe(f,station):
        if lod:return
        for k in range(8):
            x=station(5.48)-2.51+k*.63
            for j in range(4):
                z=.15+j*.555
                f.box(x,x+.558,.061,.103,z,z+.384,'wood','#d2d3c5','b')
        for u in (8.87,2.31):
            x=station(u)
            f.tube((x,-.1,.22),(x,-.1,2.78),.045,n=6,slot='metal',color=white)
            f.tube((x,-.1,.22),(x,-.39,.09),.045,n=6,slot='metal',color=white)
    wall('W',-4.65,1.04,9.04,3.02,[(5.48,.04,5.16,2.26,"#d9dacc")],detail=pipe)
    wall('N',9.04,-4.65,3.84,3.02,[(-2.21,1.18,1.21,1.09),(1.54,1.18,1.21,1.09)],
         peak=(-.43,4.82))
    wall('E',3.84,1.78,9.04,3.02,[(3.15,.23,1,2.05,white),(6.73,1.21,1.17,1.03)])
    h.box(3.83,4.49,2.5,3.8,-.76,.212,'concrete','#aeaa9f','ld')
    # Street, west. The town picture has the two single lower windows
    # approximately equidistant from the divided-light storm door.
    def octagon(f,at):
        x=at(-3.84)
        for r,d,slot,col in ((.452,-.086,'wood',white),(.317,-.097,'glass','#3c4848')):
            f.poly([(x+r*cos((j+.5)*pi/4),d,4.43+r*sin((j+.5)*pi/4)) for j in range(8)],slot,col)
        if not lod:
            f.box(x-.019,x+.019,-.119,-.095,4.14,4.72,'wood',white,'b')
            f.box(x-.291,x+.291,-.125,-.095,4.41,4.45,'wood',white,'b')
    wall('W',-4.68,-8.52,1.04,5.6,
         [(y,.98,1.13,1.42,(1,2)) for y in (-7.13,-.31)]
         +[(y,3.68,1.08,1.32,(1,2)) for y in (-7.13,-.31)]
         +[(-3.84,.49,1.03,2.09,white)],detail=octagon)
    # Warm timber entry canopy with a timber screen beside the door.
    pine = '#aa8053'
    h.box(-6.02,-4.66,-6.14,-1.56,-.58,.48,'wood',pine,'rd')
    for j in range(2):
        h.box(-6.35-j*.33,-6.02-j*.33,-4.93,-2.75,-.64,.32-.16*j,'concrete','#afa597','rd')
    for y in (-5.97,-1.73):
        h.box(-5.94,-5.8,y-.08,y+.08,.48,2.92,'wood',pine,'du')
        h.box(-6,-5.74,y-.13,y+.13,2.76,2.91,'wood','#906743','du')
    h.box(-6.13,-4.64,-6.27,-1.43,2.83,3.03,'wood',pine,'ru')
    plane(h,[(-6.33,-6.49,3),(-4.61,-4.94,3.86),(-4.61,-2.76,3.86),(-6.33,-1.21,3)],
          '#8d735d',pine,'roof_asphalt')
    for y,t in ((-6.49,-4.94),(-1.21,-2.76)):
        pts=[(-6.33,y,3),(-4.61,y,3),(-4.61,t,3.86)]
        plane(h,pts if y<t else pts[::-1],'#8d735d',pine,'roof_asphalt')
    h.box(-4.79,-4.66,-5.81,-4.62,.5,2.82,'wood',pine,'r')
    if not lod:
        for j in range(7):
            y=-5.78+j*.16
            h.tube((-4.83,y,.52),(-4.83,y+.11,2.82),.019,n=4,slot='wood',color='#876138')
    flue(h,-.44,-8.86,5.07,7.91,.68,.72)
    h.box(-.58,-.06,6.84,7.39,4.33,5.24,'metal',white)
    wall('N',1.04,-4.68,3.98,5.62,[(-3.39,4.24,.83,.97),(2.9,4.24,.83,.97)],peak=(-.27,7.47))
    wall('S',-8.52,-4.68,3.98,5.62,
         [(-2.73,1.05,1.14,1.31),(1.96,1.05,1.86,1.31,(4,2)),
          (-2.73,3.72,1.1,1.3),(2.24,3.72,1.1,1.3)],peak=(-.27,7.45))
    for j in range(6):
        h.box(-.65,.13,1.03,1.1,6.01+j*.087,6.066+j*.087,'wood',white,'f')
        h.box(-.64,.12,-8.58,-8.51,6.01+j*.087,6.066+j*.087,'wood',white,'b')
    wall('E',3.98,-8.52,1.04,5.61,
         [(-6.94,1.01,1.87,1.29,(4,2)),(-4.1,.58,1.64,2,(2,1))]
         +[(y,3.95,1.08,1.12) for y in (-6.91,-4.07,-.58)])
    # Glazed mudroom, its pitched lean-to and the long deck beside it.
    plane(h,[(3.94,-2.65,4.1),(7.62,-2.65,3.06),(7.62,2.02,3.06),(3.94,2.02,4.1)],
          asphalt,white,'roof_asphalt')
    wall('E',7.35,-2.41,1.78,3.07,[(-.32,1.02,3.36,1.57,(6,2))])
    for side,y in [('N',1.78),('S',-2.41)]:
        wall(side,y,3.98,7.35,3.07,
             [(5.0,.56,.93,2.09,white),(6.4,1.1,1.19,1.45)] if y<0 else [(5.77,1.1,2.38,1.45,(4,2))])
        pts=[(3.98,y,3.07),(7.35,y,3.07),(3.98,y,4.04)]
        h.poly(pts if y<0 else pts[::-1],'clapboard',blue)
    h.box(3.96,6.95,-8.11,-2.4,.31,.54,'wood','#98715a','l')
    for y in (-7.99,-6.99,-5.63,-4.14,-2.51):
        h.box(6.81,6.92,y-.06,y+.06,-.73,1.52,'wood',white)
    for a,c in ((-8.04,-6.99),(-5.63,-2.47)):
        h.box(6.77,6.96,a,c,1.43,1.51,'wood',white)
        if not lod:
            for j in range(1,round((c-a)/.13)):
                y=a+(c-a)*j/round((c-a)/.13)
                h.box(6.84,6.88,y-.022,y+.022,.535,1.43,'wood',white,'du')
    for j in range(4):
        h.box(6.95+.32*j,7.27+.32*j,-6.93,-5.69,-.72,.394-j*.145,'wood','#9c795f','ld')
    m.add(h,yaw=radians(-5.04))
