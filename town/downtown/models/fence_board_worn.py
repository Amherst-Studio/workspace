"""The same fence later in life: two boards missing, a newer one let in."""
from _parts import *
import fence_board as F
NAME = 'fence_board_worn'; KIND = 'prop'; SOLID = F.SOLID; SKIRT = .3
def lod0(m): F.lod0(m, 1.78, ('#8b8172', '#7a7265', '#b49a74', '#6f685d'), (4, 12), 11)
def lod1(m): F.lod1(m, 1.78, '#80776a')
