"""Chain-link panel 2.4 m wide, 1.05 m high."""
from _parts import *
import fence_link as F
NAME = 'fence_link_low'; KIND = 'prop'; SOLID = F.SOLID; SKIRT = .3
def lod0(m): F.lod0(m, 1.05, '#8f9493', .15)
def lod1(m): F.lod1(m, 1.05, '#8f9493')
