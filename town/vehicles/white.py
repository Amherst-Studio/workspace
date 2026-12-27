"""The white sedan of town/phone/acura as a car of the town: what fleet.py needs to pack it, with colours from the palette and no texture sheet.
The maker's lettering, badges and wheel emblems of the model, and the sticker on its rear window, are left out: car() -> arrays and meta like an out/<name>.npz.
Its seats, lamps, hinges and wheels come from acura.json; the wheels' brakes stay out, since a wheel is one turning piece in the game."""
import os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FROM = os.path.join(HERE, '..', 'phone', 'acura')
# (part, slots, lowest corner, highest corner): triangles that lie inside go. x to both sides where 'wheel'
MARKS = [('tailgate', ('chrome',), (-.17, -2.49, .77), (.48, -2.42, .93)), ('body', ('chrome', 'gloss'), (-.052, 2.28, .565), (.052, 2.345, .675)), ('steering', ('chrome',), (-.41, .25, .79), (-.33, .30, .86)),
         ('body', ('satin',), (-.08, 1.49, .76), (.12, 1.57, .785)), ('body', ('gloss',), (-.30, -1.53, 1.13), (.12, -1.40, 1.19))]
DROP = {'lens', 'clear'}                                                     # clear covers over the lamps: the lamp behind is what shines
SLOT = dict(paint='carpaint', plastic='plastic', rubber='rubber', chrome='chrome', alloy='metal', steel='metal', tyre='rubber', glass='glass', glass_dark='glass', glass_band='glass', reflector='chrome', leather='plastic', fabric='fabric', soft='plastic',
            satin='metal', wood='paint', gloss='paint', mirror='chrome', plate='paint', under='plastic', frame='plastic', lens_amber='paint', lamp_turn='paint', lamp_reverse='paint', lamp_low='lamp', lamp_high='lamp', lamp_fog='lamp', lamp_tail='lamp', lamp_brake='lamp', lens_red='lamp')
