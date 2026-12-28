"""The deep yard behind South Pleasant Street with its two alleys."""
from fill import *
def build(P):
    p = P.put; P.area('Hotel alley', 'alley')
    # alley between the tall block and the school: bins and kitchens on the north side, bicycles and a stair on the south
    for x, y, h, k, b in ((-437.2, 1707.9, 180, 'service', 'toa-9349'), (-427.0, 1708.1, 180, 'kitchen', 'toa-9349'), (-444.0, 1713.9, 0, 'stair', 'toa-9301')): P.door(x, y, h, k, b=b)
    p('dumpster_open', -433.4, 1709.95, 180, accent='#6a3b2f', turn_=2); p('grease_drum', -430.7, 1709.45, 180); p('bread_trays', -429.3, 1709.45, 180, turn_=8); p('milk_crates', -425.0, 1709.35, 180); p('trash_bags', -422.6, 1709.85, 180); P.blot('stain_grease', -430.4, 1711.0, 1.1, .5, 90); P.blot('stain_grease', -426.8, 1710.4, .8, .6); P.blot('stain_rust', -433.4, 1711.5, 1.0, .5, 90)
    p('meter_rack', -439.6, 1709.1, 180) or p('meter_rack', -440.4, 1709.1, 180); p('game/bike_rack', -441.4, 1712.55, 0) or p('game/bike_rack', -441.0, 1712.4, 0); p('bike_wreck', -438.9, 1712.55, 0); p('game/wheeled_bin', -447.4, 1712.45, 0, turn_=4); p('game/wheeled_bin', -446.6, 1712.45, 0, turn_=4); None
    P.words('NO PARKING', -418.6, 1711.0, 270, .5, 'paint_yellow', .55); P.crack([(-448, 1711), (-440, 1710.4), (-431, 1711.6), (-420, 1710.6), (-414, 1711)], .05); P.patch(-436.6, 1711.3, 90, 1.6, 5.4); p('drain', -428.4, 1711.3, 0, clear=False); P.blot('puddle', -427.6, 1711.4, 1.4, .5, 90, h=.0055); p('sign_oneway', -415.6, 1712.4, 90, front=True)
    # narrow passage on the north side of the same block: nothing but the ground, there is no room for more
    P.area('Narrow passage', 'alley'); P.crack([(-430, 1682.6), (-423, 1683.3), (-414, 1682.7)], .04); P.blot('puddle', -424.6, 1682.8, 1.0, .5, 90, h=.0055); P.patch(-418.6, 1682.9, 90, 1.2, 3.4); p('drain', -427.4, 1683.0, 0, clear=False); P.words('EXIT ONLY', -413.8, 1683.0, 90, .36, wear=.5)
    # courtyard of the little shop
    P.area('Shop court', 'service yard'); P.door(-435.2, 1686.6, 270, b='toa-9349'); p('condensers', -432.3, 1676.4, 270); p('corral_block', -437.6, 1674.6, 270); p('dumpster', -437.5, 1674.5, 270, accent='#2f5a43', tight=-.05); P.blot('stain_rust', -440.6, 1674.5, 1.0, .5); p('grease_bin', -431.95, 1679.0, 270); p('pallets', -438.4, 1669.8, 100) or p('pallets', -438.2, 1665.6, 100)
    p('hvac_pad', -437.8, 1665.3, 180); p('bollard_pipe', -439.7, 1666.3, 0); p('oddments', -445.6, 1667.6, 180); p('smoke_corner', -448.8, 1667.6, 180)
    a = P.pole(-462.6, 1664.0, 90); b = P.pole(-462.9, 1694.0, 90, 'pole_plain'); c = P.pole(-463.4, 1734.6, 90); d = P.pole(-449.6, 1711.0, 0, 'pole_plain') or P.pole(-450.4, 1710.6, 0, 'pole_plain'); P.span(a, b); P.span(b, c, 1.0); P.span(b, d, .4)
    P.row(-462.4, 1730, -462.4, 1661, lot='South yard', w=2.75, special={**{i: 'permit' for i in range(25)}, 9: 'none', 17: 'none'}, wear=.45, park=.7, stops={2, 3, 7, 11, 12, 15}); P.symbol('arrow', -453.4, 1702, 0, 1.1, wear=.5); P.symbol('arrow', -454.4, 1690, 0, 1.1, wear=.5); [P.keep([(-457.2, a), (-451.2, a), (-451.2, b), (-457.2, b)], 'an aisle') for a, b in ((1661, 1734),)]
    P.curbside(-446.0, 1736.0, -420.4, 1736.0, 4, w=2.1, lot='South yard', park=.6); P.hatch([(-462.4, 1737), (-455.6, 1737), (-455.6, 1733.4), (-462.4, 1733.4)]); p('sign_tow', -414.0, 1738.0, 0); P.symbol('arrow', -430, 1731.6, 270, 1.1, wear=.5); P.line('fence_board', -463.2, 1738.4, -414.6, 1738.4, side=180, swap={4: 'fence_board_worn', 11: 'fence_board_worn'}); P.line('fence_link', -463.5, 1737.6, -463.5, 1716.8, side=180); p('lamp_lot', -463.4, 1700.2, 90); p('lamp_lot', -463.4, 1675.2, 90); mark(*paved_part(-452, 1722, (-466, 1655, -411, 1740)))
    rest(P, (-533, 1669, -411, 1782))

def detail(P):
    # Hotel alley: chipped service apron, saw cut and broken wheel tracks.
    P.poly('asphalt_patch', [(-445.5, 1711.95), (-441.9, 1711.95), (-441.6, 1711.7),
                        (-441.6, 1710), (-445.5, 1710)], .0014)
    P.strip('joint', [(-443.6, 1710), (-443.6, 1711.95)], .025, .005)
    for y, start, end in ((1710.27, -445.3, -442.5), (1711.72, -444.9, -441.95)):
        P.strip('stain_oil', [(start, y), (-443.85, y)], .16, .004)
        P.strip('stain_oil', [(-443.5, y), (end, y - .06)], .12, .004)
    # Repair collar under the existing grate and puddle, rust on the uphill lip.
    P.rect('granite', -428.4, 1711.3, 0, 1.12, 1.12, .0025)
    P.strip('stain_rust', [(-428.81, 1711.6), (-428.85, 1711.25),
                           (-428.8, 1710.9), (-428.55, 1710.88)], .075, .0048)
    P.strip('joint', [(-428.96, 1711.48), (-429.3, 1711.64),
                         (-429.65, 1711.59), (-430.1, 1711.92)], .035, .0045)
