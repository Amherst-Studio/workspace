"""Crabtree House (Crabtree Hall), UMass Amherst, toa-3529: an L-shaped brick residence hall of the Northeast area.

MEASURED (2015 public laser scan): slate roof, both ridges at 15.34 m, eaves about 12 m, the two bars 12.1 m wide, hipped at the
 outer corner, gabled at the north end and the west end; cross gable on the east side (ridge 15.0 m); brick chimney on the east side
 (16.65 m); flat low wing in the outer corner (roof 4.67 m); ground 1.4 m on the east, -1.35 m on the west, falling on the south.
MEASURED (record): outline, terrace and steps on the east.
FOUND (umass.edu/living residence directory, Northeast area page, photograph of the south and east sides, camera fitted to the scan):
 dark red brick, cream wood trim and cornice, double-hung windows of twelve small panes each, spacing and heights of the windows on
 the south and east faces, the south door with transom and lamp, a raised brick course above the ground floor and one below its
 sills, grey-blue downpipes, lunette in the pediment, roof vent box, railed terrace on the low wing with its tall windows, bicycle
 hoops, black rails at the north-east.
INFERRED (from the directory photograph of the mirror-image Leach House): the gable end, the two faces inside the L (rows, door
 beside the corner, paired windows, screened openings, railing along the walk).
MADE UP: the entrance in the east pavilion (cream surround, double doors, lamps, card reader) and the steps to it, the north end,
 pipes on the roof, the colour of doors on unseen sides.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_west_northeast_common import *

NAME='cloud_umass_west_crabtree';IDS=['toa-3529'];A=23.16
G=ground_of([(-16.4,-17,.13),(-13.4,-17,.31),(-10.4,-17,.54),(-7.4,-17,.78),(-4.4,-17,.95),(-1.4,-17,1.18),(1.6,-17,1.4),(5,-17,1.43),
 (9.5,-17,1.4),(9.5,-13,1.5),(15.2,-10,1.37),(15.2,-5,1.3),(15.2,-1,1.1),(9.6,2,1.4),(9.6,6,1.4),(9.6,10,1.4),(9.6,14,1.4),(9.6,17,1.36),
 (12.5,12,1.45),(9.6,21.5,-.07),(9.6,23,-.3),(8,24.5,-.8),(5,24.5,-1.17),(2,24.5,-1.25),(-4,24.5,-1.37),(-5.5,22,-1.44),(-5.5,17,-1.36),
 (-5.5,11,-1.33),(-5.5,5,-1.3),(-5.5,-1,-1.27),(-7,-1.8,-1.26),(-10,-1.8,-1.34),(-13,-1.8,-1.47),(-16,-1.8,-1.57),(-18.4,-4,-1.0),
 (-18.4,-8,-1.42),(-18.4,-12,-1.41),(-18.4,-15,-1.38)])

def draw(m,b,lod,pieces):
    d=Mesh();corner_hall(d,lod,G,1.62);place(d,m,False,0)
draw.angle=A
build=turned(draw)
