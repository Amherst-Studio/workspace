"""Leach House (Leach Hall), UMass Amherst, toa-3551: the mirror image of Crabtree House (see cloud_umass_west_northeast_common).

MEASURED (2015 public laser scan): slate roof with ridges at 16.36 m, hipped at the north-east corner, gabled at the south and west
 ends, cross gable on the east side, chimney, flat low wing in the outer corner (roof 5.7 m); ground 2.4 m on the east, about
 -0.2 m on the other sides.
MEASURED (record): outline, terrace and steps on the east.
FOUND (umass.edu/living residence directory, Northeast area page: west end, inside of the L; Wikimedia Commons photograph of this hall: east
 and north sides): dark red brick, cream trim and cornice, sash windows with small panes, five rows where the ground is
 low, two brick courses, dark downpipes, chimney beside the railed wing with its windows, pediment with lunette, the door on the
 north face, the blue banner with the name LEACH by the north-east corner.
INFERRED: window spacing as measured on Crabtree; which windows of the inner faces are paired.
MADE UP: the entrance in the east pavilion and its steps (hidden in the pictures), the south end door, roof pipes.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_west_northeast_common import *

NAME='cloud_umass_west_leach';IDS=['toa-3551'];A=23.1;DZ=1.1;SEAT={'toa-3551':-.52}
# ground of the 2015 scan round this building, in its own frame (u, v, z)
S=[(9.7,-22.5,1.13),(9.7,-19.5,1.59),(9.7,-16.5,1.0),(9.7,-13.5,2.44),(9.7,-10.5,2.44),(9.7,-7.5,2.43),(9.7,-4.5,2.43),(9.7,-1.5,2.42),
 (15.3,1.8,.74),(15.3,4.8,.74),(15.3,7.8,.69),(15.3,10.8,.59),(9.6,12,.37),(9.6,15,.22),(6.6,17,.03),(3.6,17,-.18),(.6,17,-.19),
 (-2.4,17,-.32),(-5.4,17,-.36),(-8.4,17,-.36),(-11.4,17,-.43),(-14.4,17,-.34),(-16.7,17,-.3),(-18.5,15,-.29),(-18.5,12,-.29),(-18.5,9,-.27),
 (-18.5,6,-.14),(-16,1.8,.05),(-13,1.8,-.05),(-10,1.8,-.1),(-7,1.8,-.16),(-5.6,1,-.15),(-5.6,-4,-.22),(-5.6,-10,-.19),(-5.6,-16,-.23),
 (-5.6,-22,-.18),(-3.6,-24.5,-.22),(0,-24.5,-.2),(4,-24.5,-.2),(8,-24.5,-.14)]
G=ground_of([(u,.02-v,z-DZ) for u,v,z in S])

def draw(m,b,lod,pieces):
    d=Mesh();corner_hall(d,lod,G,1.58,sdoor=.45,pipe=7.5);place(d,m,True,DZ)
    banner(m,'LEACH',5.8,15.5,7.6,11.1,lod)
draw.angle=A
build=turned(draw)
