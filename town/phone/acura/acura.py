"""Build the car: ../../../_worktrees/geo/run.sh py acura.py"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tl_outside as O
from tl_outside import *
from tl_trim import trim, wheels, P1
from tl_cabin import inside, SW, SA
from slim import slim
import parts
D = os.path.dirname(os.path.abspath(__file__)); TF, TR = SPEC['track_front'] / 2, SPEC['track_rear'] / 2; W4 = (('fr', TF, AX), ('fl', -TF, AX), ('rr', TR, -AX), ('rl', -TR, -AX))
def base():
    c = Car(); hx = lambda y, z: float(B.side([(y, z)])[0, 0]) - .035; c.part('body'); lid = (0, float(YB(0)) - .030, float(B.top([(0, float(YB(0)) - .030)])[0, 2]) - .030)
    for n, s in (('r', 1), ('l', -1)):
        c.part('door_f' + n, (s * hx(.80, .62), .775, .60), axis=[0, 0, 1], openAngle=66. * s); c.part('door_r' + n, (s * hx(-.22, .62), -.225, .62), axis=[0, 0, 1], openAngle=66. * s); c.part('window_f' + n, (s * hx(.2, .93), .2, .93), 'door_f' + n, slide=[-s * .30, .05, -.95], travel=.34)
    for n, x, y in W4: c.part('wheel_' + n, (x, y, WR), axis=[1, 0, 0], steers=y > 0); c.part('wheel_' + n + '_hub', (x, y, WR), steers=y > 0)
    c.part('hood', (0, 1.06, .905), axis=[1, 0, 0], openAngle=50.); c.part('tailgate', lid, axis=[1, 0, 0], openAngle=-72.); c.part('roof_bars', (0, -.33, 1.36), removable=True); c.part('aerial', (0, -.86, 1.32))
    c.part('interior', group='interior'); c.part('steering', SW, 'interior', 'interior', axis=[float(v) for v in SA], turns=540.); c.part('gear', (.006, .262, .50), 'interior', 'interior', axis=[1, 0, 0], travelAngle=-24.)
    for n in ('fr', 'fl', 'rr', 'rl'): c.part(f'door_{n}_in', c.parts['door_' + n]['pivot'], 'door_' + n, 'interior')
    c.part('tailgate_in', lid, 'tailgate', 'interior'); return c
def build(q): O.Q = q; c = base(); body(c); doors(c); lids(c); screen(c); trim(c); inside(c); return c
ins = lambda c: {k for k, v in c.parts.items() if v['group'] == 'interior'}
def near(target=44700):
    c = build(0); L = []; IN = ins(c); n = c.tris(); slim(c, target, lambda p, s: dict(rubber=.6, frame=1.0, gloss=1., fabric=.8, steel=.6, leather=2.2, wood=1.8).get(s, 1.30) if p in IN else dict(paint=1.7, chrome=2.2, reflector=3.0, tyre=2.2, under=.3, alloy=3.2, steel=1.2, rubber=.6, frame=1.0, plastic=.8, gloss=1.2).get(s, 1.) * (1.5 if p.startswith('door_f') and s == 'paint' else 1.), lambda p, s: 5. if s == 'paint' and p not in IN else 3. if s in ('lens', 'lens_red') else 1.5 if s in ('chrome', 'reflector', 'alloy', 'gloss') else 1., lambda p, s: s.startswith('glow'), log=L); print(f'slimmed {n} -> {c.tris()}, inside {c.tris(lambda p, s: p in IN)}, largest weighted error {L[0][2] * 1000:.2f} mm'); return c
def middle(target=5900):
    c = build(1); n = c.tris(); L = []; IN = ins(c); slim(c, target, lambda p, s: .35 if p in IN else dict(paint=1.4, frame=1.2, plastic=.7, tyre=.6, under=.3, alloy=.8, rubber=.7).get(s, 1.), lambda p, s: 1.6 if s == 'paint' else .6 if p in IN else 1., limit=99., log=L); print(f'middle {n} -> {c.tris()}, largest weighted error {L[0][2] * 1000:.1f} mm'); return c
def farwheel(c, n, x, y, spec):
    R0, s = spec['tyre_radius'], 1 if x > 0 else -1; a = np.arange(10) * 2 * np.pi / 10 + np.pi / 10; r = lambda q, d: np.c_[np.full(10, x + s * d), y + q * np.cos(a), R0 + q * np.sin(a)]; R = R0 / math.cos(math.pi / 10) * .985; k = spec['rim_radius'] + .004
    c.solid('wheel_' + n, 'tyre', '#1b1b1c', outward(grid(np.stack([r(R, -.10), r(R, .095)], 1), close_u=True)), 60); c.solid('wheel_' + n, 'tyre', '#1b1b1c', facing(grid(np.stack([r(R, .095), r(k, .104)], 1), close_u=True), [s, 0, 0]), 20); c.solid('wheel_' + n, 'alloy', '#85888a', facing(fan(r(k, .100)), [s, 0, 0]), 20)
def far(target=690):
    """Silhouette, colours and wheels only."""
    O.Q = 1; c = base(); L = []; k = dict(tol=.012, ang=26, edge=.010, maxlen=.9, nmax=70, cand=.09)
    sd = largest(unary_union([G[n].buffer(.004) for n in ('frame', 'door_f', 'door_r', 'fender', 'head', 'tail')])); en = [largest(unary_union([G[n].buffer(.006) for n in ns])) for ns in (('bumper_f', 'grille', 'intake', 'fog', 'slot'), ('bumper_r', 'gate'))]
    whole = lambda g: Polygon(g.exterior, [h for h in g.interiors if Polygon(h).area > .02])     # without the slits between neighbours
    def put(slot, col, g, d, mirror, surf=None, **q): s = sheet(whole(largest(g)), offset(surf or B.surf, B.nrm, d), B.nrm, **(k | q)); c.add('body', slot, col, s.P, s.N, s.T, None, 'body' if mirror else None)
    put('paint', PAINT, sd, 0, 1, nmax=100); [put('paint', PAINT, g, 0, 0) for g in en]; put('paint', PAINT, G['hood'].buffer(.012), 0, 0, HS); put('paint', PAINT, G['roof'].buffer(.025), 0, 0, TS); put('glass_dark', '#14181b', G['screen'].union(G['cowl']).buffer(.012), -.003, 0, TS); put('glass_dark', '#101315', G['back'].buffer(.012), -.003, 0, TS); put('glass_dark', '#101315', G['sun'], -.005, 0, TS)
    dk = dict(tol=.02, ang=40, edge=.016); w = lambda g: largest(g.buffer(-.010)); put('glass_dark', '#14181b', w(unary_union([G[n] for n in ('win_f', 'win_r', 'win_r2', 'frame_f', 'frame_r')]).buffer(.004)), -.014, 1, **dk); put('reflector', '#aab0b4', w(G['head']), -.022, 1, **dk); put('satin', '#8e1014', w(G['tail']), -.020, 1, **dk); put('plastic', '#26282a', G['grille'].buffer(-.01), -.020, 0, **dk); put('plastic', '#0b0b0c', G['intake'], -.016, 0, **dk)
    for y, z in ((1, .432), (-1, .513)): q = (B.front if y > 0 else B.rear)([(0, z)])[0] + [0, .012 * y, 0]; c.solid('body', 'plate', '#dcd8d6', facing((q + A([(-.15, 0, -.075), (.15, 0, -.075), (.15, 0, .075), (-.15, 0, .075)]), A([(0, 1, 2), (0, 2, 3)])), [0, y, 0]))
    c.solid('body', 'under', '#171614', facing(grid(A([[(x, y, .20) for y in (2.0, -2.2)] for x in (-.68, .68)])), [0, 0, -1])); zb = SPEC['height'] + .046
    for y in (.045, -.70): c.solid('roof_bars', 'plastic', '#141516', tube([(-.60, y, 1.27), (-.59, y, zb), (.59, y, zb), (.60, y, 1.27)], .022, 4, caps=False), 60)
    for s in (1, -1):
        for y in (AX, -AX): a = np.radians(np.linspace(-20, 200, 7)); c.solid('body', 'under', '#121211', facing(fan(np.c_[np.full(7, s * .76), y + .44 * np.cos(a), ARC + .44 * np.sin(a)]), [s, 0, 0]))
        c.solid('door_f' + ('r' if s > 0 else 'l'), 'paint', PAINT, rbox((.20, .08, .11), .02, (s * .965, .640, .992), n=1), 60)
    slim(c, target - 4 * 48, lambda p, s: dict(paint=1.5, glass_dark=1.2).get(s, .8), lambda p, s: 1., limit=99., log=L); [farwheel(c, n, x, y, SPEC) for n, x, y in W4]; print('far', c.tris()); return c
def lamps(c):
    """Middle of every lit surface, from the mesh: kind, side, point, direction."""
    out = []
    for kind in ('lamp_low', 'lamp_high', 'lamp_turn', 'lamp_fog', 'lamp_tail', 'lamp_brake', 'lamp_reverse'):
        P = [(ch[2][ch[7]].mean(1), ch[0]) for ch in c.ch if SLOTS[ch[1]] == kind]
        if not P: continue
        q = np.concatenate([p for p, _ in P]); own = sum([[n] * len(p) for p, n in P], [])
        for f in (1, -1):
            for s in (1, 0, -1):
                m = (np.sign(q[:, 1]) == f) & ((np.abs(q[:, 0]) < .2) if s == 0 else (q[:, 0] * s >= .2))
                if m.any(): out.append(dict(kind=kind[5:], slot=kind, side={1: 'right', 0: 'middle', -1: 'left'}[s], part=own[int(np.nonzero(m)[0][0])], point=[round(float(v), 3) for v in q[m].mean(0)], direction=[0, f, 0]))
    return out
def meta(c):
    v = lambda *a: [round(float(x), 4) for x in a]; box_ = lambda n, a, b: dict(name=n, min=v(*a), max=v(*b)); seat = lambda n, x, y, z, d, foot, lean: dict(name=n, point=v(x, y, z), facing=[0, 1, 0], pose='sit', recline=lean, eye=v(x, y + .02, z + .63), door=d, footPoints=[v(x - .11, *foot), v(x + .11, *foot)], side='right' if x > 0 else 'left' if x < 0 else 'middle'); pl = parts.PLATE[0]
    return dict(spec=SPEC, axes='x right, y forward, z up; metres; origin on the ground midway between the axles', inferred='front, left side and everything inside: not on the owner\'s pictures, after the maker\'s text and public pictures of the type',
        wheel=dict(radius=WR, width=SPEC['tyre_width'], tyre=SPEC['tyre'], maxSteerDegrees=36., axles=[dict(name='front', y=AX, track=SPEC['track_front'], parts=['wheel_fl', 'wheel_fr']), dict(name='rear', y=-AX, track=SPEC['track_rear'], parts=['wheel_rl', 'wheel_rr'])]), otherWheels=dict(file='acura_wheels16.json', note='the wheels of the first picture: same part names; replace wheel_xx, keep wheel_xx_hub', radius=SPEC_B['tyre_radius'], width=SPEC_B['tyre_width'], tyre=SPEC_B['tyre']),
        passengers=4, seatCount=5, seats=[seat('driver', -.370, -.205, .500, 'door_fl', (.46, .26), 22.), seat('front_right', .370, -.205, .500, 'door_fr', (.46, .26), 22.), seat('rear_left', -.36, -1.055, .530, 'door_rl', (-.58, .26), 24.), seat('rear_middle', 0., -1.045, .545, 'door_rr', (-.58, .34), 24.), seat('rear_right', .36, -1.055, .530, 'door_rr', (-.58, .26), 24.)],
        handholds=[dict(name='steering_left', part='steering', point=v(SW[0] - .185, SW[1], SW[2])), dict(name='steering_right', part='steering', point=v(SW[0] + .185, SW[1], SW[2])), dict(name='gear', part='gear', point=v(.006, .285, .63))] + [dict(name=f'handle_out_{n}', part=f'door_{n}', point=v((1 if n[1] == 'r' else -1) * .895, y, z)) for n, y, z in (('fl', -.08, .791), ('fr', -.08, .791), ('rl', -1.08, .829), ('rr', -1.08, .829))] + [dict(name='tailgate_handle', part='tailgate', point=v(0, -2.47, .725))],
        lamps=lamps(c), glow=dict(radio='glow_radio', dials='glow_dials', note='every slot that begins with glow_ or lamp_ is a surface of its own to switch on and off', slots=[s for s in SLOTS if s.startswith('glow') or s.startswith('lamp')]),
        plates=[dict(part='body', point=v(*(B.front([(0, .432)])[0] + [0, .013, 0])), facing=[0, 1, 0], size=[.305, .152], text=pl), dict(part='body', point=v(*(B.rear([(0, .513)])[0] - [0, .009, 0])), facing=[0, -1, 0], size=[.305, .152], text=pl)],
        exhaust=dict(point=v(.50, -2.462, .219), direction=v(0, -1, 0), other=v(-.50, -2.462, .219)),
        collisionBoxes=[box_('lower', (-.88, -2.50, .175), (.88, 2.24, .62)), box_('nose', (-.62, 2.24, .20), (.62, 2.352, .60)), box_('hood', (-.80, .95, .62), (.80, 2.14, .86)), box_('waist', (-.87, -2.42, .62), (.87, .95, .97)), box_('cabin', (-.70, -1.55, .97), (.70, .70, 1.16)), box_('roof', (-.58, -1.02, 1.16), (.58, .28, 1.34))],
        crumpleZones=[dict(name='front', min=v(-.90, 1.55, .18), max=v(.90, 2.3525, .90), depth=.50, parts=['body', 'hood']), dict(name='rear', min=v(-.90, -2.5375, .19), max=v(.90, -1.95, 1.05), depth=.38, parts=['body', 'tailgate']), dict(name='left', min=v(-.8975, -1.0, .20), max=v(-.70, .80, .95), depth=.16, parts=['door_fl', 'door_rl', 'body']), dict(name='right', min=v(.70, -1.0, .20), max=v(.8975, .80, .95), depth=.16, parts=['door_fr', 'door_rr', 'body'])],
        limits=[45000, 6500, 750], insideAtLeast=10000, heightWithout=['roof_bars', 'aerial'], groups=dict(interior='draw only near the car or from within; in levels 1 and 2 the few interior triangles belong to the whole'), lodDistances=[18, 60, 400], removable=['roof_bars'])
def wheels16():
    """The other wheel set, a file of its own with the same part names."""
    L = []; r = SPEC_B['tyre_radius']
    for q in (0, 1, 2):
        c = Car(); O.Q = min(q, 1); [c.part('wheel_' + n, (x, y, r), axis=[1, 0, 0], steers=y > 0) for n, x, y in W4]
        if q < 2: wheels(c, 16); c.ch = [k for k in c.ch if not (k[0].endswith('_hub'))]; log = []; slim(c, (8600, 1500)[q], lambda p, s: dict(tyre=.35, under=.3, alloy=1.4, rubber=.6).get(s, 1.), lambda p, s: 1.5 if s == 'alloy' else 1., limit=99., log=log)
        else: [farwheel(c, n, x, y, SPEC | SPEC_B) for n, x, y in W4]
        L.append(c)
    print('16 inch wheels', [c.tris() for c in L]); write(D, 'acura_wheels16', L, dict(spec=SPEC | SPEC_B, use='replaces wheel_xx of acura.bin; set the car on these radii: it stands 2.8 mm higher'))
if __name__ == '__main__':
    t = time.time(); L = [near(), middle(), far()]; print([c.tris() for c in L], round(time.time() - t, 1), 's'); write(D, 'acura', L, meta(L[0])); wheels16()
