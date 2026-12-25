"""The same lot light with two heads, for the middle of a double row."""
from _parts import *
import lamp_lot as L
NAME = 'lamp_lot_twin'; KIND = 'prop'; SOLID = L.SOLID; SKIRT = .3
def lod0(m): L.lod0(m, (-1, 1))
def lod1(m): L.lod1(m, (-1, 1))
