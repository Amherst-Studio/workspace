"""Farmhouse with a turned corner gallery.
MEASURED long ridge and low south return. FOUND shingle siding, slate and
open porch (Amherst card 7049). INFERRED stairs serve the south gallery.
FOUND yellow walls, paired loft lights and white porch in the town photo.
MADE UP south and east windows, post profiles and rear fixtures.
"""
from math import radians
from pathlib import Path
import sys
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_toa_16236 import face, plane, flue

NAME = 'cloud_toa_16195'
IDS = ['toa-16195']


def build(b,lod,m,pieces):
    house = Mesh()
    field, linen, putty = '#f5f1d6', '#f1f0e6', '#d3d3c6'
    roof = '#777377'
    def side(*args,**options):
        face(house,lod,*args,field,linen,material='wall_shingle',grid=(1,2),base=.5,**options)
    # Two small attic sashes flank the centreline. The open porch
    # occupies the west end of the mapped footprint.
    for y,v,z,t in [(-3.48,1,6.43,9.66),(1,5.39,9.66,6.43)]:
        plane(house,[(-5.31,y,z),(5.73,y,z),(5.73,v,t),(-5.31,v,t)],
              roof,linen,edges=[0,2,1 if z<t else 3])
    def attic(f,at):
        for x in (at(.58),at(1.42)):
            f.box(x-.412,x+.412,-.064,.01,6.86,8.35,'wood',linen,'b')
            f.box(x-.34,x+.34,-.077,-.063,6.94,8.26,'glass','#394655','b')
            if not lod:
                f.box(x-.34,x+.34,-.109,-.071,7.54,7.59,'wood',linen,'b')
        x=at(1)
        f.box(x-.23,x+.23,-.057,.01,8.44,8.87,'wood',linen,'b')
        for j in range(4):
            f.box(x-.17,x+.17,-.079,-.049,8.49+.093*j,8.54+.093*j,'metal','#84847a','b')
        for a in (0,7.5):
            f.box(a-.1,a+.7,-.29,.03,6.42,6.54,'wood',linen,'b')
    side('W',-4.99,-3.09,5.01,6.62,
         [(.75,.78,1.08,2.13,linen),(3.48,1.21,1.08,1.63),(-1.69,1.21,1.08,1.63),
          (3.48,4.12,.99,1.84),(.96,4.74,.45,1.08),(-1.61,4.12,.99,1.84)],
         peak=(1,9.58),detail=attic)
    # White gallery with a shallow hip, square boxed beams and round columns.
    plane(house,[(-7.39,-2.87,3.66),(-4.93,-.86,4.19),(-4.93,2.81,4.19),(-7.39,4.82,3.66)],roof,linen)
    for y,v in ((-2.87,-.86),(4.82,2.81)):
        pts=[(-7.39,y,3.66),(-4.93,y,3.66),(-4.93,v,4.19)]
        plane(house,pts if v>y else pts[::-1],roof,linen)
    house.box(-7.14,-4.97,-2.61,4.56,-.76,.76,'board_batten','#c8c8ba','rd')
    house.box(-7.21,-4.96,-2.69,4.64,3.33,3.61,'wood',linen,'ru')
    for y in (-2.47,-.29,1.83,4.42):
        house.tube((-6.95,y,.85),(-6.95,y,3.2),.107,.091,n=8 if lod else 14,slot='wood',color=linen)
        for z in (.76,3.2):
            house.box(-7.09,-6.81,y-.146,y+.146,z,z+.13,'wood',linen)
    for a,c in ((-2.47,-.29),(1.83,4.42)):
        for z in (.92,1.61):
            house.box(-7,-6.9,a,c,z,z+.076,'wood',linen)
        if not lod:
            for j in range(1,17):
                y=a+j*(c-a)/17
                house.box(-6.978,-6.93,y-.021,y+.021,.99,1.61,'wood',linen,'du')
    for j in range(4):
        house.box(-7.45-.31*j,-7.14-.31*j,-.16,1.71,-.62,.6-.156*j,'wood','#919490','rd')
    side('E',5.37,-3.09,5.01,6.62,[(2.89,1.16,1.46,1.49),(-1.51,.72,1.04,2.1,putty)]
         +[(y,4.34,.98,1.52) for y in (-1.77,2.99)],peak=(1,9.58),detail=attic)
    def utilities(f,at):
        if lod:return
        for y in (-4.79,5.1):
            x=at(y)
            f.tube((x,-.092,.19),(x,-.092,6.32),.062,n=7,slot='metal',color=linen)
            f.tube((x,-.092,6.32),(x,-.38,6.4),.062,n=7,slot='metal',color=linen)
        x=at(1.21)
        f.box(x-.19,x+.19,-.17,.02,.93,1.46,'metal','#828883','b')
        f.tube((x,-.17,1.28),(x,-.23,1.28),.122,n=10,slot='glass',color='#516465')
        f.tube((x,-.09,.1),(x,-.09,.94),.04,n=6,slot='metal',color='#585a56')
    side('N',5.01,-4.99,5.37,6.62,
         [(x,z,.99,1.69) for x in (-3.19,3.5) for z in (1.17,4.14)]
         +[(.22,4.74,.54,1.11)],detail=utilities)
    side('S',-3.09,-4.99,5.37,6.62,
         [(-3.32,1.14,1.07,1.6),(.65,.72,1,2.12,putty),(3.36,1.16,1.64,1.5)]
         +[(x,4.35,1,1.45) for x in (-3.32,.65,3.36)])
    # Kitchen porch follows both legs of the surveyed hook. Leave the
    # southwest approach open where the recorded stair lands.
    plane(house,[(-2,-5.79,3.68),(6.62,-5.79,3.68),(6.62,-3.02,4.12),(-2,-3.02,4.12)],roof,linen)
    plane(house,[(5.34,-3.82,4.08),(7.35,-3.82,3.66),(7.35,.91,3.66),(5.34,.91,4.08)],roof,linen)
    house.box(-1.79,6.4,-5.58,-3.09,.42,.701,'wood','#8a7662','b')
    house.box(5.37,7.1,-3.59,.7,.44,.687,'wood','#937964','l')
    posts=[(-1.66,-5.43),(-.62,-5.43),(2.19,-5.43),(4.25,-5.43),(6.26,-5.43),
           (6.94,-3.41),(6.94,-1.54),(6.94,.56)]
    for x,y in posts:
        house.box(x-.12,x+.12,y-.12,y+.12,-.55,.43,'stone','#766c63')
        if lod:
            house.box(x-.077,x+.077,y-.077,y+.077,.67,3.66,'wood',linen,'du')
        else:
            house.lathe([(.12,.68),(.12,1.44),(.14,1.51),(.078,1.6),(.062,2.99),(.127,3.1),(.127,3.65)],
                        n=8,center=(x,y),slot='wood',color=linen)
            for dx in (-.41,.41):
                if -1.79<x+dx<6.41 and y<-5:
                    house.tube((x,y,3.04),(x+dx,y,3.53),.066,n=4,slot='wood',color=putty)
    house.box(-1.79,6.4,-5.54,-5.34,3.41,3.63,'wood',linen,'u')
    for j in range(4):
        house.box(-.55,2.12,-5.89-j*.31,-5.58-j*.31,-.66,.54-.17*j,'wood','#927860','bd')
    # Porch skirting and rails stop either side of the recorded stair.
    house.box(6.83,7.05,-3.58,.71,3.44,3.63,'wood',linen,'u')
    for l,r in ((-1.67,-.62),(2.19,6.26)):
        house.box(l,r,-5.5,-5.38,1.47,1.55,'wood',putty)
        if not lod:
            for j in range(1,round((r-l)*7)):
                x=l+(r-l)*j/round((r-l)*7)
                house.box(x-.023,x+.023,-5.46,-5.4,.69,1.48,'wood',linen,'du')
    for a in (-1.77,2.14):
        house.box(a,-.55 if a<0 else 6.31,-5.52,-5.46,-.55,.42,'board_batten','#726252','du')
    house.box(6.97,7.05,-3.56,.69,-.55,.44,'board_batten','#726252','du')
    flue(house,-.58,-.46,7.84,9.86)
    m.add(house,yaw=radians(2))
