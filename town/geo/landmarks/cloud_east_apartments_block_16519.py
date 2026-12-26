"""Echo Hill townhouses, one row of six (toa-16519), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 7.75 m over the door grade, pitch .41; six houses about 6.2 m wide; the left pair set .43 m
 to the entrance side, the middle pair .1 m to the yard, the right pair .15 m to the entrance side; brick fire walls over the roof
 between the pairs; deck walls to 2.45 m; something flat at 3 m over one deck (taken as an awning); grade .2 m in front, 2 m lower
 behind. FOUND (listing photos of the complex): see the family file. INFERRED: the decks stand over two-car carports.
MADE UP: yard-side openings, end walls, roof pipes, awning cloth, door colours, brick tone of each house.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *
from cloud_east_apartments_block_16565 import firewalls, awning

NAME = 'cloud_east_apartments_block_16519'; IDS = ['toa-16519']
SEAT = {'toa-16519': .55}
GROUND = {0: [-1.13, -1.22, -1.23, -1.24, -1.35], 1: [-1.35, -1.33], 2: [-1.33, -1.13, -.78], 3: [-.78, .61, .90, .96],
          4: [.96, .87, .68], 5: [.68, .66], 6: [.66, .75, .62, .72, .51], 7: [.51, .28, -.31, -1.13]}
ROW = dict(angle=154.5, cuts=[-18.51, -12.24, -6.13, .05, 6.25, 12.34, 18.5],
    step=[(-.43, 0), (-.43, 0), (.1, 0), (.1, 0), (-.15, 0), (-.15, 0)],
    front=-8.45, back=2.55, ridge=(7.75, -3.0), pitch=.41, yard=8.4, deck=.5, screen=2.4,
    seat=SEAT['toa-16519'], ground=GROUND,
    brick=[BRICK, BRICK, '#834b3b', '#834b3b', '#73402f', '#73402f'],
    door=[WHITE, WHITE, '#6b3a35', WHITE, WHITE, '#3f4f43'], first=1, pier=.9, style=3,
    vents=[(-16.8, -4.6), (-7.9, -.9), (-4.6, -4.4), (3.2, -.6), (7.9, -4.7), (14.6, -.8)], stack=[],
    ends=([(-5.4, 3.6, .9, 1.3), (-5.4, 1.0, 1.1, 1.2), (.1, -1.45, 1.1, .9)], [(-.8, 3.7, .9, 1.2), (-5.6, -.0, .7, .9)]))

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
    firewalls(m, ROW, lod, {1: .4, 3: .45, 5: .28})
    awning(m, ROW, 1, -11.3, -6.8, 4.1, '#8a6f52')
