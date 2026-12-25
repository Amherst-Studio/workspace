"""Tests every place against the roads, buildings and water in this repository. Exit code 1 if one fails. python3 check_map.py [-v]"""
import json, os, sys
from town import *

HERE = os.path.dirname(os.path.abspath(__file__))


def clear_line(T, a, b, step=1.0):
    n = max(1, int(math.dist(a, b) / step))
    for i in range(n + 1):
        x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
        if T.building(x, y) or T.wet(x, y): return False
    return True


def check(T, name, p):
    bad = []; x, y = p.get('at', (p['x'], p['y'])); foot = p['kind'] in ('foot', 'sight')
    b = T.building(x, y, .5 if foot else 1.2)
    if b: bad.append(f'in or against {b}')
    if T.wet(x, y): bad.append('in water')
    area, cell = T.cell(x, y)
    if cell == 1: bad.append(f'building cell in {area}')
    if foot and cell == 2: bad.append(f'in the street in {area}')
    street = T.near(x, y, low=0, core=True, reach=8)
    note = f'{street[0]:.1f} m from {T.roads[street[3]][0] or "an unnamed drive"}' if street[0] < 1e8 else 'no street'
    if p['kind'] == 'road':
        if street[0] > HALF[T.roads[street[3]][1]]: bad.append('not on a street that can be driven to and from: ' + note)
        else:
            way = T.roads[street[3]][3]; h = street[5] if way >= 0 else (street[5] + 180) % 360
            off = abs((p['heading'] - h + 180) % 360 - 180)
            if (off if way else min(off, 180 - off)) > 12: bad.append(f'heading {p["heading"]} against the street {h:.0f}')
            side = (x - street[1]) * math.cos(math.radians(p['heading'])) + (y - street[2]) * math.sin(math.radians(p['heading']))
            if side < -.2: bad.append('on the left side of the street')
    elif p['kind'] == 'lot':
        if cell != 3 and not any(inside(x, y, ring) for ring in T.lots): bad.append('not a parking lot on the map')
        if street[0] > 90: bad.append('no street within 90 m: ' + note)
        elif not clear_line(T, (x, y), street[1:3]): bad.append('a wall or water between it and ' + note)
    else:
        way = T.near(x, y, low=-2, core='foot', reach=5)
        if way[0] > 90: bad.append('no road or path that joins the town within 90 m')
        elif not clear_line(T, (x, y), way[1:3]): bad.append('a wall or water between it and the nearest road or path')
    drive = T.route((660, -1070), (street[1], street[2])) if street[0] < 1e8 else None
    if not drive: bad.append('no legal drive from Cherry Lane')
    return bad, f'{note}; {drive[0] / 1000 if drive else 0:.1f} km from home' + (f'; {area} cell {cell}' if area else '; outside the detailed maps')


if __name__ == '__main__':
    T = Town(); places = json.load(open(os.path.join(HERE, 'data', 'places.json'))); fails = 0
    for name, p in places.items():
        bad, note = check(T, name, p); fails += bool(bad)
        if bad or '-v' in sys.argv: print('FAIL' if bad else 'ok  ', name, p['x'], p['y'], note, '; '.join(bad))
    print(f'{len(places)} places, {fails} failed')
    path = os.path.join(HERE, 'review', 'stands.txt'); spots = 0                       # where the engine has people, things and vehicles stand: written by csharp/test
    for line in open(path) if os.path.exists(path) else ():
        story, actor, x, y = line.split(); x, y = float(x), float(y); spots += 1; b = T.building(x, y, .4)
        if b or T.wet(x, y): fails += 1; print('FAIL', story, actor, x, y, 'stands in or against', b or 'water')
    print(f'{spots} spots where somebody or something stands, tested against walls and water'); sys.exit(fails > 0)
