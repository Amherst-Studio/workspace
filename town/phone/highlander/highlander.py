"""Build the car: ../../../_worktrees/geo/run.sh py highlander.py [quick]"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import outside as O
from outside import *
from trim import trim
from slim import slim
from parts import PLATE
from cabin import inside, SW, SA
def base():
    c = Car(); hx = lambda y, z: float(B.side([(y, z)])[0, 0]) - .035
    c.part('body')
    for n, s in (('r', 1), ('l', -1)):
        c.part('door_f' + n, (s * hx(.845, .75), .815, .72), axis=[0, 0, 1], openAngle=65. * s); c.part('door_r' + n, (s * hx(-.22, .75), -.235, .75), axis=[0, 0, 1], openAngle=68. * s)
        c.part('window_f' + n, (s * hx(.2, 1.1), .2, 1.1), 'door_f' + n, slide=[-s * .30, .05, -.95], travel=.40)
    for n, x, y in (('fr', .7875, AX), ('fl', -.7875, AX), ('rr', .7775, -AX), ('rl', -.7775, -AX)): c.part('wheel_' + n, (x, y, WR), axis=[1, 0, 0], steers=y > 0); c.part('wheel_' + n + '_hub', (x, y, WR), steers=y > 0)
    c.part('hood', (0, 1.13, 1.07), axis=[1, 0, 0], openAngle=52.); c.part('tailgate', (0, -1.935, 1.572), axis=[1, 0, 0], openAngle=-82.)
    c.part('interior', group='interior'); c.part('steering', SW, 'interior', 'interior', axis=[float(v) for v in SA], turns=540.); c.part('gear', (.004, .430, .700), 'interior', 'interior', axis=[1, 0, 0], travelAngle=-24.)
    for n in ('fr', 'fl', 'rr', 'rl'): c.part(f'door_{n}_in', c.parts['door_' + n]['pivot'], 'door_' + n, 'interior')
    c.part('tailgate_in', (0, -1.935, 1.572), 'tailgate', 'interior'); c.part('sunroof_glass', (0, -.075, 1.655), closedOffset=[0, .45, .012]); c.part('sunroof_shade', (0, -.075, 1.62), None, 'interior', closedOffset=[0, .45, 0]); c.part('cargo_box', (-.14, -2.13, .705), None, 'interior', removable=True)
    for n, s in (('strut_r', 1), ('strut_l', -1)): c.part(n, (s * .638, -2.015, 1.115), axis=[1, 0, 0]); c.part(n + '_rod', (s * .638, -2.015, 1.115), n)
    return c
def build(q):
    O.Q = q; c = base(); body(c); doors(c); lids(c); screen(c); trim(c); inside(c); return c
def near():
    """Full level: built finer than needed, then slimmed. Errors inside count more, because the eye is that much closer."""
    c = build(0); L = []; IN = {k for k, v in c.parts.items() if v['group'] == 'interior'}; n = c.tris(); slim(c, 59500, lambda p, s: dict(rubber=.6, frame=1.3, gloss=1.2, fabric=1., steel=.7, leather=2.7).get(s, 1.70 if p != 'cargo_box' else .5) if p in IN else dict(paint=1.9, chrome=1.6, reflector=1.4, tyre=.35, under=.3, alloy=1.4, steel=1.5, rubber=.6, frame=1.2, plastic=.8).get(s, 1.), lambda p, s: 5. if s == 'paint' and p not in IN else 3. if s in ('lens', 'lens_red') else 1.5 if s in ('chrome', 'reflector', 'alloy', 'gloss') else 1., lambda p, s: s.startswith('glow'), log=L); print(f'slimmed {n} -> {c.tris()}, inside {c.tris(lambda p, s: p in IN)}, largest weighted error {L[0][2] * 1000:.2f} mm'); return c
def middle(target=5900):
    c = build(1); n = c.tris(); L = []; IN = {k for k, v in c.parts.items() if v['group'] == 'interior'}
    slim(c, target, lambda p, s: .35 if p in IN else dict(paint=1.4, frame=1.3 if p == 'body' else 1., plastic=.7, tyre=.6, under=.3, alloy=.7, rubber=.7).get(s, 1.), lambda p, s: 1.6 if s == 'paint' else .6 if p in IN else 1., limit=99., log=L); print(f'middle {n} -> {c.tris()}, largest weighted error {L[0][2] * 1000:.1f} mm'); return c
def far(target=690):
    """Silhouette, colours and wheels only."""
    O.Q = 1; c = base(); L = []; k = dict(tol=.012, ang=26, edge=.010, maxlen=.9, nmax=70, cand=.09)
    sd = largest(unary_union([G[n].buffer(.004) for n in ('frame', 'door_f', 'door_r', 'fender', 'quarter_hole', 'head', 'tail')])); en = [largest(unary_union([G[n].buffer(.004) for n in ns])) for ns in (('bumper_f', 'nose', 'grille', 'slot', 'fog'), ('bumper_r', 'gate'))]
    def put(slot, col, g, d, mirror, surf=None, **q): s = O.sheet(g, O.offset(surf or B.surf, B.nrm, d), B.nrm, **(k | q)); c.add('body', slot, col, s.P, s.N, s.T, None, 'body' if mirror else None)
    put('paint', PAINT, sd, 0, 1, nmax=110)
    for g in en: put('paint', PAINT, g, 0, 0)
    put('paint', PAINT, G['hood'].buffer(.012), 0, 0, HS); put('paint', PAINT, G['roof'].buffer(.03), 0, 0, TS); put('glass_dark', '#14181b', G['screen'].buffer(.012), -.001, 0, TS); put('plastic', BLACK, G['cowl'], .004, 0, TS); put('glass_dark', '#101315', G['sun'], -.004, 0, TS)
    dk = dict(tol=.02, ang=40, edge=.016); w = lambda g: largest(g.buffer(-.012)); put('glass_dark', '#14181b', w(unary_union([G['win_f'], G['win_r'], G['win_r2'], G['frame_f'], G['frame_r']]).buffer(.004)), -.014, 1, **dk); put('glass_dark', '#101315', G['quarter_hole'], -.014, 1, **dk); put('glass_dark', '#101315', G['gate_glass'], -.005, 0, **dk)
    put('reflector', '#aab0b4', w(G['head']), -.024, 1, **dk); put('satin', '#8e1014', w(G['tail']), -.022, 1, **dk); put('plastic', '#0b0b0c', G['grille'].buffer(-.01), -.024, 0, **dk); put('plastic', '#2a1013', G['fog'], -.014, 1, tol=.02, ang=40, edge=.02); put('plastic', BLACK, G['step'], -.014, 0, **dk)
    for y, s in ((1, 1), (-1, -1)): q = B.front([(0, .505)])[0] if y > 0 else B.rear([(0, .865)])[0]; q = q + [0, .012 * y, 0]; c.solid('body', 'plate', '#dcd6d6', facing((q + A([(-.15, 0, -.075), (.15, 0, -.075), (.15, 0, .075), (-.15, 0, .075)]), A([(0, 1, 2), (0, 2, 3)])), [0, y, 0]))
    c.solid('body', 'under', '#171614', O.facing(O.grid(A([[(x, y, .27) for y in (1.95, -2.10)] for x in (-.70, .70)])), [0, 0, -1]))
    for s in (1, -1):
        for y in (AX, -AX): a = np.radians(np.linspace(-20, 200, 7)); c.solid('body', 'under', '#121211', O.facing(O.fan(np.c_[np.full(7, s * .79), y + .47 * np.cos(a), ARC + .47 * np.sin(a)]), [s, 0, 0]))
        c.solid('body', 'plastic', SATIN, O.tube([(s * .565, .27, 1.625), (s * .562, .05, 1.70), (s * .555, -1.55, 1.70), (s * .55, -1.80, 1.60)], .022, 4, caps=False), 60)
        c.solid('door_f' + ('r' if s > 0 else 'l'), 'paint', PAINT, O.rbox((.20, .09, .15), .02, (s * 1.0, .715, 1.152), n=1), 60)
    slim(c, target - 4 * 48, lambda p, s: dict(paint=1.5, glass_dark=1.2).get(s, .8), lambda p, s: 1., limit=99., log=L)
    for n, x, y in (('fr', .7875, AX), ('fl', -.7875, AX), ('rr', .7775, -AX), ('rl', -.7775, -AX)):
        s = 1 if x > 0 else -1; a = np.arange(10) * 2 * np.pi / 10 + np.pi / 10; r = lambda q, d: np.c_[np.full(10, x + s * d), y + q * np.cos(a), WR + q * np.sin(a)]; R = WR / math.cos(math.pi / 10) * .985
        c.solid('wheel_' + n, 'tyre', '#1b1b1c', O.outward(O.grid(np.stack([r(R, -.11), r(R, .10)], 1), close_u=True)), 60); c.solid('wheel_' + n, 'tyre', '#1b1b1c', O.facing(O.grid(np.stack([r(R, .10), r(.235, .112)], 1), close_u=True), [s, 0, 0]), 20); c.solid('wheel_' + n, 'alloy', '#8d9194', O.facing(O.fan(r(.235, .108)), [s, 0, 0]), 20)
    print('far', c.tris()); return c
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
    v = lambda *a: [round(float(x), 4) for x in a]; box_ = lambda n, a, b: dict(name=n, min=v(*a), max=v(*b)); seat = lambda n, x, y, z, d, foot, lean: dict(name=n, point=v(x, y, z), facing=[0, 1, 0], pose='sit', recline=lean, eye=v(x, y + .02, z + .72), door=d, footPoints=[v(x - .11, *foot), v(x + .11, *foot)], side='right' if x > 0 else 'left' if x < 0 else 'middle')
    return dict(spec=SPEC, axes='x right, y forward, z up; metres; origin on the ground midway between the axles',
        wheel=dict(radius=WR, width=SPEC['tyre_width'], tyre=SPEC['tyre'], maxSteerDegrees=36., axles=[dict(name='front', y=AX, track=SPEC['track_front'], parts=['wheel_fl', 'wheel_fr']), dict(name='rear', y=-AX, track=SPEC['track_rear'], parts=['wheel_rl', 'wheel_rr'])]),
        passengers=6, seatCount=7, seats=[seat('driver', -.372, -.10, .665, 'door_fl', (.56, .37), 20.), seat('front_right', .372, -.10, .665, 'door_fr', (.56, .37), 20.), seat('rear_left', -.43, -.96, .725, 'door_rl', (-.50, .37), 24.), seat('rear_middle', 0., -.95, .735, 'door_rr', (-.50, .39), 24.), seat('rear_right', .43, -.96, .725, 'door_rr', (-.50, .37), 24.),
            seat('third_left', -.25, -1.735, .745, 'door_rl', (-1.36, .50), 15.),
            seat('third_right', .25, -1.735, .745, 'door_rr', (-1.36, .50), 15.)],
        playerCamera=dict(seat='rear_middle', eye=v(.03, -.94, 1.32), lookAt=v(.06, 1., 1.02), fieldOfView=84),
        handholds=[dict(name='steering_left', part='steering', point=v(SW[0] - .185, SW[1], SW[2])), dict(name='steering_right', part='steering', point=v(SW[0] + .185, SW[1], SW[2])), dict(name='gear', part='gear', point=v(.004, .45, .87))] + [dict(name=f'handle_out_{n}', part=f'door_{n}', point=v((1 if n[1] == 'r' else -1) * .925, y, 1.0)) for n, y in (('fl', -.055), ('fr', -.055), ('rl', -1.03), ('rr', -1.03))] + [dict(name='tailgate_handle', part='tailgate', point=v(0, -2.35, .985))],
        lamps=lamps(c), glow=dict(radio='glow_radio', dials='glow_dials', note='every slot that begins with glow_ or lamp_ is a surface of its own to switch on and off', slots=[s for s in SLOTS if s.startswith('glow') or s.startswith('lamp')]),
        plates=[dict(part='body', point=v(*(B.front([(0, .505)])[0] + [0, .012, 0])), facing=[0, 1, 0], size=[.305, .152], text=PLATE[0]), dict(part='tailgate', point=v(*(B.rear([(0, .865)])[0] - [0, .012, 0])), facing=[0, -1, 0], size=[.305, .152], text=PLATE[0])],
        exhaust=dict(point=v(.575, -2.385, .282), direction=v(0, -1, 0)),
        collisionBoxes=[box_('lower', (-.90, -2.40, .235), (.90, 2.10, .74)), box_('nose', (-.72, 2.10, .30), (.72, 2.262, .72)), box_('hood', (-.80, 1.10, .74), (.80, 2.05, 1.03)), box_('waist', (-.885, -2.25, .74), (.885, 1.10, 1.12)), box_('cabin', (-.72, -1.98, 1.12), (.72, .62, 1.50)), box_('roof', (-.60, -1.95, 1.50), (.60, .20, 1.72))],
        crumpleZones=[dict(name='front', min=v(-.90, 1.45, .25), max=v(.90, 2.265, 1.10), depth=.45, parts=['body', 'hood']), dict(name='rear', min=v(-.90, -2.424, .25), max=v(.90, -1.95, 1.60), depth=.32, parts=['body', 'tailgate']), dict(name='left', min=v(-.913, -1.0, .30), max=v(-.72, .85, 1.10), depth=.16, parts=['door_fl', 'door_rl', 'body']), dict(name='right', min=v(.72, -1.0, .30), max=v(.913, .85, 1.10), depth=.16, parts=['door_fr', 'door_rr', 'body'])],
        limits=[60000, 6500, 750], insideAtLeast=25000, groups=dict(interior='draw only near the car or from within; in levels 1 and 2 the few interior triangles belong to the whole'), lodDistances=[18, 60, 400], removable=['cargo_box'], openByDefault=['sunroof_glass', 'sunroof_shade'])
if __name__ == '__main__':
    t = time.time(); L = [near(), middle(), far()]; print([c.tris() for c in L], round(time.time() - t, 1), 's'); write(os.path.dirname(os.path.abspath(__file__)), 'highlander', L, meta(L[0]))
    from cabin_finish import bake
    bake(os.path.dirname(os.path.abspath(__file__)))
