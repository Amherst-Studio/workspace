"""The common: the lot at its north end, the two cross streets' parking and the paths."""
from fill import *
def build(P):
    p = P.put; lot(P, -350, 1612, 'Common lot', 'public', clip=(-388, 1596, -331, 1627), blue=(-384, 1613), bins=0, trees=.8, fence='none', wear=.25, park=.8)
    lot(P, -362, 1680, 'Common, south of the green', 'public', clip=(-388, 1674, -331, 1686), bins=0, fence='none', trees=.3, lamps=False, sign=False); lot(P, -362, 1698, 'Common, across the street', 'public', clip=(-388, 1692, -331, 1706), bins=0, fence='none', trees=.3, sign=False)
    n = len(P.lost); R = P.R                                                 # old maples and benches on the green, clear of the paths
    at = []
    for _ in range(260):
        x, y = R.uniform(-386, -334), R.choice((R.uniform(1629, 1672), R.uniform(1708, 1826)))
        if all(int(kind(x + a, y + b)) == OPEN for a in (-2, 0, 2) for b in (-2, 0, 2)) and all(math.dist((x, y), q) > 10.5 for q in at) and p('young_tree', x, y, R.uniform(0, 360), scale=R.uniform(1.0, 1.25), tree=True): at.append((x, y))
    p('kiosk', -350.8, 1629.8, 200) or p('kiosk', -353.6, 1630.6, 200); p('picnic_table', -364.4, 1662, 30); p('picnic_table', -346, 1648, 80); del P.lost[n:]
    rest(P, (-389, 1590, -331, 1830))

def detail(P):
    # Southwest diagonal, facing across the path toward the green.
    seat = (-370.8, 1810, 55)
    if P.put('game/bench', *seat):
        P.put('game/litter_bin', *turn(*seat, -2.2, 0), seat[2])
