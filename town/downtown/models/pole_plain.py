"""Wooden pole 11 m without a transformer: carries the line on, or drops service to a building."""
from _parts import *
import pole_utility as U
NAME = 'pole_plain'; KIND = 'prop'; SOLID = U.SOLID; SKIRT = .3; WIRES = U.WIRES
def lod0(m): U.lod0(m, 0)
def lod1(m): U.lod1(m, 0)
