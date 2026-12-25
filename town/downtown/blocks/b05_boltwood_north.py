"""Post office, church, funeral home and the passage to the plaza."""
from fill import *
def build(P):
    # the quiet side of the church: a bench between planters, bicycles at the corner
    P.put('planter_long', -376.4, 1406.3, 180, front=True); P.put('game/bench', -372.6, 1406.4, 180, front=True); P.put('planter_long', -369.2, 1406.3, 180, front=True); P.put('game/litter_bin', -365.6, 1406.2, 180, front=True); P.put('game/bike_rack', -361.6, 1406.4, 180, front=True)
    rest(P, (-409, 1345, -200, 1456))
