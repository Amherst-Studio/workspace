"""Between North Pleasant Street, Main Street and Boltwood Walk: the restaurants' service yard, the blind court inside the long brick block,
the brick plaza, the garage deck and the lot behind the community centre."""
from dt import *
def build(P):
    p = P.put
    # --- parking along the west side of the loop, noses to the walk; the plaza end is for blue badges
    P.area('Boltwood Walk west row', 'parking'); H = -344.7
    P.row(H + .75, 1526.2, H + .75, 1510.9, special={0: 'accessible', 1: 'aisle', 2: 'accessible'}, lot='walk', wear=.25, park=.85, stops={0, 2}); [p('sign_access', H + .45, y, 90) for y in (1524.6, 1519.6)]
    P.row(H, 1504.6, H, 1467.2, special={3: 'none', 9: 'ev', 10: 'ev'}, lot='walk', wear=.4, park=.8, stops=False); P.hatch([(H, 1496.8), (H + 5.2, 1496.8), (H + 5.2, 1494.2), (H, 1494.2)], 'paint_yellow', .8)
    p('ev_charger', H - .6, 1479.9, 90, front=True); p('pay_station', H - .32, 1495.5, 270); p('sign_lot', H - .55, 1506.3, 90, tight=0); p('snow_stake', H - .3, 1510.6, 0); p('snow_stake', H - .3, 1504.9, 0)
    P.curbside(-329.1, 1520.6, -329.1, 1509.2, 2, park=.5, wear=.35)
    # --- garage deck
    P.area('Boltwood garage deck', 'parking')
    P.row(-325.2, 1499.4, -325.2, 1473.2, l=5.1, special={0: 'accessible', 1: 'aisle', 9: 'none'}, lot='deck', wear=.35, park=.8); P.hatch([(-325.1, 1476), (-320, 1476), (-320, 1473.3), (-325.1, 1473.3)])
    p('sign_access', -326.0, 1498.1, 90); P.symbol('arrow', -317.2, 1492, 0, 1.1); P.symbol('arrow', -315.4, 1484, 180, 1.1); P.words('ONLY', -317.2, 1487.6, 0, .55)
    p('lamp_lot', -326.4, 1488.9, 90); p('lamp_lot', -326.4, 1475.4, 90); p('young_tree', -326.5, 1482.5, 40, scale=.85, tree=True); P.line('rail_timber', -314.0, 1473.4, -314.0, 1492.9)
    # Keep the ramp clear. The paired row faces east toward the deck row.
    P.row(-327.3, 1483.0, -327.3, 1501.2, 7, l=5.1, stops=False, lot='deck', park=.9, wear=.45)
    p('sign_stop', -326.4, 1501.0, 270) or None; P.symbol('stop_bar', -328.2, 1504.2, 270, 3.0); P.symbol('arrow', -322.5, 1504.4, 270, 1.0); P.symbol('arrow', -314.5, 1501.6, 90, 1.0)
    p('sign_lot', -325.4, 1509.4, 0); p('pay_station', -321.4, 1509.9, 0); p('game/litter_bin', -319.8, 1510.0, 0); p('bollard_pipe', -318.0, 1507.9, 0); p('bollard_pipe', -318.0, 1510.3, 0)
    # --- the little square below the garage stair
    P.area('Garage stair square', 'plaza'); p('kiosk', -318.9, 1518.6, 8); p('game/bench', -321.4, 1514.6, 98); p('game/bench', -321.6, 1518.0, 94); p('game/bike_rack', -317.6, 1510.6 + 3.2, 90); p('bicycle', -318.5, 1513.8, 94, accent='#b23a2f', tight=0)
    p('lamp_path', -323.6, 1519.9, 0); p('lamp_path', -303.4, 1518.0, 0); None; p('leaves', -321.9, 1516.9, 100)
    # --- the restaurants' yard behind North Pleasant Street
    P.area('Restaurant service yard', 'service yard');
    P.door(-363.05, 1504.4, 90, b='toa-9647'); P.door(-363.95, 1498.6, 90, b='toa-9647'); P.door(-367.8, 1489.9, 90, 'kitchen', b='toa-9659'); P.door(-352.6, 1488.35, 180, 'kitchen', b='toa-9689')
    p('corral_board', -359.0, 1493.1, 180, tight=0); p('dumpster', -359.0, 1492.95, 180, accent='#2f5a43', tight=0, turn_=2); P.blot('stain_grease', -359.2, 1495.4, 1.1, .6); P.blot('stain_rust', -358.6, 1494.6, .8, .5)
    P.row(-349.35, 1494.4, -349.35, 1504.9, 4, lot='yard', wear=.55, park=.75, special={0: 'permit', 1: 'permit', 2: 'permit', 3: 'permit'}); p('sign_permit', -348.75, 1498.3, 270); p('sign_tow', -348.75, 1503.4, 270)
    p('grease_bin', -361.35, 1501.4, 90, turn_=3); P.blot('stain_grease', -360.7, 1501.7, .95, .7); P.blot('stain_grease', -359.8, 1502.9, .5, .4); p('milk_crates', -361.55, 1496.3, 80, tight=0); p('mop_bucket', -361.6, 1500.05, 30); p('kegs', -361.4, 1506.7, 95); p('smoke_corner', -361.2, 1508.55, 70)
    P.line('fence_board', -362.0, 1510.15, -350.6, 1510.15, side=180, swap={2: 'fence_board_worn'}); p('meter_rack', -356.6, 1509.55, 0); p('bollard_pipe', -358.0, 1509.0, 0); p('bollard_pipe', -355.3, 1508.95, 0); p('pallets_lean', -353.4, 1509.35, 0); p('trash_bags', -354.9, 1491.9, 175); p('cardboard', -352.6, 1492.1, 180)
    p('drain', -357.8, 1503.2, 0, clear=False); P.blot('puddle', -357.4, 1502.4, 1.1, .6, h=.0055); P.words('NO PARKING', -357.6, 1499.4, 0, .5, 'paint_yellow', .55); P.patch(-352.0, 1507.6, 92, 1.4, 5.5); P.symbol('arrow', -347.2, 1508.6, 270, .8, wear=.5)
    p('snow_stake', -349.2, 1506.0, 0)
    # patio behind the old house restaurant: tables in summer, stacked now
    P.area('Restaurant patio', 'patio'); p('picnic_table', -364.4, 1492.4, 3); p('chairs_stacked', -363.6, 1488.6, 200); p('tarp_heap', -361.0, 1486.0, 95); p('game/planter', -362.3, 1491.2, 0); P.line('fence_board', -361.6, 1489.4, -357.0, 1489.4, side=180); p('kegs', -366.2, 1486.6, 180)
    # condensers in the leftover strip
    P.area('Plant strip', 'service yard'); P.door(-360.6, 1513.4, 90, b='toa-9647'); p('condensers', -355.9, 1513.15, 0); p('hand_truck', -353.4, 1512.6, 200); P.rect('gravel', -356, 1513, 90, 3.2, 9, .001); P.line('fence_link', -352.4, 1511.7, -349.0, 1511.7, side=180); p('pedestal', -349.7, 1513.2, 90)
    # --- slot between the tavern and the restaurant
    P.area('Tavern slot', 'alley'); P.door(-372.85, 1532.3, 90, 'kitchen', b='toa-9591'); p('game/wheeled_bin', -371.3, 1530.75, 0, turn_=4); p('game/wheeled_bin', -370.55, 1530.8, 0, turn_=8); p('kegs', -370.6, 1533.2, 0); P.blot('stain_grease', -370.7, 1532.0, .9, .5); P.crack([(-372, 1530), (-369.6, 1532.4), (-368, 1534)], .05)
    p('weeds_tall', -370.6, 1518.2, 0); p('weeds_tall', -370.4, 1522.4, 90)
    # --- blind court inside the brick block: everything the seven kitchens need
    P.area('Blind court', 'service yard')
    for y, k in ((1541.6, 'service'), (1546.9, 'kitchen'), (1553.4, 'kitchen')): P.door(-353.2, y, 90, k, b='toa-9583')
    P.door(-344.35, 1550.2, 260, b='toa-9583')
    p('dumpster', -351.0, 1558.35, 2, accent='#35507a'); p('dumpster_open', -348.45, 1558.0, 356, accent='#35507a'); p('grease_drum', -345.55, 1557.3, 280); P.blot('stain_grease', -346.4, 1555.9, 1.2, .6); P.blot('stain_grease', -349.6, 1556.0, 1.6, .5); P.blot('stain_rust', -350.4, 1556.4, .9, .5)
    p('pallets', -346.35, 1553.9, 350); p('bread_trays', -351.3, 1549.0, 85); p('milk_crates', -351.6, 1551.2, 100); p('trash_bags', -351.7, 1555.7, 95); p('smoke_corner', -347.0, 1551.6, 262); p('hand_truck', -351.7, 1544.0, 75); p('chairs_stacked', -347.2, 1543.3, 262); p('bollard_pipe', -348.2, 1544.9, 0); p('bollard_pipe', -348.35, 1548.9, 0)
    p('drain', -349.7, 1551.4, 5, clear=False); P.blot('puddle', -349.5, 1550.5, 1.2, .55, h=.0055); P.blot('puddle', -350.6, 1546.4, .5, .6, h=.0055); P.patch(-350.4, 1543.4, 4, 2.2, 3.6); P.crack([(-352, 1539.4), (-350.8, 1545), (-349.2, 1549.4), (-347.6, 1553)], .06); P.crack([(-350.8, 1545), (-347.9, 1546.2)], .04); P.words('KEEP CLEAR', -350.4, 1540.6, 180, .5, 'paint_yellow', .5); p('sign_deliveries', -353.9, 1536.9, 0) or p('sign_deliveries', -346.9, 1539.4, 0, tight=0);
    P.keep([(-352, 1538), (-349, 1538), (-345, 1533.6), (-338.4, 1533.4), (-338.4, 1532.4), (-347, 1532)], 'the way in to the court')
    # --- notch with bikes
    P.area('Stair notch', 'plaza'); p('game/bike_rack', -363.3, 1545.9, 0); p('bike_wreck', -363.1, 1543.6, 95); p('leaves', -363.4, 1546.6, 0)
    # --- brick plaza
    P.area('Boltwood plaza', 'plaza')
    for x, y in ((-331.5, 1536.4), (-323.2, 1536.2), (-315.0, 1536.0)): p('tree_grate', x, y, 0, clear=False); p('young_tree', x, y, x * 37 % 360, scale=.95 + (x * 7 % 5) * .03, tree=True, clear=False)
    p('game/bench', -327.4, 1537.0, 180); p('game/bench', -319.2, 1536.8, 180); p('game/bench', -357.4, 1531.6, 180); p('game/litter_bin', -325.6, 1537.2, 0); p('lamp_path', -334.8, 1533.9, 0); p('lamp_path', -310.4, 1535.6, 0); p('lamp_path', -355.2, 1535.6, 0); p('game/news_boxes', -347.6, 1528.4, 270) or p('game/news_boxes', -350.6, 1530.2, 180); p('game/a_frame', -333.0, 1539.9, 15); p('planter_long', -364.6, 1532.0, 90); p('game/planter', -347.3, 1537.6, 0); p('game/planter', -356.4, 1536.6, 0)
    p('manhole', -340.6, 1534.6, 0, clear=False); p('handhole', -329.0, 1533.4, 0, clear=False)
    # cafe court
    P.area('Cafe court', 'cafe'); P.door(-331.9, 1557.05, 0, 'cafe', b='toa-9583')
    for x, y, c in ((-335.0, 1544.2, '#7b2f2a'), (-331.2, 1543.6, '#7b2f2a'), (-335.2 + 1.3, 1555.0 - 1.4 + .2, '#c9b48a')): p('cafe_umbrella', x, y, 0, accent=c) and p('game/cafe_set', x + 1.25, y + .15, 20, tight=0)
    P.line('cafe_rail', -336.4, 1541.6, -329.2, 1540.3, step=1.8, skip=(2,), accent='#7b2f2a'); p('game/planter', -333.4, 1547.4, 0); p('weeds', -331.0, 1548.0, 0)
    # --- lane down to Main Street
    P.area('Lane to Main Street', 'alley'); P.door(-301.8, 1557.4, 256, 'kitchen', b='toa-9568'); P.door(-307.6, 1553.8, 80, 'stair', b='toa-9583')
    for i, y in enumerate((1548.4, 1549.3, 1550.2)): p('game/wheeled_bin', -305.6 + i * .2, y, 256, turn_=3)
    p('gas_rack', -304.4, 1553.6, 256); p('mop_bucket', -303.1, 1559.2, 240); p('milk_crates', -303.3, 1560.7, 260); p('drain', -304.9, 1564.4, 10, clear=False); P.crack([(-306, 1547), (-304.6, 1555), (-303.6, 1563), (-302, 1570)], .05); P.blot('puddle', -304.2, 1562.6, .6, .5, h=.0055); p('game/bollard', -303.2, 1570.0, 0, clear=False); P.blot('stain_grease', -303.4, 1558.2, .6, .5)
    # --- behind the corner restaurant
    P.area('Corner restaurant back', 'service yard'); P.door(-290.2, 1549.15, 15, 'kitchen', b='toa-9568'); p('dumpster_small', -299.4, 1541.6, 0, accent='#6a3b2f'); p('grease_drum', -296.9, 1541.5, 8); P.line('fence_slat', -302.0, 1540.3, -297.3, 1540.1, side=0, skip=(1,)); p('cardboard', -301.3, 1541.9, 350); P.rect('gravel', -298.6, 1541.6, 90, 3, 6.4, .001)
    None
    # --- loading strip on the bend
    P.area('Loading strip', 'loading'); P.curbside(-291.2, 1538.3, -281.4, 1549.7, 2, park=.35, special={0: 'loading'}, wear=.3); p('sign_deliveries', -292.6, 1539.2, 50); P.words('LOADING', -288.6, 1541.6, 139, .42, 'paint_yellow', .4)
    # --- lot behind the community centre
    P.area('Community centre lot', 'parking'); p('corral_block', -291.4, 1487.0, 180); p('dumpster', -291.5, 1487.0, 180, accent='#3f4d57', tight=0); P.blot('stain_rust', -291, 1489.4, 1.0, .6)
    P.row(-296.0, 1523.0, -296.0, 1491.6, special={0: 'none'}, lot='centre', wear=.3, park=.7); P.row(-277.7, 1494.4, -277.7, 1528.6, special={0: 'accessible', 1: 'aisle', 2: 'accessible', 12: 'none'}, lot='centre', wear=.3, park=.65); [p('sign_access', -277.6, y, 270) for y in (1495.7, 1500.9)]
    P.hatch([(-296, 1523), (-290.8, 1523), (-290.8, 1520.4), (-296, 1520.4)]); P.hatch([(-277.8, 1525.7), (-282.9, 1525.7), (-282.9, 1528.3), (-277.8, 1528.3)]); P.symbol('arrow', -285.0, 1512, 0, 1.2); P.symbol('arrow', -288.8, 1506, 180, 1.2); P.symbol('stop_bar', -289.0, 1522.4, 180, 3.0); P.words('STOP', -289.0, 1520.4, 180, .7)
    P.door(-283.75, 1489.1, 270, 'garage', 2.6, 3.0, b='toa-12298'); p('salt_bin', -286.2, 1486.4, 180); p('snow_stake', -285.2, 1485.6, 0); p('sign_stop', -296.9, 1523.6, 180); p('sign_lot', -298.6, 1523.2, 180); p('pay_station', -297.0, 1508.6, 90); p('lamp_lot', -297.2, 1514.2, 90); p('lamp_lot', -297.2, 1499.0, 90); [p('young_tree', -298.7, y, y * 9 % 360, scale=s, tree=True) for y, s in ((1494.6, 1.0), (1506.8, .9), (1518.4, 1.08))]
    # --- the line of poles
    a = P.pole(-348.1, 1518.6, 270); b = P.pole(-351.0, 1489.6, 270, 'pole_plain') or P.pole(-352.6, 1490.1, 270, 'pole_plain'); c = P.pole(-298.6, 1488.0, 90); d = P.pole(-299.4, 1521.6, 90, 'pole_plain'); e = P.pole(-313.2, 1461.9, 90, 'pole_plain'); p('poster_wrap', -348.1, 1518.6, 0, scale=1.9)
    P.span(a, b); P.span(b, e, .9); P.span(e, c, .6); P.span(c, d); P.span(d, a, 1.1, (3, 4)); p('guy_wire', -348.1, 1522.1, 180)

def detail(P):
    # A flush utility cover on the east sidewalk between the existing joints.
    x, y, h = -317.65, 1759.68, 88
    if P.put('handhole', x, y, h):
        P.rect('concrete_new', x, y, h, 1.4, 1.22, .0021)
