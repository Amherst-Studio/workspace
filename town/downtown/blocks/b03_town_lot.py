"""The big town lot behind the theatre and the shops, with the church drive on its north side."""
from fill import *
def build(P):
    p = P.put; B, W = lot(P, -499, 1437, 'Town lot', 'public', clip=(-566, 1380, -449, 1476), blue=(-452, 1440), bins=1, trees=.7, fence='none', wear=.3, park=.72)
    rest(P, (-566, 1378, -411, 1475))

def detail(P):
    # White companions inside the blue dividers (MUTCD 3A.03 ¶06).
    # Keep the shared aisle clear. Offsets are model choices.
    for bay in P.bays:
        if (bay['block'], bay['lot'], bay['kind']) != (__name__, 'Town lot', 'accessible'):
            continue
        half = bay['length'] / 2
        for side in (-1, 1):
            u = side * (bay['width'] / 2 - .10)
            pts = [turn(bay['x'], bay['y'], bay['heading'], u, v)
                   for v in (.05 - half, half - .10)]
            P.strip('paint_white', pts, .09, wear=.3)
