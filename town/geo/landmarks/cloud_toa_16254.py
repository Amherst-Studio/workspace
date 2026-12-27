"""Two-family gable end. MEASURED tall street range, lower connector and flue.
FOUND clapboard, slate and two porch entries in Amherst card 7071, which
also lists another building. INFERRED west screen room and east exit.
MADE UP colour, staggered bays, double vestibule doors and gable fretwork.
"""
from math import radians
from pathlib import Path
import sys
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_toa_16236 import face, plane, flue

NAME = 'cloud_toa_16254'
IDS = ['toa-16254']


def build(b,lod,m,pieces):
    h = Mesh()
    rose, pearl, teal = '#ad6b55', '#ede0ca', '#28494c'
    slate = '#4b4c52'
    def wall(*args,**options):
        face(h,lod,*args,rose,pearl,grid=(1,2),base=.4,**options)
    # Full-height street gable behind the screened porch.
    for y,v,z,t in [(-3.46,.44,6.07,9.03),(.44,4.36,9.03,6.07)]:
        plane(h,[(-5.64,y,z),(3.14,y,z),(3.14,v,t),(-5.64,v,t)],
              slate,pearl,edges=[0,2,1 if z<t else 3])
    # Connector falls more steeply on the north. Only the part of the
    # eastern gable within this footprint belongs to this model.
    for a,c,y0,y1,y2,e,z,t in [(2.67,6.26,-3.88,-.41,3.23,6.03,7.18,5.27),
                               (6.12,7.45,-3.89,-.33,3.25,6.63,9.15,6.62)]:
        plane(h,[(a,y0,e),(c,y0,e),(c,y1,z),(a,y1,z)],slate,pearl,edges=[0,1,2])
        plane(h,[(a,y1,z),(c,y1,z),(c,y2,t),(a,y2,t)],slate,pearl,edges=[0,2,3])
    def front(f,at):
        x=at(.44)
        # Attic louvre and picked-out verge. The entry has a continuous
        # head, but each leaf has its own jamb and approach light.
        f.box(x-.46,x+.46,-.078,.01,6.87,7.89,'wood',pearl,'b')
        f.box(x-.38,x+.38,-.09,-.078,6.96,7.79,'metal',teal,'b')
        if not lod:
            for j in range(7):
                f.box(x-.37,x+.37,-.134,-.086,7+j*.113,7.043+j*.113,'wood','#598080','b')
            for k in (-1,1):
                f.tube((x,-.21,8.65),(x+k*3.5,-.21,6.04),.074,n=6,slot='wood',color=teal)
                for j in range(1,6):
                    u=x+k*.55*j
                    f.box(u-.04,u+.04,-.26,-.17,8.48-.41*j,8.74-.41*j,'wood',pearl,'u')
        f.box(.07,7.05,-.091,0,3.27,3.41,'wood',pearl,'b')
        f.box(x-1.64,x+1.64,-.41,0,2.79,2.91,'wood',pearl,'b')
        f.box(x-1.72,x+1.72,-.49,.02,2.91,3,'metal',teal,'b')
        for u in (x-1.46,x+1.46):
            if not lod:
                f.box(u-.084,u+.084,-.17,.01,1.91,2.16,'lit_glass','#efd7a5','b')
                for z in (1.88,2.16):
                    f.box(u-.112,u+.112,-.2,.018,z,z+.036,'metal',teal,'b')
            f.tube((u,-.05,2.35),(u,-.38,2.8),.055,n=6,slot='wood',color=pearl)
    wall('W',-5.41,-3.11,4.02,6.29,
         [(-2.08,1.03,1.02,1.66),(2.97,1.03,1.02,1.66),
          (-.21,.51,1.01,2.11,teal),(1.09,.51,1.01,2.11,'#344e46')]
         +[(y,4.08,1.03,1.65) for y in (-2.08,.44,2.97)],peak=(.44,8.96),detail=front,lamps=False)
    plane(h,[(-7.4,-3.03,3.42),(-5.39,-3.03,3.79),(-5.39,3.94,3.79),(-7.4,3.94,3.42)],
          slate,pearl)
    h.box(-7.12,-5.4,-2.83,3.74,-.62,.496,'wood','#8a7363','rd')
    for y in (-2.74,-.91,1.79,3.66):
        h.box(-7.09,-6.96,y-.069,y+.069,.496,3.33,'wood',pearl,'du')
    for a,c in ((-2.75,-.92),(1.8,3.67)):
        h.box(-7.081,-6.975,a,c,.5,1.32,'board_batten',rose,'du')
        for z in (1.31,3.18):
            h.box(-7.11,-6.95,a,c,z,z+.109,'wood',pearl)
        if not lod:
            for j in range(1,16):
                y=a+(c-a)*j/16
                h.box(-7.023,-7.014,y-.006,y+.006,1.41,3.18,'metal','#6d6b63','du')
    for j in range(3):
        x=-7.44-j*.32
        h.box(x,x+.32,-.82,1.7,-.62,.497-.166*j,'stone','#867a70','rd')
    for y in (-.77,1.65):
        for x,z in ((-7.14,.49),(-7.4,.49),(-8.03,.16)):
            h.box(x-.058,x+.058,y-.058,y+.058,z-.03,z+.91,'wood',pearl,'d')
            h.box(x-.08,x+.08,y-.08,y+.08,z+.91,z+.976,'wood',teal)
        h.tube((-7.14,y,1.34),(-7.4,y,1.34),.05,n=6,slot='wood',color=pearl)
        h.tube((-7.4,y,1.34),(-8.03,y,1.01),.05,n=6,slot='wood',color=pearl)
    wall('N',4.02,-5.41,2.85,6.29,[(x,z,1.05,1.65) for x in (-4.34,-2.22,-.92,1.5) for z in (1.03,4.08)])
    wall('S',-3.11,-5.41,2.85,6.29,
         [(-4.51,1.07,1.09,1.65),(-2.91,1.07,1.09,1.65)]
         +[(x,4.1,1.05,1.65) for x in (-4.51,-2.91,.32,1.69)])
    wall('E',2.85,-3.11,4.02,6.29,[],peak=(.44,8.96))
    # The south projection is a two-storey cross gable.
    for a,c,z,t in [(-1.73,.64,6.18,7.79),(.64,2.95,7.79,6.18)]:
        plane(h,[(a,-4.98,z),(c,-4.98,t),(c,-.77,t),(a,-.77,z)],slate,pearl)
    wall('S',-4.74,-1.5,2.71,6.26,[(x,z,1.02,1.58) for x in (-.13,1.42) for z in (1.06,4.12)],
         peak=(.64,7.73))
    wall('W',-1.5,-4.74,-3.11,6.26,[(-3.91,1.11,.73,1.41),(-3.91,4.17,.73,1.41)])
    wall('E',2.71,-4.74,-3.11,6.26,[])
    wall('N',3,2.85,6.28,5.36,[(4.58,1.19,1.92,1.28,(2,2)),(4.58,3.61,1.57,1.2,(2,2))])
    wall('S',-3.66,2.71,6.28,6.04,[(4.51,z,1.96,1.45,(2,2)) for z in (1.19,3.99)])
    for side,y in [('N',3),('S',-3.66)]:
        wall(side,y,6.28,7.19,6.62,[])
    wall('W',6.28,-3.66,3,6.62,[],peak=(-.33,9.08))
    wall('E',7.19,-3.66,3,6.62,[(-.33,.43,1,2.14,teal),(1.62,1.3,.9,1.13)]
         +[(y,4.07,1,1.55) for y in (-2.42,-.33,1.62)],peak=(-.33,9.08))
    h.box(7.18,8.41,-1.09,.43,-.7,.411,'wood','#7e6956','ld')
    for j in range(2):
        h.box(7.25,8.39,-1.41-j*.32,-1.09-j*.32,-.65,.27-j*.145,'wood','#8f7860','bd')
    flue(h,-1.86,.18,8.11,10.36,.69,.59)
    if not lod:
        for x in (-5.23,2.63):
            h.tube((x,4.12,.17),(x,4.12,6.04),.056,n=6,slot='metal',color=pearl)
            h.tube((x,4.12,6.04),(x,4.35,6.08),.056,n=6,slot='metal',color=pearl)
    m.add(h,yaw=radians(-3.79))
