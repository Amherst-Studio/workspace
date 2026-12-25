"""Tests out/malls.json: town/geo/run.sh py ../malls/check.py [--list] [--time]   Exit 1 when anything fails.
The tests are those of town/downtown/check.py, with three differences. The map has no paving here, so there are no surveyed edges to compare with: lost ways are looked for in the ground as laid out (ground.py) instead.
Shrubs count as triangles; trees are the game's own and are listed apart. Trees must keep off walls, lanes, walks and bays."""
import os, sys, json; os.environ['SITE'] = 'malls'; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE_ + '/../downtown']
import dt
dt.RAW = dt.KIND.copy(); _r, _c = [((dt.CORE[k + 2] - o) * 2, (dt.CORE[k] - o) * 2) for k, o in ((1, dt.Y0), (0, dt.X0))]
for a, b in ((0, int(_r[1]) + 8), (int(_r[0]) - 8, None)): dt.RAW[a:b] = dt.BUILDING      # the rim of the box is cut through lots: not looked at
for a, b in ((0, int(_c[1]) + 8), (int(_c[0]) - 8, None)): dt.RAW[:, a:b] = dt.BUILDING
src = open(HERE_ + '/../downtown/check.py').read(); head, tail = src.split("if __name__ == '__main__':")
exec(compile(head, HERE_ + '/../downtown/check.py', 'exec'))
FL_ = G + '/../flora/out3/'; TRI = {n: json.load(open(f'{FL_}{n}/tree.json'))['triangles'][0]['total'] for n in os.listdir(FL_) if os.path.exists(f'{FL_}{n}/tree.json')}
def triangles():
    X = np.array([[i[1], i[2], J['models'][i[0]]['tris'][0]] for i in IT] + [[t[1], t[2], TRI[t[0]]] for t in J['shrubs']]); worst = (0, 0, 0)
    for x in range(int(CORE[0]) - 200, int(CORE[2]) + 200, 25):
        for y in range(int(CORE[1]) - 240, int(CORE[3]) + 250, 25):
            t = int(X[(X[:, 0] >= x) & (X[:, 0] < x + 100) & (X[:, 1] >= y) & (X[:, 1] < y + 100), 2].sum()); worst = max(worst, (t, x, y))
            if t > 150000: fail('too many triangles', f'{t} in the 100 m square at ({x}, {y})')
    note['most near triangles in a 100 m square, trees not counted'] = [f'{worst[0]} at ({worst[1]}, {worst[2]})']; note['trees and shrubs'] = [f"{len(J['trees'])} trees, {len(J['shrubs'])} shrubs"]
_edges = edges
def edges():
    """As downtown, but a corner that is the street's own (lots open straight onto the lanes here, and streets do not move) is not a kink of ours."""
    import re; _edges(); sb = SURF['street'].boundary; K = [a for a in bad.pop('kink in an edge', []) if sb.distance(Point(*map(float, re.search(r'\((-?[\d.]+), (-?[\d.]+)\)', a).groups()))) > .12]; note.pop(next((k for k in note if k.startswith('places where')), None), None)
    if K: bad['kink in an edge'] = K
def trees():
    for n, x, y, h, H, _ in J['trees'] + J['shrubs']:
        c = Point(x, y); k = int(kind(x, y)); low = n.startswith('shrub')
        if k in (STREET, BUILDING) or not low and k == WALK: fail('a tree in the way', n, f'({x}, {y})', {STREET: 'street', BUILDING: 'building', WALK: 'walk'}[k])
        for q in BTREE.query(c.buffer(1)):
            if LOCAL[q].protected and LOCAL[q].poly.distance(c) < .995: fail('a tree too near a hand-made building', n, f'({x}, {y})')
        if not low and any(FRONTS[q].contains(c) for q in FTREE.query(c)): fail('a tree hides a hand-made front', n, f'({x}, {y})')
    for g in BEDS:
        if g.intersection(SURF['street']).area > .3: fail('an island on a street', f'({g.centroid.x:.1f}, {g.centroid.y:.1f}) {g.intersection(SURF["street"]).area:.1f} m2')
    t = shapely.STRtree(BPOLY)
    for n, x, y, *_ in J['trees']:
        if any(BPOLY[q].distance(Point(x, y)) < .1 for q in t.query(Point(x, y).buffer(.2))): fail('a tree in a bay', n, f'({x}, {y})')
if __name__ == '__main__': __name__ = '__main__'; exec(compile("if True:" + tail.replace("empty, edges, bays", "trees, empty, edges, bays"), 'check', "exec"))
