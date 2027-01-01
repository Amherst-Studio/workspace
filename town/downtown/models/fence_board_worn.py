"""The same fence later in life: two boards missing, a newer one let in."""
from _parts import *
import fence_board as F
NAME = 'fence_board_worn'; KIND = 'prop'; SOLID = F.SOLID; SKIRT = .3
def lod0(m):
    F.lod0(m, 1.78, ('#8b8172', '#7a7265', '#b49a74', '#6f685d'), (4, 12), 11)
    # A replacement diagonal between the two rails, plated on the yard side.
    lower, upper = .3 + .085, 1.78 - .4
    front = [(-.92, .012, lower), (-.78, .012, lower), (.92, .012, upper), (.78, .012, upper)]
    back = [(x, .06, z) for x, _, z in front]
    m.poly(front, 'wood', '#968067')
    m.poly(back[::-1], 'wood', '#968067')
    for a, b in ((1, 2), (3, 0)):
        m.poly([front[b], front[a], back[a], back[b]], 'wood', '#796750')
    for x, z in ((-.85, lower), (.85, upper)):
        m.box(x - .022, x + .022, .06, .068, z - .026, z + .026, 'metal', STEEL, 'f')

def lod1(m): F.lod1(m, 1.78, '#80776a')
