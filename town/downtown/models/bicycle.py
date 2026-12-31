"""A parked bicycle, wheels along X, leaning a little; role 'accent' is the frame colour."""
from _parts import *
NAME = 'bicycle'; KIND = 'prop'; LIE = True
def wheel(m, x, lod=0, bent=0):
    r = .335; n = 6 if lod else 14; T = lambda a, q, y: (x + q * math.cos(a), y + bent * math.sin(a) * q, r + q * math.sin(a))
    for i in range(n):
        a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n
        if lod: both(m, [T(a, r - .05, 0), T(a, r, 0), T(b, r, 0), T(b, r - .05, 0)], 'metal', '#222324'); continue
        for f in (1, -1): q = [T(a, r - .035, -.014 * f), T(a, r, -.006 * f), T(b, r, -.006 * f), T(b, r - .035, -.014 * f)]; m.poly(q if f > 0 else q[::-1], 'metal', '#1e1f20')
        m.poly([T(a, r, -.006), T(a, r, .006), T(b, r, .006), T(b, r, -.006)][::-1] if 0 else [T(a, r, -.006), T(b, r, -.006), T(b, r, .006), T(a, r, .006)][::-1], 'metal', '#1e1f20')
    if not lod:
        for i in range(7): a = 6.2832 * i / 7; both(m, [T(a, .02, 0), T(a, r - .035, 0), T(a + .03, r - .035, 0)], 'metal', '#b9bcbd')
def frame(m, c='accent', lod=0):
    P = dict(bb=(-.08, 0, .28), rear=(-.52, 0, .335), seat=(-.24, 0, .8), head=(.33, 0, .82), low=(.36, 0, .68), front=(.5, 0, .335))
    for a, b in (('bb', 'seat'), ('seat', 'head'), ('bb', 'low'), ('head', 'front')): beam(m, P[a], P[b], .032, .032, 'metal', c, False) if lod else rod(m, P[a], P[b], .017, c, 6)
    if lod: return
    for s in (-.04, .04): rod(m, P['bb'], (P['rear'][0], s, P['rear'][2]), .009, c, 4); rod(m, P['seat'], (P['rear'][0], s, P['rear'][2]), .008, c, 4)
    rod(m, P['seat'], (-.27, 0, .93), .013, STEEL); plate(m, [(-.4, -.07, .93), (-.13, -.02, .935), (-.13, .02, .935), (-.4, .07, .93)], .04, 'paint', '#1b1c1d')
    rod(m, P['head'], (.31, 0, .98), .013, STEEL); rod(m, (.31, -.27, 1.0), (.31, .27, 1.0), .013, '#2a2b2c', 6, caps=True); rod(m, (-.08, -.1, .28), (-.08, .1, .28), .012, STEEL); disc(m, -.08, 0, .28, .01, STEEL, 3)
    both(m, [(-.08 + .09 * math.cos(a), -.045, .28 + .09 * math.sin(a)) for a in [k * 6.2832 / 10 for k in range(10)]], 'metal', '#33363a'); rod(m, (-.08, -.09, .28), (.06, -.09, .2), .009, STEEL, 4); rod(m, (-.08, .09, .28), (-.22, .09, .36), .009, STEEL, 4)
def lod0(m):
    frame(m)
    wheel(m, -.52)
    wheel(m, .5)
    # Spoke hubs and the two pedals at opposite ends of the crank.
    m.tube((-.52, -.048, .335), (-.52, .048, .335), .027, n=5, slot='metal', color=STEEL)
    m.tube((.5, -.029, .335), (.5, .029, .335), .026, n=5, slot='metal', color=GALV)
    m.box(.018, .102, -.167, -.081, .188, .212, 'paint', BLACK)
    m.box(-.262, -.178, .081, .167, .348, .372, 'paint', BLACK)

def lod1(m): frame(m, 'accent', 1); m.box(-.4, -.13, -.05, .05, .92, .96, 'paint', '#1b1c1d', 'd'); [both(m, [(x + .33 * math.cos(a), 0, .335 + .33 * math.sin(a)) for a in [k * 6.2832 / 6 for k in range(6)]], 'metal', '#3a3c3e') for x in (-.52, .5)]
