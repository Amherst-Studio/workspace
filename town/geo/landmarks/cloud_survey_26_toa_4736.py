"""LOOKS UNPROVEN. 1940 L-plan residence, with later solar visible in 2025."""
import os
import sys

from shapely.geometry import box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_26_common import height, house
from old_campus_common import bx, face, turned, uv

NAME = 'cloud_survey_26_toa_4736'
IDS = ['toa-4736']
ANGLE = -29.35
SOLAR_SLOPE = (0,.36,4.09)
SECTIONS = (
    (box(-19.95,-7.17,8.18,1.68), (SOLAR_SLOPE,(0,-.275,2.99))),
    (box(.0,1.42,12.13,11.40), ((.13,0,2.67),(-.16,0,4.34))),
    (box(6.57,-7.72,14.9,2.22), ((0,.46,7.29),(0,-.48,4.53),(.62,0,.21))),
    (box(-1.66,-6.84,4.11,-3.99), ((0,.11,3.76),)),
)
GRADE = (.32,-.24,-.60,-.62,-.44,-.61,-.65,-.25,.06,-.48,-1.22,-1.15,-1.04,-.98,-.98,-.96,-.98,-.18)
OPENINGS = {
    0: ((3.1,1.18,.67,1.83,'window'),(7.0,1.06,.57,1.74,'window')),
    2: ((2.1,1.27,.23,1.53,'window'),(4.8,1.12,.23,1.53,'window')),
    4: ((2.55,1.0,-.37,1.73,'entry'),),
    8: ((2.15,1.02,.72,2.00,'window'),(4.95,1.02,.72,2.00,'window')),
    9: ((2.6,1.30,.49,1.78,'window'),(6.25,1.18,.49,1.78,'window')),
    11: ((3.9,1.48,-.89,1.21,'entry'),(7.8,1.26,.0,1.28,'window')),
    12: ((1.95,.94,-.22,1.18,'window'),(5.82,.94,-.22,1.18,'window'),
         (9.60,.94,-.22,1.18,'window')),
    16: ((2.06,1.01,-.18,1.22,'window'),(4.71,1.01,-.18,1.22,'window'),
         (8.2,1.08,-.72,1.38,'entry'),(12.22,1.01,-.18,1.22,'window'),
         (15.47,1.01,-.18,1.22,'window'),(18.62,1.01,-.18,1.22,'window')),
    17: ((2.4,1.12,-.01,1.19,'window'),(5.4,1.12,-.01,1.19,'window')),
}


def panels(m, lod, x0, x1, y0, y1, count):
    """Two distinct arrays on the low, south-facing slope."""
    span = (x1-x0)/count
    rises = ((y0,y1),) if lod else ((y0,(y0+y1)/2),((y0+y1)/2,y1))
    for i in range(1 if lod else count):
        start, end = (x0,x1) if lod else (x0+i*span+.028,x0+(i+1)*span-.028)
        for lo, hi in rises:
            coords = [(start,lo+.015),(end,lo+.015),(end,hi-.015),(start,hi-.015)]
            m.poly([(*xy,height(SOLAR_SLOPE,xy)+.075) for xy in coords], 'paint', '#303a45')


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    house(m, ring, SECTIONS, GRADE, OPENINGS,
          ('#f4dfa8','#fff8e6','#8e8c85'), lod, eaves=.32,
          fronts={12: ('open', '#3d534a'), 16: ('open', '#3d534a')})
    if not lod:
        def entry_hood(f, length):
            deck = [(7.47,-.65,1.48),(8.93,-.65,1.48),
                    (8.93,0,1.73),(7.47,0,1.73)]
            f.poly(deck, 'roof_asphalt', '#77736b')
            f.poly([(7.47,-.65,1.40),(8.93,-.65,1.40),
                    deck[1],deck[0]], 'wood', '#fff8e6')
            f.poly([(x,y,z-.08) for x,y,z in reversed(deck)], 'wood', '#fff8e6')
            for x in (7.64,8.76):
                bx(f,x-.035,x+.035,0,.37,1.32,1.43,'#fff8e6','wood')
        face(m, ring[16], ring[17], entry_hood)
    panels(m,lod,-18.72,-9.13,-6.38,-2.28,9)
    panels(m,lod,-8.02,-2.22,-4.65,-2.26,5)


draw.angle = ANGLE
build = turned(draw)
