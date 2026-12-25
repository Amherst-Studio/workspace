"""Age: cracks sealed with tar, patches, oil under the parked cars, puddle hollows, weeds along the edges of lots, drifts of leaves. Runs after the blocks."""
from dt import *
def run(P):
    P.begin('wear'); R = P.R; k = (KIND == PAVED); near = ND.distance_transform_edt(k) / 2; r0, c0 = int((CORE[1] - Y0) * 2), int((CORE[0] - X0) * 2); r1, c1 = int((CORE[3] - Y0) * 2), int((CORE[2] - X0) * 2)
    for b in P.bays:                                                   # oil where engines stand, more in the busy lots
        if R.random() < .55: P.blot('stain_oil', *turn(b['x'], b['y'], b['heading'], R.uniform(-.3, .3), b['length'] * .28 + R.uniform(-.4, .4)), R.uniform(.18, .5), .7)
        if R.random() < .2: P.blot('stain_oil', *turn(b['x'], b['y'], b['heading'], R.uniform(-.5, .5), -b['length'] * .2), R.uniform(.08, .2), .8)
    lab, n = ND.label(k[r0:r1, c0:c1]); 
    for i, s in enumerate(ND.find_objects(lab), 1):
        m = (lab[s] == i); d = near[r0:r1, c0:c1][s] * m; A = m.sum() / 4
        if A < 40: continue
        q = np.argwhere(d > 1.2)
        if not len(q): continue
        at = lambda: (lambda c: (CORE[0] + (s[1].start + c[1] + .5) / 2, CORE[1] + (s[0].start + c[0] + .5) / 2))(q[R.randrange(len(q))])
        for _ in range(int(A / 130 + R.random())):                     # long sealed cracks that stay on the asphalt
            x, y = at(); h = R.choice((0, 90)) + R.uniform(-25, 25); L = R.uniform(4, 11); pts = [(x, y)]
            for t in range(int(L / 1.2)):
                h += R.uniform(-22, 22); x, y = turn(x, y, h, 0, 1.2)
                if kind(x, y) not in (PAVED, STREET): break
                pts.append((x, y))
            if len(pts) > 2: P.crack(pts, R.uniform(.03, .07), wob=.1)
            if len(pts) > 4 and R.random() < .6: a = pts[len(pts) // 2]; b = turn(*a, h + R.choice((70, -70)), 0, R.uniform(1.2, 3)); P.crack([a, b], .035, wob=.1) if kind(*b) in (PAVED, STREET) else None
        for _ in range(int(A / 260 + R.random() * .8)):
            x, y = at(); w, l = R.uniform(1.0, 2.6), R.uniform(1.4, 4.5); h = R.choice((0, 90)) + R.uniform(-4, 4)
            if all(kind(*turn(x, y, h, u * w / 2, v * l / 2)) in (PAVED, STREET) for u in (-1, 1) for v in (-1, 1)): P.patch(x, y, h, w, l, R.choice(('asphalt_patch', 'asphalt_new', 'asphalt_patch')), R.random() < .7)
        for _ in range(int(A / 420 + R.random() * .7)): x, y = at(); P.blot('asphalt_old', x, y, R.uniform(1.5, 3.5), .6, h=.001)
        for _ in range(int(A / 700 + R.random() * .5)):                # hollows hold water in the low places
            c = [at() for _ in range(8)]; x, y = min(c, key=lambda p: float(ground(*p)) - np.mean([float(ground(p[0] + a, p[1] + b)) for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3))])); P.blot('puddle', x, y, R.uniform(.5, 1.3), .55, h=.0055); P.blot('dirt', x, y, R.uniform(1.3, 1.9), .6, h=.002)
    # weeds and leaves on the seam between asphalt and what is beside it
    ps = near[r0:r1, c0:c1]; e = np.argwhere(k[r0:r1, c0:c1] & (ps < .6)); R.shuffle(e_ := [tuple(v) for v in e]); w = l = 0; G_ = Grid()
    for j, i in e_:
        if w > 620 and l > 330: break
        x, y = CORE[0] + (i + .5) / 2, CORE[1] + (j + .5) / 2; o = [(a, b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if int(kind(x + a * .5, y + b * .5)) in (OPEN, BUILDING)]
        if len(o) != 1 or G_.hit(Point(x, y).buffer(.1), 2.2): continue
        a, b = o[0]; g = int(kind(x + a * .5, y + b * .5)); hd = heading(0, 0, -a, -b); px, py = x + a * .22, y + b * .22
        if g == BUILDING: px, py = x - a * .02, y - b * .02
        if R.random() < .62 and w <= 620: ok = P.put('weeds' if R.random() < .88 else 'weeds_tall', px, py, hd, turn_=6, scale=R.uniform(.6, 1.15)); w += ok
        elif l <= 330: ok = P.put('leaves', x - a * .1, y - b * .1, hd, turn_=8, scale=R.uniform(.7, 1.2)); l += ok
        G_.add(Point(x, y).buffer(.1))
    print(f'wear: {w} tufts of weeds, {l} drifts of leaves')