LAMP = dict(lamp_low='head', lamp_high='head', lamp_fog='head', lamp_tail='tail', lamp_brake='brake', lens_red='tail')
INTO = dict(door_fl_in='door_fl', window_fl='door_fl', door_fr_in='door_fr', window_fr='door_fr', door_rl_in='door_rl', door_rr_in='door_rr')
KEEP = ['body', 'door_fl', 'door_fr', 'door_rl', 'door_rr', 'steering', 'wheel_fr', 'wheel_fl', 'wheel_rr', 'wheel_rl']
def car():
    z = np.load(f'{FROM}/acura.npz', allow_pickle=False); m = json.load(open(f'{FROM}/acura.json')); parts, slots = [str(q) for q in z['parts']], [str(q) for q in z['slots']]; out = {}; made = sorted(set(SLOT.values())); gone = []
    for L in (0, 1, 2):
        P, N = z[f'pos{L}'].reshape(-1, 3, 3), z[f'nrm{L}'].reshape(-1, 3, 3); part, slot, color = (z[f'{k}{L}'][::3] for k in ('part', 'slot', 'color')); names, sl = np.array(parts)[part], np.array(slots)[slot]; hexes = np.array([str(q) for q in z[f'colors{L}']])[color]; lo, hi = P.min(1), P.max(1)
        off = np.isin(sl, list(DROP)) | np.char.endswith(names, '_hub') | (np.char.startswith(names, 'wheel') & (sl == 'chrome'))
        for p, which, a, b in MARKS: hit = (names == p) & np.isin(sl, which) & (lo >= a).all(1) & (hi <= b).all(1); off |= hit; gone.append(int(hit.sum()))
        bulb = (sl == 'lamp_brake') & (names == 'body'); mid = P.mean(1); red = np.zeros(len(P), bool)                       # the red cover shines with the brakes where a brake bulb is behind it
        if bulb.any():
            for s in (-1, 1): q = P[bulb & (mid[:, 0] * s > .3)].reshape(-1, 3); red |= (sl == 'lens_red') & (mid[:, 0] * s > .3) & (mid[:, [0, 2]] >= q.min(0)[[0, 2]] - .01).all(1) & (mid[:, [0, 2]] <= q.max(0)[[0, 2]] + .01).all(1) if len(q) else False
        tint = np.array(['accent' if a == 'paint' else 'brake' if r else LAMP.get(a) or '#' + ''.join('%02x' % min(255, round(int(c[i:i + 2], 16) / 12) * 12) for i in (1, 3, 5)) for a, c, r in zip(sl, hexes, red)]); k = ~off; tones = sorted(set(tint[k]))
        # The bulbs are a few millimetres wide and gone from the middle version on: the round mirrors behind the low and high beams shine with them.
        for q in m['lamps']:
            if q['kind'] in ('low', 'high') and q['part'] == 'body': bowl = (sl == 'reflector') & (np.linalg.norm(mid[:, [0, 2]] - np.array(q['point'])[[0, 2]], axis=1) < (.062 if L == 0 else .11)); sl[bowl] = 'lamp_low'; tint[bowl] = 'head'
        k = ~off; tones = sorted(set(tint[k]))
        home = np.array([INTO.get(q, q if q in KEEP else 'body') for q in names]); three = lambda v: np.repeat(np.array(v), 3)
        out |= {f'pos{L}': P[k].reshape(-1, 3), f'nrm{L}': N[k].reshape(-1, 3), f'part{L}': three([KEEP.index(q) for q in home[k]]), f'slot{L}': three([made.index(SLOT.get(q, 'plastic')) for q in sl[k]]), f'color{L}': three([tones.index(q) for q in tint[k]]), f'colors{L}': np.array(tones)}
    at = {p['name']: p for p in m['parts']}; seats = {q['name']: q for q in m['seats']}; S = at['steering']; way = lambda p: [float(q) for q in p['axis']]; one = lambda d: next(q for q in m['plates']); w = m['wheel']; half = m['spec']['width'] / 2
    body = out['pos0'][(out['part0'] == 0)]; size = dict(lo=[-half, float(body[:, 1].min()), 0.], hi=[half, float(body[:, 1].max()), m['spec']['height']])
    lamps = [dict(kind=dict(low='head').get(q['kind'], q['kind']), point=q['point']) for q in m['lamps'] if q['kind'] in ('low', 'tail', 'brake') and q['part'] == 'body']; grip = [[S['pivot'][0] + s * .185, S['pivot'][1], S['pivot'][2]] for s in (-1, 1)]; d = seats['driver']
    hinge = {n: dict(pivot=at[n]['pivot'], axis=[0., 0., -1. if n[-1] == 'l' else 1.], lim=[0, abs(at[n]['openAngle'])], kind='turn') for n in KEEP[1:5]}
    out['meta'] = dict(slots=made, parts={**{q: dict(pivot=at[q]['pivot'], axis=[1., 0., 0.], lim=None, kind='fixed') for q in KEEP}, **hinge, 'steering': dict(pivot=S['pivot'], axis=way(S), lim=[-480, 480], kind='turn')},
        lamp_colors=dict(head='head', tail='tail', brake='brake'), collision=[size], wheels=[dict(part=p, centre=at[p]['pivot'], radius=w['radius'], width=w['width']) for p in ('wheel_fr', 'wheel_fl', 'wheel_rr', 'wheel_rl')], steering=dict(part='steering', pivot=S['pivot'], axis=way(S)),
        doors=[dict(part=p, seat=s) for p, s in (('door_fl', 'driver'), ('door_fr', 'front'), ('door_rl', 'back_1'), ('door_rr', 'back_2'))], handholds=[dict(seat='driver', point=q) for q in grip], footpoints=[dict(seat='driver', point=q) for q in d['footPoints']],
        seats=[dict(name='driver', point=d['point']), dict(name='front', point=seats['front_right']['point'])], lamps=lamps, stand=dict(left=[-half - .45, d['point'][1] + .1, 0.]), colors=[dict(accent='#ecebe6', trim='#ecebe6')])
    return out, out['meta'], gone
if __name__ == '__main__': z, m, gone = car(); print('marks left out, triangles:', gone); print({k: v.shape for k, v in z.items() if k != 'meta'}, m['lamps'], m['collision'])
