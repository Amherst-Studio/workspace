"""The big town lot behind the theatre and the shops, with the church drive on its north side."""
from fill import *
def build(P):
    p = P.put; B, W = lot(P, -499, 1437, 'Town lot', 'public', clip=(-566, 1380, -449, 1476), blue=(-452, 1440), bins=1, trees=.7, fence='none', wear=.3, park=.72)
    rest(P, (-566, 1378, -411, 1475))
