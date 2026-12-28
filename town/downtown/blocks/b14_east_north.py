"""Houses at the north-east corner."""
from fill import *
def build(P):
    rest(P, (-245,1280,-120,1345))

def detail(P):
    a = wall(P, 'toa-9860', 336)
    # Keep the gravel bed and a metre of working space clear.
    bed = Polygon([a.at(t, d) for t, d in
                   ((10.3, .22), (12.7, .22), (12.7, 2.84), (10.3, 2.84))])
    if a.B.protected or any(g.near(bed) for g in
                            (P.solid, P.zone, P.bayg)) or P.cuts([bed]):
        return
    if not P.put('hvac_pad', *a.at(11.5, 1.2), a.o, z=.045, scale=.8):
        return
    P.put('conduit_run', *a.at(11.0, .02), a.o, onwall=a.B.id)
    P.rect('gravel', *a.at(11.5, 1.53), a.o, 2.4, 2.62, .002)
    for t in (10.66, 11.22, 11.78, 12.34):
        P.rect('concrete_new', *a.at(t, 2.34), a.o, .52, .72, .005)
    P.keep(bed, 'HVAC service access')
