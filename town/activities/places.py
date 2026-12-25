"""Puts every place of the activities on the map and writes data/places.json. Run it after changing the list below.

A place is written here by a street and a rough spot; this file finds the exact one:
  road  the right-hand edge of a street, where a car stops without blocking it; `way` is the rough heading of the car
  lot   open paved ground beside a street, used as given
  foot  a spot to stand on, pushed clear of walls, streets and water
  trail so many metres along the rail trail from Snell Street
  sight something to photograph (x, y), from a spot to stand on (`at`), at most `room` metres away from it
check_map.py tests the result without using anything of this file.
"""
import json, os, sys
from town import *

LIST = [
    # name, kind, words the player may read, street or None, x, y, way or extra
    ('home', 'road', 'Cherry Lane', 'Cherry Lane', 660, -1070, 200),
    ('cherry_bend', 'road', 'the bend on Cherry Lane', 'Cherry Lane', 425, -1388, 280),
    ('common_east', 'road', 'the town common', 'Boltwood Avenue', -327, 1672, 180),
    ('library', 'road', 'Jones Library', 'Amity Street', -487, 1574, 270),
    ('library_door', 'foot', 'the library steps', None, -486, 1560, None),
    ('hobart', 'road', 'Hobart Lane', 'Hobart Lane', -1041, -1669, 80),
    ('hobart_walk', 'foot', 'the porch on Hobart Lane', None, -1030, -1662, None),
    ('hobart_couch', 'foot', 'the couch', None, -1046, -1661, None),
    ('lincoln', 'road', 'Lincoln Avenue', 'Lincoln Avenue', -870, 1040, 160),
    ('lincoln_walk', 'foot', 'the door on Lincoln Avenue', None, -878, 1032, None),
    ('fearing', 'road', 'Fearing Street', 'Fearing Street', -800, 868, 70),
    ('fearing_walk', 'foot', 'the porch on Fearing Street', None, -795, 875, None),
    ('pies', 'road', 'the pie truck at Kendrick Park', 'East Pleasant Street', -374, 1126, 170),
    ('pies_walk', 'foot', 'the hatch of the pie truck', None, -383, 1120, None),
    ('door_phillips', 'road', 'Phillips Street', 'Phillips Street', -640, 677, 250),
    ('door_sunset', 'road', 'Sunset Avenue', 'Sunset Avenue', -968, 1327, 190),
    ('door_churchill', 'road', 'Churchill Street', 'Churchill Street', -156, 1645, 180),
    ('door_triangle', 'road', 'Triangle Street', 'Triangle Street', -61, 1218, 130),
    ('door_butterfield', 'road', 'Butterfield Terrace', 'Butterfield Terrace', -479, 470, 0),
    ('door_strong', 'road', 'Strong Street', 'Strong Street', 250, 194, 90),
    ('door_orchard', 'road', 'Orchard Hill', 'Orchard Hill Drive', -417, -182, 20),
    ('door_mclellan', 'road', 'McClellan Street', 'McClellan Street', -560, 1130, 270),
    ('common_walk', 'foot', 'the common', None, -365, 1668, None),
    ('sight_common', 'sight', 'Town Hall over the common', None, -306, 1615, (-362, 1655, 25)),
    ('sight_pond', 'sight', 'Old Chapel across the campus pond', None, -1067, 113, (-960, 90, 25)),
    ('sight_puffer', 'sight', 'Puffer’s Pond from the south beach', None, -260, -3010, (-176, -2912, 25)),
    ('sight_range', 'sight', 'the Holyoke Range from Memorial Hill', None, -1500, 10600, (62, 2165, 30)),
    ('trail_start', 'foot', 'the rail trail by Snell Street', None, -1131.9, 2653.4, None),
    ('gate_1', 'trail', 'gate 1', None, 0, 0, 420),
    ('gate_2', 'trail', 'gate 2', None, 0, 0, 860),
    ('gate_3', 'trail', 'gate 3', None, 0, 0, 1300),
    ('gate_4', 'trail', 'gate 4', None, 0, 0, 1700),
    ('gate_5', 'trail', 'gate 5', None, 0, 0, 2100),
    ('trail_end', 'trail', 'the finish in Hadley', None, 0, 0, 2440),
    ('trail_flag', 'foot', 'the Commodore’s chair', None, -1128, 2646, None),
    ('bay_north', 'lot', 'the lot by Massachusetts Avenue', None, -1465, 690, None),
    ('bay_middle', 'lot', 'the lot by Fearing Street', None, -1454, 1100, None),
    ('bay_fields', 'lot', 'the big lot west of the fields', None, -1719, 1157, None),
    ('bay_south', 'lot', 'the lot south of the stands', None, -1643, 1510, None),
    ('bay_lane', 'lot', 'the small lot on University Drive', None, -1467, 903, None),
    ('stadium_gate', 'foot', 'the east stands', None, -1632, 1405, None),
    ('farm', 'road', 'the farm stand on South East Street', 'South East Street', 907, 5080, 0),
    ('farm_walk', 'foot', 'the farm stand', None, 918, 5078, None),
    ('alley', 'road', 'Boltwood Walk', 'Boltwood Walk', -301, 1400, 0),
    ('alley_walk', 'foot', 'the kitchen door on Boltwood Walk', None, -293, 1404, None),
    ('school', 'road', 'the high school drive', 'Regional High School Drive', 171, 1123, 90),
    ('school_walk', 'foot', 'the buckets', None, 178, 1132, None),
    ('show_triangle', 'road', 'Triangle Street', 'Triangle Street', 130, 1430, 180),
    ('show_main', 'road', 'Main Street', 'Main Street', 60, 1577, 270),
    ('show_hall', 'road', 'Town Hall', 'Main Street', -346, 1592, 270),
    ('show_common', 'road', 'South Pleasant Street', 'South Pleasant Street', -398, 1700, 180),
    ('show_spring', 'road', 'Spring Street', 'Spring Street', -260, 1693, 90),
    ('cover', 'road', 'the garage on Boltwood Walk', 'Boltwood Walk', -272, 1540, 0),
    ('field', 'road', 'the field on Russellville Road', 'Russellville Road', -2330, -2095, 60),
    ('field_car', 'foot', 'Gil’s car', None, -2322, -2112, None),
    ('field_walk', 'foot', 'the edge of the field', None, -2328, -2106, None),
    ('mill', 'road', 'the Mill District', '', -1234, -2697, 110),
    ('mill_boards', 'foot', 'the stack of boards', None, -1237, -2707, None),
    ('chapel', 'foot', 'Old Chapel', None, -1048, 128, None),
    ('prof_bench', 'foot', 'the bench by Old Chapel', None, -1040, 100, None),
    ('prof_start', 'foot', 'Old Chapel', None, -1044, 134, None),
    ('prof_end', 'foot', 'the wrong lecture hall', None, -1124, -8, None),
    ('fare_mullins', 'road', 'the Mullins Center', 'Commonwealth Avenue', -1437, 74, 160),
    ('fare_haigis', 'road', 'the Haigis Mall loop', None, -935, 325, 0),
    ('fare_post', 'road', 'the North Pleasant Street post office', 'North Pleasant Street', -398, 1370, 180),
    ('fare_college', 'road', 'College Street', 'College Street', 60, 1850, 90),
    ('fare_east', 'road', 'Main Street in East Amherst', 'Main Street', 1000, 1555, 90),
    ('fare_amity', 'road', 'Amity Street', 'Amity Street', -1088, 1722, 260),
    ('mall', 'road', 'the mall drive in Hadley', '', -2690, 3492, 180),
    ('common_line', 'road', 'the common', 'South Pleasant Street', -398, 1660, 180),
    ('bus_yard', 'road', 'the bus on Commonwealth Avenue', 'Commonwealth Avenue', -1390, 230, 160),
    ('stop_southwest', 'road', 'the Southwest stop', 'Massachusetts Avenue', -1100, 588, 95),
    ('stop_hall', 'road', 'the Town Hall stop', 'South Pleasant Street', -398, 1640, 180),
    ('stop_college', 'road', 'the College Street stop', 'College Street', 80, 1852, 90),
    ('stop_pleasant', 'road', 'the East Pleasant Street stop', 'East Pleasant Street', -241, 590, 340),
    ('bus_home', 'road', 'the bus garage', 'Commonwealth Avenue', -1580, -400, 0),
    ('village', 'road', 'the South Amherst common', 'South East Street', 960, 5576, 0),
    ('bram_stop', 'road', 'a drive off Russell Street in Hadley', '', -2012, 2785, 60),
    ('weigh', 'road', 'the scales on the common', 'Boltwood Avenue', -327, 1735, 0),
    ('weigh_walk', 'foot', 'the judges’ table', None, -340, 1735, None),
    ('octagon', 'foot', 'the Octagon', None, -345, 2082, None),
    ('kern', 'foot', 'the Kern Center at Hampshire College', None, -1262, 7128, None),
    ('lantern_1', 'foot', 'the lantern by the maple', None, -376, 1702, None),
    ('lantern_2', 'foot', 'the lantern in the middle', None, -366, 1722, None),
    ('lantern_3', 'foot', 'the lantern at the south end', None, -360, 1745, None),
    ('table_road', 'road', 'the long table', 'South Pleasant Street', -398, 1692, 180),
    ('goose_1', 'foot', 'the grass by the stop', None, -219, 590, None),
    ('goose_2', 'foot', 'the hedge', None, -217, 572, None),
    ('sight_table', 'sight', 'the long table', None, -362, 1690, (-362, 1690, 30)),
    ('table', 'foot', 'the long table', None, -362, 1690, None),
]


