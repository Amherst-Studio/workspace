"""Echo Hill townhouses, one row of six (toa-16620), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 7.62 m over the door grade, pitch .41; six houses about 6.1 m wide; the left pair set .25 m to
 the entrance side and the middle pair .25 m to the yard; brick fire walls about .45 m over the roof between the pairs; deck walls
 to 2.3 m; grade at the doors level, 2.1 m lower behind. Trees hang over both ends of the row and are not modelled.
FOUND (listing photos of the complex): see the family file. INFERRED: the decks stand over two-car carports.
MADE UP: yard-side openings, end walls, roof pipes, door colours, brick tone of each house.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *
from cloud_east_apartments_block_16565 import firewalls

NAME = 'cloud_east_apartments_block_16620'; IDS = ['toa-16620']
SEAT = {'toa-16620': 1.3}
GROUND = {0: [1.26, 1.17, .59, -1.35], 1: [-1.35, -1.17, -1.06, -.95, -.87, -.78, -.67, -.55], 2: [-.55, .51, 1.40, 1.47],
          3: [1.47, 1.38, 1.35], 4: [1.35, 1.33], 5: [1.33, 1.25, 1.30, 1.29, 1.26]}
ROW = dict(angle=73.4, cuts=[-18.3, -12.25, -6.15, -.15, 6.03, 12.12, 18.34],
    step=[(-.25, 0), (-.25, 0), (.25, 0), (.25, 0), (0, 0), (0, 0)],
    front=-8.45, back=2.62, ridge=(7.62, -2.85), pitch=.41, yard=8.4, deck=.4, screen=2.25, floor=-.12,       # floor: the low eaves here need the windows a bit lower
    seat=SEAT['toa-16620'], ground=GROUND,
    brick=['#7a4234', '#7a4234', '#824838', '#824838', '#72402f', '#72402f'],
    door=[WHITE, '#d9dcd9', '#4a5563', WHITE, '#6b3a35', WHITE], first=0, pier=.85, style=4,
    vents=[(-13.7, -.7), (-9.0, -4.5), (-2.2, -.9), (4.1, -4.3), (10.1, -.5), (14.8, -4.6)], stack=[],
    ends=([(-5.9, 3.6, .9, 1.3), (-.4, 3.6, .9, 1.3), (-.4, -1.5, 1.1, .9)], [(-5.0, 3.5, 1.1, 1.3), (-5.0, 1.0, .9, 1.2)]))

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
    firewalls(m, ROW, lod, {1: .42, 3: .45, 5: .45})
