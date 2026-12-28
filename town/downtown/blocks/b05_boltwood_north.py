"""Post office, church, funeral home and the passage to the plaza."""
from fill import *
def build(P):
    # the quiet side of the church: a bench between planters, bicycles at the corner
    P.put('planter_long', -376.4, 1406.3, 180, front=True); P.put('game/bench', -372.6, 1406.4, 180, front=True); P.put('planter_long', -369.2, 1406.3, 180, front=True); P.put('game/litter_bin', -365.6, 1406.2, 180, front=True); P.put('game/bike_rack', -361.6, 1406.4, 180, front=True)
    rest(P, (-409, 1345, -200, 1456))

def detail(P):
    # Sealed trench and greasy cart tracks turning west from the pallet stack.
    P.patch(-379.2, 1434.8, -2, .86, 3.4, seal=False)
    for x, y in ((-376.04, 1434.65), (-375.46, 1435.23)):
        P.strip('stain_grease', [(x, 1433.85), (x, y - .45), (x - .14, y - .14),
                         (x - .45, y), (-378.45, y + .06)], .09, .004)
    P.strip('joint', [(-378.76, 1435.67), (-378.32, 1435.82),
                         (-378.08, 1435.75), (-377.42, 1436.06)], .035, .003)
