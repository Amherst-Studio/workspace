"""Dry autumn weeds 1.2 m along the foot of a wall, fence or kerb."""
from _parts import *
NAME = 'weeds'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .04
def lod0(m): R = random.Random(21); blades(m, R, -.6, .6, -.07, .07, 62, .3); blades(m, R, -.35, -.1, -.05, .05, 14, .62)
def lod1(m): R = random.Random(21); blades(m, R, -.55, .55, -.04, .04, 14, .36)
