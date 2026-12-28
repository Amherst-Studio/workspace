"""College lots at the south-west corner."""
from fill import *
def build(P):
    rest(P, (-533,1782,-389,1830))

def detail(P):
    # South Pleasant west verge. Face the walk and keep the meter line free.
    for model, x, y, width in (('game/bike_rack', -407.55, 1799.5, 2.2),
                               ('game/litter_bin', -407.7, 1821.5, 1.0)):
        if P.put(model, x, y, 270.2):
            P.rect('concrete', x, y, 270.2, width, 1.6, .003)

    # Seal the north and street sides of the existing grates, short of bay paint.
    for model, x, y, h, *_ in P.items:
        if model == 'drain' and -405.5 < x < -405 and 1782 < y < 1830:
            edge = [turn(x, y, h, u, v) for u, v in
                    ((-.25, .73), (.68, .73), (.68, -.08))]
            lip = [turn(x, y, h, u, v) for u, v in
                   ((.39, -.08), (.39, .39), (-.25, .39))]
            P.poly('asphalt_patch', edge + lip, .002)
            P.strip('joint', edge, .035, .0039)
