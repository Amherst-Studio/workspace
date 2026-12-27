"""LOOKS UNPROVEN. 1994 residence with two intersecting roof orientations."""
import math
import os
import sys

from shapely.affinity import rotate
from shapely.geometry import box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_26_common import house
from old_campus_common import bx, face, q, turned, uv

NAME = 'cloud_survey_26_toa_4611'
IDS = ['toa-4611']
ANGLE = -22.8


def across(bounds, planes):
    """Rotate the two northwestern roof masses to the diagonal-wing frame."""
    angle = 39.56
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return (rotate(box(*bounds), angle, origin=(0,0)),
            tuple((a*c-b*s,a*s+b*c,z) for a,b,z in planes))


SECTIONS = (
    across((-15.72,3.04,-7.78,10.57),
           ((0,.76,.95),(0,-.76,11.45))),
    across((-9.38,1.70,2.52,10.66),
           ((.92,0,12.02),(-.89,0,5.51))),
    (box(-9.18,-5.99,5.0,3.39), ((0,1.21,8.82),(0,-1.08,8.27),(.78,0,12.15),(0,-2.42,11.42))),
    (box(-9.18,3.36,5.04,4.87), ((0,-.11,3.63),)),
    (box(2.70,-6.48,11.20,6.48), ((.52,0,6.25),(-1.08,0,15.24),(0,1.10,14.54),(0,-2.4,21.45))),
    (box(3.02,4.76,7.81,7.20), ((0,-.20,5.08),)),
    (box(7.73,-2.30,15.35,4.9), ((0,.90,7.72),(0,-.67,9.17),(-.39,0,14.42))),
    (box(10.22,-5.73,15.24,-2.15), ((0,.18,4.17),(0,-.92,1.99))),
    (box(14.92,-2.01,16.86,3.61), ((0,-.13,6.65),(-.75,0,18.45))),
    (box(-7.08,-6.55,10.8,-2.26), ((0,.11,4.26),)),
)
GRADES = (-.08,-.07,-.14,-.15,-.14,-.11,-.05,-.02,-.03,-.03,-.02,
          -.02,0.,-.02,-.14,-.20,-.15,-.12,-.10,-.02,.0,-.13)
OPENINGS = {
    0: ((2.05,1.2,.77,1.97,'window'),),
    3: ((2.55,1.23,.84,2.06,'window'),),
    6: ((1.9,1.36,.83,2.03,'window'),),
    8: ((1.7,1.11,.82,2.02,'window'),),
    10: ((2.0,1.52,.21,2.31,'entry'),),
    12: ((1.85,1.02,.72,2.12,'window'),),
    13: ((1.38,.96,.78,2.18,'window'),(3.78,.96,.78,2.18,'window'),
         (3.36,1.13,3.11,4.43,'window')),
    14: ((1.57,1.02,.79,2.19,'window'),(3.79,1.02,.79,2.19,'window'),
         (6.4,1.11,.18,2.28,'entry'),
         (10.25,2.55,-.10,2.07,'garage'),(13.41,2.55,-.10,2.07,'garage')),
    15: ((3.4,1.2,.81,2.03,'window'),),
    16: ((2.6,1.19,.83,2.04,'window'),),
    20: ((2.4,1.12,.83,2.05,'window'),(5.51,1.98,.12,2.23,'entry'),
         (8.8,1.35,.83,2.05,'window'),(12.0,1.12,.83,2.05,'window')),
}


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    house(m, ring, SECTIONS, GRADES, OPENINGS,
          ('#f1e8d5','#fffaf0','#91867a'), lod, eaves=.32,
          fronts={13: ('open', '#60506a'), 14: ('open', '#60506a')})

    def gable_sash(f, length):
        for x in (3.55, 7.35):
            a, b, low, high = x-.49, x+.49, 3.85, 5.23
            q(f, a, b, low, high, .023, '#435057', 'glass')
            if lod:
                continue
            trim = '#fffaf0'
            for left, right in ((a-.085,a+.065),(b-.065,b+.085)):
                bx(f, left, right, 0, .071, low-.05, high+.08, trim, 'wood')
            bx(f, a+.065, b-.065, 0, .071, high-.06, high+.08, trim, 'wood')
            bx(f, a+.065, b-.065, 0, .058, low-.06, low+.065, trim, 'wood')
            bx(f, a+.065, b-.065, .021, .056, 4.52, 4.58, trim, 'wood')
    face(m, ring[14], ring[15], gable_sash)

    if not lod:
        def canopy(f, length):
            outline = [(5.59,-.76,2.44),(7.21,-.76,2.44),
                       (7.21,0,2.72),(5.59,0,2.72)]
            f.poly(outline, 'roof_asphalt', '#91867a')
            lower = [(x,y,z-.11) for x,y,z in outline]
            f.poly(lower[::-1], 'wood', '#fffaf0')
            for index in range(3):
                f.poly([lower[index],lower[index+1],outline[index+1],outline[index]],
                       'wood', '#fffaf0')
            for x in (5.77,7.02):
                bx(f,x-.04,x+.04,0,.34,2.21,2.40,'#fffaf0','wood')
        face(m, ring[14], ring[15], canopy)


draw.angle = ANGLE
build = turned(draw)
