"""Bank, meeting hall and the lots behind them, south of Amity Street."""
from fill import *
def build(P):
    p = P.put; P.area('Bank yard', 'service yard')
    A = wall(P, 'toa-9503', 225); A.put('hvac_pad', 5); A.put('bollard_pipe', 7.2); A.put('bollard_pipe', 2.6); A.put('game/planter', 13); A.put('game/bench', 16); A.put('game/planter', 19)
    # the pocket behind the offices
    P.area('Office pocket', 'service yard'); P.keep([(-441.4, 1613.4), (-437.2, 1613.4), (-437.2, 1621.6), (-434.0, 1632.4), (-434, 1644), (-439, 1644), (-440.8, 1632)], 'the way into the pocket'); p('corral_board', -434.6, 1654.0, 0); p('dumpster', -434.6, 1654.1, 0, accent='#29463a', tight=-.05); P.blot('stain_rust', -434.6, 1650.9, 1.0, .5); p('condensers', -429.6, 1636.0, 270); p('condensers', -429.75, 1640.4, 270); p('bollard_pipe', -430.6, 1633.9, 0); p('bollard_pipe', -430.6, 1642.6, 0); p('smoke_corner', -429.7, 1646.4, 270); p('salt_bin', -439.2, 1655.0, 0); p('pallets_lean', -439.6, 1645.4, 90)
    p('drain', -433.0, 1645, 0, clear=False); P.blot('puddle', -433.4, 1645.9, 1.1, .6, h=.0055); P.crack([(-441, 1620), (-437, 1631), (-433.4, 1640), (-435, 1650)], .05); P.patch(-434.6, 1629.4, 4, 2.4, 4.2)
    lot(P, -437, 1610, 'Bank lot', 'customers', clip=(-450, 1586, -411, 1631), blue=(-425, 1612), bins=0, fence='none')
    rest(P, (-533, 1583, -463.6, 1669)); rest(P, (-463.6, 1583, -411, 1654.8))

def detail(P):
    A = wall(P, 'toa-9503', 225)
    # Face the lot with a keep-clear stencil between the HVAC bollard lines.
    yellow = 'paint_yellow'
    P.strip(yellow, [A.at(t, d) for t, d in ((2.6, 2.9), (2.6, 4.2),
                                            (7.2, 4.2), (7.2, 2.9))], .10, wear=.22)
    P.words('KEEP CLEAR', *A.at(4.9, 3.55), (A.o + 180) % 360,
            size=.36, mat=yellow, wear=.22)
