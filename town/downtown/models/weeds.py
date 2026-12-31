"""Dry autumn weeds 1.2 m along the foot of a wall, fence or kerb."""
from _parts import *
NAME = 'weeds'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .04
def lod0(m):
    R = random.Random(21)
    blades(m, R, -.6, .6, -.07, .07, 62, .3)
    blades(m, R, -.35, -.1, -.05, .05, 14, .62)
    # A single tapered seed head stands clear of the short blades.
    stem = (.19, -.08, -.018)
    tip = (.133, -.133, .355)
    neck = tuple(a + .80 * (b - a) for a, b in zip(stem, tip))
    shoulder = tuple(a + .91 * (b - a) for a, b in zip(stem, tip))
    m.tube(stem, neck, .004, .0025, n=3, color='#8f7848', caps=False)
    m.tube(neck, shoulder, .0025, .013, n=3, color='#b39a62', caps=False)
    m.tube(shoulder, tip, .013, 0, n=3, color='#ccb479', caps=False)

def lod1(m): R = random.Random(21); blades(m, R, -.55, .55, -.04, .04, 14, .36)
