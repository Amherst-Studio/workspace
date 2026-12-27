"""1875 Colonial and attached garage.
MEASURED cross range, step down east and shallow southern gallery.
FOUND slate, clapboard, open and enclosed porches, garage (Amherst card 7109).
INFERRED double doors on south drive. FOUND pale walls, shutters and pediment on west. MADE UP corbels,
glazed porch rhythm and projecting hood over the west entrance.
"""
from math import radians
from pathlib import Path
import sys
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_toa_16236 import face, plane, flue

NAME = 'cloud_toa_16243'
IDS = ['toa-16243']


def build(b,lod,m,pieces):
    h = Mesh()
    milk, sage, spruce = '#dcded8', '#d7d8d1', '#eeeee8'
    pewter = '#747775'
    def wall(*args,**opts):
        face(h,lod,*args,milk,spruce,grid=(2,2),**opts)
    # Three successively narrower gables stepping toward the east.
    for a,c,s,n,r,e,z in [(-7.35,5.05,-3.42,6.22,1.35,5.52,7.56),
                           (4.65,7.38,-3.62,3.58,.01,5.24,6.99),
                           (6.91,14.87,-3.65,4.82,.34,2.82,4.71)]:
        plane(h,[(a,s,e),(c,s,e),(c,r,z),(a,r,z)],pewter,sage,edges=[0,1,2])
        plane(h,[(a,r,z),(c,r,z),(c,n,e),(a,n,e)],pewter,sage,edges=[0,2,3])
    # Short ridge with hips to both ends of the cross range.
    sw,se,ne,nw=[(x,y,6.00) for x,y in
                 [(-11.09,-4.07),(-3.53,-4.07),(-3.53,8.63),(-11.09,8.63)]]
    a,c=(-7.31,-.14,7.59),(-7.31,4.7,7.59)
    for panel in ([sw,se,a],[se,ne,c,a],[ne,nw,c],[nw,sw,a,c]):
        plane(h,panel,pewter,sage,edges=[1])
    def brackets(f,at):
        for y in (.15,1.5,4.72,6.11):
            x=at(y)
            for z in (1,3.76):
                a=x+(.66 if y in (.15,4.72) else -1.14)
                f.box(a,a+.48,-.059,0,z,z+1.65,'wood','#343839','b')
                if not lod:
                    for j in range(14):
                        v=z+.07+j*.112
                        f.box(a+.041,a+.439,-.078,-.055,v,v+.026,'wood','#494e4e','b')
        for j in range(12):
            x=.51+j*1.01
            f.box(x-.053,x+.053,-.34,.01,5.79,5.89,'wood',spruce,'b')
            if not lod:
                f.tube((x,-.06,5.5),(x,-.31,5.79),.056,n=4,slot='wood',color=sage)
        f.box(-.07,12.2,-.1,0,3.14,3.25,'wood',sage,'b')
        for x in (.15,11.96):
            f.tube((x,-.09,.1),(x,-.09,5.9),.053,n=6,slot='metal',color=sage)
    wall('W',-10.81,-3.81,8.33,6.06,
         [(-2.07,.48,1.09,2.14,spruce)]
         +[(y,1,1.08,1.7) for y in (.15,1.5,4.72,6.11)]
         +[(y,3.76,1.05,1.61) for y in (-2.07,.15,1.5,4.72,6.11)],detail=brackets,lamps=False)
    # Open entrance bay. The verandah beyond the corner is enclosed.
    for j in range(3):
        x=-12.26-.32*j
        h.box(x,-10.8 if not j else x+.32,-3.32,-.82,-.68,.467-j*.154,'stone','#978779','rd')
    h.box(-12.47,-10.79,-3.49,-.65,2.9,3.1,'wood',sage,'r')
    for y,v,z,t in [(-3.59,-2.07,3.12,3.83),(-2.07,-.55,3.83,3.12)]:
        plane(h,[(-12.66,y,z),(-10.77,y,z),(-10.77,v,t),(-12.66,v,t)],pewter,spruce)
    h.poly([(-12.45,-.69,3.08),(-12.45,-3.45,3.08),(-12.45,-2.07,3.74)],'wood',milk)
    for y in (-2.85,-1.29):
        h.box(-10.91,-10.8,y-.16,y+.16,.49,2.71,'wood',spruce,'r')
        h.box(-10.924,-10.91,y-.106,y+.106,1.14,2.51,'glass','#36424a','r')
        for j in range(4):
            h.box(-10.94,-10.9,y-.111,y+.111,1.39+j*.286,1.414+j*.286,'wood',spruce,'r')
    for y in (-3.13,-1.01):
        for x,z in ((-12.29,.45),(-12.83,.12)):
            h.box(x-.025,x+.025,y-.025,y+.025,z-.07,z+.86,'metal','#353636')
        h.tube((-12.29,y,1.31),(-12.86,y,.96),.03,n=6,slot='metal',color='#373637')
    for y in (-3.14,-1):
        h.box(-12.18,-12,y-.09,y+.09,.46,2.93,'wood',milk,'du')
        for z in (.47,2.65):
            h.box(-12.24,-11.94,y-.15,y+.15,z,z+.21,'wood',spruce,'du')
        h.tube((-12.09,y,2.39),(-11.53,y,2.94),.068,n=4,slot='wood',color=sage)
    wall('N',8.33,-10.81,-3.83,6.05,[(x,z,1.03,1.52) for x in (-9.28,-5.43) for z in (1.14,3.91)])
    wall('E',-3.83,5.92,8.33,6.05,[(7.1,1.15,1,1.5),(7.1,3.91,1,1.5)])
    wall('N',5.92,-3.83,4.73,5.61,[(-2.22,.41,1,2.13,spruce),(.65,1.09,1.7,1.31),(3.18,1.09,1.12,1.31)]
         +[(x,3.69,1.06,1.4) for x in (-2.22,.65,3.18)])
    for j in range(3):
        h.box(-3.03,-1.41,5.91 if not j else 6.52+j*.32,6.84+j*.32,-.71,.395-.134*j,'stone','#938c84','fd')
    wall('E',4.73,-3.33,5.92,5.62,[(4.61,1.05,1.17,1.49),(4.61,3.66,1.17,1.42)],peak=(1.35,7.49))
    wall('S',-3.81,-10.81,-3.83,6.05,[(-8.96,4.17,1,1.35),(-5.65,4.17,1,1.35)])
    wall('S',-3.11,-3.83,4.98,5.64,[(x,4.11,1.04,1.13) for x in (-2.52,-.45,1.46,3.63)])
    # South sunroom, hipped end over the enclosed west bay.
    plane(h,[(-10.39,-7.82,3.42),(-4.83,-7.82,3.42),(-7.65,-5.49,4.55)],'#555657',sage)
    plane(h,[(-10.39,-7.82,3.42),(-7.65,-5.49,4.55),(-7.65,-3.7,4.55),(-10.39,-3.7,3.42)],'#555657',sage)
    plane(h,[(-7.65,-5.49,4.55),(-4.83,-7.82,3.42),(-4.83,-3.7,3.42),(-7.65,-3.7,4.55)],'#555657',sage)
    plane(h,[(-5.91,-7.82,3.43),(5.31,-7.82,3.43),(5.31,-3.02,4.03),(-5.91,-3.02,4.03)],
          '#646866',sage)
    wall('W',-10.06,-7.5,-3.81,3.4,[(-5.64,1.02,2.95,1.82,(4,2))])
    wall('S',-7.5,-10.06,4.98,3.36,[(x,.92,1.07,1.79,(1,2)) for x in (-9,-7.68,-6.36,-5.04,-3.22,-1.9,-.58,.74,2.06,3.38)])
    wall('E',4.98,-7.5,-3.33,3.4,[(-6.42,.56,1.04,2.15,spruce),(-4.62,1.03,1.27,1.54)])
    for j in range(3):
        h.box(4.97,6.17,-7.48-j*.31,-3.37 if not j else -7.17-j*.31,-.72,.544-j*.171,'wood','#87684c','ld')
    # Connector, garage and rear storage nook.
    wall('S',-3.33,4.98,7.11,5.32,[(6.07,1.1,1.17,1.47),(6.07,3.47,1.17,1.42)])
    wall('N',3.31,4.73,7.11,5.32,[(6,1.07,1.19,1.41),(6,3.47,1.18,1.42)])
    wall('E',7.11,-3.33,3.31,5.32,[(-1.56,3.84,.79,1.06),(1.56,3.84,.79,1.06)],peak=(.01,6.9))
    wall('S',-3.33,7.11,14.53,2.92,[(9.86,.05,2.65,2.32,sage),(12.91,.05,2.65,2.32,sage)])
    wall('N',4.49,7,14.53,2.93,[(8.71,.24,.98,2.11,spruce),(12.29,1.21,1.61,1.09)])
    wall('E',14.53,-3.33,4.49,2.92,[(y,1.17,1.43,1.12) for y in (-1.24,2.42)],peak=(.34,4.64))
    wall('W',7,3.31,4.49,2.92,[])
    plane(h,[(6.83,3.19,3.64),(7.18,3.19,3.64),(7.18,4.79,2.86),(6.83,4.79,2.86)],pewter,sage)
    flue(h,-4.69,.84,6.48,8.68,.68,.79)
    m.add(h,yaw=radians(-5.74))
