"""Numbers of the boat for the motion core, out of town/phone/boat/out -> table.json and csharp/SkiffTable.cs.    python3 table.py (numpy)
Taken from the model: hull points, edge of the gunwale, masses, seats, propeller, oar blades. Set here: foam, areas, coefficients (fitted in trials.py)."""
import json, os; import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(D + '/../../phone/boat/out/boat.json')); Z = np.load(D + '/../../phone/boat/out/boat.npz')
def rim(n=9):
    """The gunwale: the highest hull places near the outer edge, at n stations a side, bow to stern."""
    m = Z['part0'] == B['part_names'].index('hull'); p = Z['pos0'][m]; alu = B['slots'].index('alu'); p = p[Z['slot0'][m] == alu]; out = []
    for y in np.linspace(1.85, -2.02, n):
        q = p[np.abs(p[:, 1] - y) < .22]; e = q[(q[:, 2] > q[:, 2].max() - .05)]; out.append([round(float(np.abs(e[:, 0]).mean()), 3), round(float(y), 3), round(float(q[:, 2].max()) - .01, 3)])
    return out
R = rim(); edge = [[-x, y, z] for x, y, z in R[::-1]] + R; T = dict(
    points=[[*h['point'], h['area'], *h['normal'], round(.35 * h['area'] ** .5, 4)] for h in B['hull_points']],
    rim=edge,                                                                          # left stern to bow, then right bow to stern; water comes in over it
    transom=B['size']['transom_height'],
    mass=[[m['kg'], *m['point']] for m in B['mass']],
    foam=[[.028, x, -1.55, .24] for x in (-.42, .42)] + [[.026, x, .0, .26] for x in (-.45, .45)] + [[.02, x, 1.2, .32] for x in (-.28, .28)],            # m3 and middle: under the three seats; the law asks for boats this small to float when swamped
    contact=[[0, 1.95, .24], [0, 1.2, .03], [0, 0, 0], [0, -1.95, .0], [.5, -1.95, .09], [-.5, -1.95, .09], [.55, .4, .12], [-.55, .4, .12]],
    keel=[[0, 1.1, .05], [0, -.2, .02], [0, -1.6, .02]],
    seats=[[s['role'], *s['point']] for s in B['seats']], stand=[[s['role'], *s['point']] for s in B['stand']],
    pivot=B['parts'][2]['pivot'], tilt_pivot=B['parts'][1]['pivot'], prop=B['propeller']['point'], oar=[[o['point'][0], o['point'][1], o['point'][2]] for o in B['oar_blades']], oar_area=B['oar_blades'][0]['area'], bow_eye=B['bow_eye'], cleats=[[.6, -1.95, .5], [-.6, -1.95, .5]],
    # resistance: pressure of the stream on the skin, skin friction, wave hump
    c_low=.10, c_plane=1.4, v_plane=[1.6, 4.2], c_damp=1.1, cf=.0036, hump=.042, hump_bow=.5, v_hump=2.9, w_hump=1.1,
    keel_area=.055, keel_lift=1.7, keel_drag=2.0,
    # outboard: 6 hp at 5,500 a minute, 2.08 : 1, propeller 7.7 x 8 inches
    torque=[[0, 6.0], [2000, 7.4], [3500, 7.95], [4500, 8.0], [5500, 7.77], [6000, 6.6], [6300, 0.]], gear=2.08, gear_eff=.95, prop_d=.1956, prop_pitch=.2032, kt0=.416, j0=1.14, kq0=.060, jq=1.527, inertia=.010, idle=900., skeg=.032, skeg_lift=2.6, leg_drag=.0040,
    # people: one stroke of the oars pushes the blade at most oar_v against the water with at most oar_f a side
    oar_v=3.6, oar_f=125., oar_cd=1.3, oar_rate=[.28, .17], oar_drive=.42, paddle_v=2.6, paddle_f=95., paddle_area=.045, paddle_rate=[.45, .3],
    wind_side=1.55, wind_front=.85, wind_cd=1.05, added=[.35, .06, .9], added_spin=[1.1, .8, .5], hull_spin=[1.55, .34, 1.7])
def cs():
    n = lambda v: f'{float(v):.6g}f'; name = lambda k: ''.join(w.capitalize() for w in k.split('_')); o = ['// Written by ../table.py out of town/phone/boat/out: do not edit.', 'namespace Amherst.Lake {', '    public static class SkiffTable {']
    for k, v in T.items():
        if k in ('seats', 'stand'): o += [f'        public static readonly float[] {name(k)}{w[0].capitalize()}={{{",".join(n(x) for x in w[1:])}}};' for w in v]
        elif not isinstance(v, list): o.append(f'        public const float {name(k)}={n(v)};')
        elif isinstance(v[0], (list, tuple)): o.append(f'        public static readonly float[,] {name(k)}={{' + ','.join('{' + ','.join(n(x) for x in r) + '}' for r in v) + '};')
        else: o.append(f'        public static readonly float[] {name(k)}={{{",".join(n(x) for x in v)}}};')
    open(D + '/csharp/SkiffTable.cs', 'w').write('\n'.join(o + ['    }', '}', '']))
if __name__ == '__main__':
    cs();     json.dump(T, open(D + '/table.json', 'w'), indent=0); print('rim', R)
