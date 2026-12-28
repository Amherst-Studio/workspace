"""West of North Pleasant Street: the lane behind the offices, the cross alley between the office block and the shops, and the school-house court."""
from fill import *
def build(P):
    p = P.put
    # the cross alley, five and a half metres wall to wall: things stand on one side at a time so that a van gets through
    P.area('Cross alley', 'alley'); N, S = wall(P, 'toa-9643', 180), wall(P, 'toa-9611', 0)
    for x, y, h, k, b in ((-446.4, 1515.15, 180, 'service', 'toa-9643'), (-428.6, 1514.85, 180, 'stair', 'toa-9643'), (-441.8, 1521.2, 0, 'kitchen', 'toa-9611'), (-433.6, 1521.1, 0, 'service', 'toa-9611')): P.door(x, y, h, k, b=b)
    p('grease_bin', -439.6, 1519.55, 0, turn_=2); p('grease_drum', -437.9, 1519.6, 0, turn_=3); p('milk_crates', -436.5, 1519.75, 0, turn_=7); p('mop_bucket', -435.6, 1519.65, 20); P.blot('stain_grease', -439.4, 1518.3, 1.2, .5, 90); P.blot('stain_grease', -441.6, 1518.9, .7, .6)
    p('meter_rack', -424.8, 1516.05, 180); p('bollard_pipe', -426.2, 1516.35, 0); p('bollard_pipe', -423.4, 1516.35, 0)
    p('trash_bags', -431.2, 1519.6, 0, turn_=8); p('kegs', -429.3, 1519.6, 0); p('chairs_stacked', -427.8, 1519.75, 0); p('smoke_corner', -444.2, 1516.6, 180); p('gas_rack', -448.0, 1516.56, 180); p('cardboard', -447.6, 1519.75, 0)
    p('drain', -434.4, 1517.5, 0, clear=False); P.blot('puddle', -433.4, 1517.6, 1.3, .5, 90, h=.0055); P.blot('puddle', -443.6, 1518.0, .7, .5, 90, h=.0055); P.patch(-437.4, 1517.6, 90, 1.3, 6.2); P.patch(-449.2, 1518.3, 90, 2.2, 2.6, 'asphalt_new'); P.crack([(-453, 1517.6), (-446, 1518.2), (-439, 1517.2), (-430, 1517.9), (-421, 1517.0)], .05); P.crack([(-430, 1517.9), (-428.6, 1516.0)], .035)
    P.words('NO PARKING', -421.9, 1517.1, 270, .42, 'paint_yellow', .5); p('sign_deliveries', -419.3, 1520.0, 90, front=True) or p('sign_deliveries', -418.6, 1519.6, 90, front=True); p('weeds_tall', -452.4, 1516.3, 170)
    # the lane along the town building
    P.area('Town lane', 'alley'); P.curbside(-454.4, 1556.2, -454.4, 1543.4, 2, w=2.1, lot='lane', park=.8); p('sign_permit', -452.9, 1549.8, 270); p('sign_tow', -452.6, 1559.4, 180)
    p('dumpster_small', -454.4, 1526.3, 270, accent='#35507a'); P.blot('stain_rust', -454.6, 1526.4, 1.0, .5); p('transformer_pad', -453.4, 1534.8, 270); p('bollard_pipe', -454.9, 1533.6, 0); p('bollard_pipe', -454.9, 1536.0, 0); p('pedestal', -453.4, 1538.3, 270)
    W = wall(P, 'toa-9631', 90); W.put('hvac_pad', W.L * .3); W.put('salt_bin', W.L * .62); W.put('game/wheeled_bin', W.L * .8); W.put('game/wheeled_bin', W.L * .8 + 1.1)
    p('game/bike_rack', -449.6, 1540.4, 270); p('bicycle', -449.0, 1540.4, 88, accent='#2f6f8f', tight=0); p('smoke_corner', -448.8, 1544.6, 270); p('game/bench', -450.0, 1553.0, 270); p('condensers', -449.6, 1532.6, 270)
    a = P.pole(-455.8, 1509.0, 90); b = P.pole(-454.7, 1530.6, 90, 'pole_plain'); c = P.pole(-452.7, 1558.6, 90); P.span(a, b); P.span(b, c); p('guy_wire', -455.8, 1505.6, 0); P.symbol('arrow', -458.0, 1552, 180, 1.1); P.symbol('arrow', -458.6, 1541, 180, 1.1, wear=.55)
    P.crack([(-460, 1505), (-458.4, 1516), (-459.2, 1527), (-457.6, 1540), (-458, 1556)], .06); P.patch(-458.6, 1522.0, 2, 1.8, 7.5); p('drain', -459.6, 1535.4, 0, clear=False); p('manhole', -457.8, 1548.0, 0, clear=False); P.blot('puddle', -459.4, 1534.6, 1.1, .6, h=.0055)
    lot(P, -436, 1488, 'School-house court', 'staff', clip=(-458, 1462, -412, 1498), blue=(-440, 1484), bins=0)
    rest(P, (-510, 1470, -411, 1566))

def detail(P):
    # Cable pull box and worn paint at the cross-alley meter rack.
    if P.put('handhole', -425.1, 1516.76, 180):
        P.patch(-425.1, 1516.76, 180, 1.12, .82, seal=False)
        for x, dx in ((-426.2, .32), (-423.4, -.32)):
            P.strip('paint_yellow', [(x, 1516.62), (x, 1517.02),
                                     (x + dx, 1517.02)], .07, wear=.55)

    # Town lane walk and Amity roadway. Finish only the existing covers.
    for m, x, y, h, z, scale, _, flags in P.items:
        if flags.get('block') != 'sidewalks' or z or scale != 1:
            continue
        if m == 'valve_box' and (x, y) == (-460.261, 1561.887):
            corners = [turn(x, y, h, u, v) for u, v in
                       ((-.30, -.30), (.30, -.30), (.30, .30), (-.30, .30))]
            P.strip('joint', corners + corners[:1], .015, .0025)
        elif m == 'manhole' and (x, y) == (-450.893, 1574.542):
            rim = Point(x, y).buffer(.46, quad_segs=5).exterior
            P.strip('joint', list(rim.coords), .035, .004)
