"""Houses east of the apartments."""
from fill import *
def build(P):
    rest(P, (-200,1345,-120,1583))

def detail(P):
    # Shared garden along the two-family house's west picket fence.
    P.put('planter_long', -179.98, 1428.5, 84.4)
    P.put('game/planter', -179.96, 1426.83, 72)
    P.put('milk_crates', -179.63, 1430.25, 95)