def len_of(line): return sum(math.dist(a, b) for a, b in zip(line, line[1:]))


def clear(T, x, y, trail=False):
    if T.building(x, y, 1.0) or T.wet(x, y): return False
    if trail: return True
    d = T.near(x, y, low=0, reach=1)
    if d[0] < HALF[T.roads[d[3]][1]] + .6 if d[0] < 1e8 else False: return False
    return T.cell(x, y)[1] not in (1, 2)


def spiral(T, x, y, limit=14):
    if clear(T, x, y): return x, y
    for k in range(1, int(limit * 2) + 1):
        for a in range(0, 360, 20):
            u, v = x + k * .5 * math.sin(math.radians(a)), y - k * .5 * math.cos(math.radians(a))
            if clear(T, u, v): return u, v
    raise SystemExit(f'no clear spot near {x} {y}')


def main():
    T = Town(); out = {}
    for name, kind, label, street, x, y, extra in LIST:
        p = {'label': label, 'kind': kind}
        if kind == 'road':
            d = T.near(x, y, street, core=True)
            if d[0] > 60: print(f'{name}: {street} is {d[0]:.0f} m away'); continue
            h = d[5]; way = T.roads[d[3]][3]; half = HALF[T.roads[d[3]][1]]
            if way < 0 or way == 0 and math.cos(math.radians(h - extra)) < 0: h = (h + 180) % 360
            side = half - 1.3 if not way else max(0, half - 1.6)
            p.update(x=d[1] + side * math.cos(math.radians(h)), y=d[2] + side * math.sin(math.radians(h)), heading=h)
        elif kind in ('foot', 'lot'):
            if kind == 'lot': u, v = x, y
            else: u, v = spiral(T, x, y)
            p.update(x=u, y=v, heading=0)
        elif kind == 'trail':
            line = max((r[2] for r in T.roads if r[0] == 'Norwottuck Rail Trail'), key=len_of); left = extra   # metres along the part from Snell Street to Hadley
            for a, b in zip(line, line[1:]):
                d = math.dist(a, b)
                if left <= d: break
                left -= d
            p.update(kind='foot', x=a[0] + (b[0] - a[0]) * left / d, y=a[1] + (b[1] - a[1]) * left / d, heading=heading(b[0] - a[0], b[1] - a[1]))
        elif kind == 'sight':
            u, v = spiral(T, extra[0], extra[1]); p.update(x=x, y=y, heading=heading(x - u, y - v), at=[round(u, 1), round(v, 1)], room=extra[2])
        for k in ('x', 'y', 'heading'): p[k] = round(p[k], 1)
        out[name] = p
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'places.json'); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in out.items()) + '\n}\n')
    print(len(out), 'places')


if __name__ == '__main__': main()
