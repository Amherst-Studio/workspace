"""Johnson House (Johnson Hall), UMass Amherst, toa-3564: the twin of Thatcher House, on a slope.

MEASURED (2015 public laser scan): slate gambrel roof, chimneys in pairs on the gable ends, cross roofs of the pavilions; ground
 about 1.8 m on the south-east, falling to -2 m at the north-west end.
MEASURED (record): outline, steps in the middle of the south-west side.
FOUND (umass.edu/living residence directory, Northeast area page, photograph of the south-east end and south-west side): the same
 design as Thatcher; the end with three bays, a dark double door with a light above it, two round windows, half-oval louvre,
 parapet between the chimneys; a porch with arched hood in the middle of the south-west side; basement windows.
INFERRED (the design of Thatcher): pavilions, the porch's make-up, dormers, cornice, strips and courses.
MADE UP: the north-east side door, the north-west end, lamps.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_west_thatcher import *

NAME='cloud_umass_west_johnson';IDS=['toa-3564'];A=-40.6;DZ=1.55;SEAT={'toa-3564':.53}
# ground of the 2015 scan round this building, in its own frame (u along the bar to the south-east, v across, z)
S=[(-28.3,6,-2.11),(-28.3,0,-1.43),(-28.3,-6,-1.99),(-26.3,-8.3,-1.79),(-23.3,-8.3,-1.53),(-20.3,-8.3,-1.22),(-17.3,-8.3,-.96),
 (-14.3,-8.3,-.8),(-11.3,-8.3,-.6),(-8.3,-8.3,-.48),(-5.3,-8.3,-.36),(-2.3,-8.3,-.27),(3.7,-8.3,.72),(9.7,-8.3,.94),(15.7,-8.3,1.22),
 (21.7,-8.3,1.49),(24.7,-8.3,1.61),(28.4,-6,1.83),(28.4,0,1.77),(28.4,6,1.88),(26.4,8.4,2.01),(20.4,8.4,1.79),(14.4,8.4,1.79),(8.4,8.4,1.78),
 (2.4,8.4,1.71),(-3.6,8.4,-.36),(-9.6,8.4,-.47),(-15.6,8.4,-1.06),(-21.6,8.4,-1.4),(-24.6,8.4,-1.59)]
G=ground_of([(v,-u,z-DZ) for u,v,z in S])                       # in Thatcher's frame

def draw(m,b,lod,pieces):
    d=Mesh();zm=G(-HW,0)+.1
    bar_hall(d,lod,G,(),(),[(0,max(zm,.7),True)],[(-9.6,G(HW,-9.6)+.3,False)],{-1:(False,None),1:(False,None)});place_turned(d,m,DZ)
draw.angle=A
build=turned(draw)
