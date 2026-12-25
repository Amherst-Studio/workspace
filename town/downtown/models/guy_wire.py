"""Anchor wire of a utility pole: yellow guard on the last 2.4 m, runs up and back to a pole 3.4 m behind."""
from _parts import *
NAME = 'guy_wire'; KIND = 'prop'; SOLID = [(-.08, .08, -.1, .5)]; SKIRT = .1
def lod0(m): rod(m, (0, 0, -.1), (0, 3.3, 8.2), .007, STEEL, 4); rod(m, (0, .02, 0), (0, .9, 2.2), .03, YELLOW, 7, 'paint', True)
def lod1(m): beam(m, (0, .02, 0), (0, .9, 2.2), .055, .055, 'paint', YELLOW, False); beam(m, (0, .9, 2.2), (0, 3.3, 8.2), .015, .015, 'metal', STEEL, False)
