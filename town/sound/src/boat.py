"""The lake and the little boat on it: hull, water, recoil start, oars, trailer and dock, frogs, peepers,
loons and fish. The outboard itself is computed live in C#; this is everything around it."""
import numpy as np
from snd import SR, rng, db, curve, noise, ring, grains, poisson, spread, slow, bump, rough, trim, room, eq
from vehicles import hit, burst, TIN
from places import bubbles, caller

# the skiff: 2.5 mm riveted aluminium, one drum for every sound that strikes it
_h = rng('boat/hull')
HULL = spread(_h, 64, 700, 22)
HULL_TAU = _h.uniform(0.04, 0.12, 22) * (HULL / 200) ** -0.2
HULL_A = (HULL / 150) ** -0.3 * _h.uniform(0.4, 1.0, 22) / 3
WOOD = [(90, 190, 4, 0, 40), (230, 520, 7, -2, 24), (600, 1500, 8, -9, 11), (1800, 3800, 8, -17, 4)]


def hull(n, t, a, r, out, wrap=False, attack=0.0015, short=1.0):
    """The sheet struck at times t with strengths a: every blow finds the modes a little differently."""
    t, a = np.atleast_1d(t).astype(float), np.atleast_1d(a).astype(float)
    k = len(HULL)
    amp = (a[:, None] * HULL_A[None, :] * r.gamma(2, 0.5, (len(t), k))).ravel()
    return grains(n, np.repeat(t, k), np.tile(HULL, len(t)) * np.exp(r.normal(0, 0.008, amp.size)), np.tile(HULL_TAU, len(t)) * short, amp,
                  wrap=wrap, attack=attack, phase=r.uniform(-0.6, 0.6, amp.size), out=out)


def puff(out, t0, rise, fall, pts, r, a=1.0, hz=60, wrap=True):
    """One lump of water or air: shaped noise that swells and dies, laid anywhere on the ring."""
    m = int((rise + fall) * SR) + 2
    w = a * noise(m, curve(pts), r) * bump(m, 0, rise, 0, fall) * rough(m, hz, r, 1.0)
    i = int(t0 * SR) + np.arange(m)
    if wrap:
        np.add.at(out, i % len(out), w)
    else:
        ok = (i >= 0) & (i < len(out))
        out[i[ok]] += w[ok]
    return out


def drops(n, t0, count, spreadt, r, lo, hi, a, out, wrap=True, ms=1.0):
    """A handful of drops or small bubbles falling after t0."""
    t = t0 + r.gamma(1.4, spreadt, count)
    f = spread(r, lo, hi, count)
    return grains(n, t % (n / SR) if wrap else t, f, ms * 9 / f, a * r.gamma(0.7, 1, count), wrap=wrap, bend=0.08, attack=0.8 / f, out=out)


def gulp(n, t0, f, a, r, out, wrap=True):
    """A pocket of air shut in under a hollow: one low bubble whose pitch jumps up as it closes."""
    return grains(n, [t0, t0 + 0.03 + 0.03 * r.random()], [f, f * r.uniform(1.4, 1.9)], [7 / f, 5 / f], [a, 0.5 * a], wrap=wrap, bend=[0.09, 0.14], attack=0.006, out=out)


def stick(n, t0, d, rate0, rate1, modes, r, a=1.0, out=None, jit=0.33):
    """Stick and slip: a creak is a string of tiny jumps, each ringing the thing that rubs."""
    k = [0.0]
    while k[-1] < d:
        w = k[-1] / d
        k.append(k[-1] + np.exp(r.normal(0, jit)) / (rate0 + (rate1 - rate0) * w))
    k = np.array(k[:-1])
    env = a * np.sin(np.pi * np.clip(k / d * 0.9 + 0.05, 0, 1)) ** 0.7 * r.gamma(5, 0.2, len(k))
    out = np.zeros(n) if out is None else out
    for f, ms, g in modes:
        grains(n, t0 + k, f * (1 + 0.025 * r.standard_normal(len(k))), ms / 1000, env * db(g), attack=0.0004, out=out)
    return out


def seam(x):
    """Turn the ring so that it is cut where the 50 ms on both sides are about as loud (the loop is the same)."""
    m = int(0.05 * SR)
    c = np.concatenate([[0], np.cumsum(np.concatenate([x[-m:], x, x[:m]]) ** 2)])
    i = np.arange(0, len(x), 48)
    d = np.abs(10 * np.log10((c[i + 2 * m] - c[i + m] + 1e-20) / (c[i + m] - c[i] + 1e-20)))
    ok = i[d < 0.8]
    return np.roll(x, -int(ok[0] if len(ok) else i[d.argmin()]))


# ---------- the boat ----------
def lap(r, seconds=9):
    """At rest: wavelets strike the thin chine and trap air under it, and the empty hull booms softly."""
    n = int(SR * seconds)
    x = 0.022 * noise(n, curve([(120, -12), (500, 0), (2000, -8), (8000, -28)]), r) * slow(n, 1.5, r, 0.3, 1)
    t = r.uniform(0, 0.4)
    while t < seconds - 0.15:
        a = db(r.normal(0, 3.5))
        kind = r.random()
        hull(n, t, 0.17 * a * (1.4 if kind < 0.5 else 0.6), r, x, True, 0.006)
        puff(x, t - 0.02, 0.03, r.uniform(0.1, 0.3), [(150, -10), (600, 0), (2200, -7), (7000, -24)], r, 0.07 * a)
        if kind > 0.35:
            for k in range(r.integers(1, 4)):
                gulp(n, (t + 0.04 + k * r.uniform(0.06, 0.16)) % seconds, r.uniform(150, 430), 0.3 * a, r, x)
        drops(n, t + 0.05, int(r.poisson(9)), 0.08, r, 600, 2600, 0.07 * a, x)
        t += r.gamma(3, 0.24) + 0.1
    return x


def wash(r, seconds=6):
    """Under way: water torn along the sheet, a steady rush full of small bubbles, the hull humming low."""
    n = int(SR * seconds)
    x = noise(n, curve([(80, -12), (250, -4), (700, 0), (2000, -3), (5000, -9), (12000, -22)]), r) * slow(n, 2.5, r, 0.75, 1) * slow(n, 17, r, 0.75, 1)
    x += 0.35 * noise(n, curve([(50, -10), (110, 0), (260, -3), (700, -22)]), r) * slow(n, 5, r, 0.5, 1)
    bubbles(n, seconds, 500, r, 600, 4200, x, 0.45, slow(n, 3, r, 0.4, 1))
    return bubbles(n, seconds, 40, r, 250, 700, x, 0.8)


def spray(r, seconds=6):
    """Sheets of water thrown off the chine falling back: thousands of drops, arriving in clumps."""
    n = int(SR * seconds)
    x = 0.13 * noise(n, curve([(400, -20), (1500, -7), (4000, 0), (9000, -3), (16000, -16)]), r) * slow(n, 1.5, r, 0.4, 1)
    t = 0.0
    while t < seconds - 0.2:
        a = db(r.normal(0, 3))
        puff(x, t, r.uniform(0.06, 0.18), r.uniform(0.2, 0.55), [(500, -22), (1800, -7), (4500, 0), (9000, -3), (15000, -14)], r, 0.45 * a, 90)
        m = r.poisson(260)
        tt = (t + 0.05 + r.gamma(3, 0.06, m)) % seconds
        grains(n, tt, spread(r, 1800, 9000, m), spread(r, 0.0003, 0.002, m), 0.5 * a * r.gamma(0.5, 1, m), wrap=True, out=x)
        drops(n, t + 0.25, int(r.poisson(12)), 0.08, r, 900, 3000, 0.18 * a, x)
        t += r.gamma(4, 0.1) + 0.12
    return x


def prop_air(r, seconds=3):
    """Ventilation: three blades at 38 turns a second chop air and water, 114 slaps a second, spluttering."""
    n = int(SR * seconds)
    ph = np.arange(n) / SR * 114
    chop = (0.5 + 0.5 * np.cos(2 * np.pi * ph)) ** 3
    once = 1 + 0.25 * np.sin(2 * np.pi * ph / 3)             # one blade is never quite like the others
    splut = slow(n, 7, r, 0.25, 1) * slow(n, 18, r, 0.45, 1)
    x = noise(n, curve([(90, -10), (250, 0), (900, -2), (2500, -8), (8000, -20)]), r) * (0.15 + 2.0 * chop * once) * splut
    x += 0.4 * noise(n, curve([(700, -20), (2500, -3), (6000, 0), (14000, -12)]), r) * (0.5 + chop) * slow(n, 9, r, 0.3, 1)
    t = np.arange(int(114 * seconds)) / 114
    e = splut[(t * SR).astype(int)]
    for f, a in ((114, 0.5), (228, 0.35), (342, 0.2)):
        x += a * np.sin(2 * np.pi * f * np.arange(n) / SR + f) * splut
    hull(n, t[::3], 0.08 * e[::3], r, x, True, short=0.5)
    for t0 in poisson(5, seconds, r):
        gulp(n, t0, r.uniform(180, 600), 1.0, r, x)
    return bubbles(n, seconds, 120, r, 500, 3000, x, 0.7, splut)


def keel(r, seconds=4):
    """Keel dragged over gravel or a ramp: the sheet sticks and slips, stones grate, the whole hull sounds."""
    n = int(SR * seconds)
    x = np.zeros(n)
    k = np.cumsum(r.gamma(3, 1 / 270, int(seconds * 130)))
    k = k[k < seconds]
    env = slow(n, 4, r, 0.3, 1)
    a = env[(k * SR).astype(int)] * r.gamma(0.8, 1, len(k))
    hull(n, k, 0.11 * a, r, x, True, short=0.6)
    for f in np.concatenate([spread(r, 750, 1700, 5), spread(r, 2000, 4500, 5)]):
        pick = r.random(len(k)) < 0.5
        grains(n, k[pick], f * (1 + 0.012 * r.standard_normal(pick.sum())), 0.014, (0.09 if f < 1800 else 0.04) * a[pick], wrap=True, out=x)
    t = poisson(420, seconds, r)
    grains(n, t, spread(r, 800, 6000, len(t)), spread(r, 0.0004, 0.003, len(t)), 0.25 * r.gamma(0.5, 1.2, len(t)) * env[(t * SR).astype(int)], wrap=True, out=x)
    return x + 0.12 * noise(n, curve([(200, -12), (800, 0), (2500, -3), (8000, -18)]), r) * env * slow(n, 25, r, 0.3, 1)


def trailer(r, seconds=4):
    """An empty trailer jolting down a rough ramp: safety chains, loose bunks, thin steel rattling."""
    n = int(SR * seconds)
    x = 0.07 * noise(n, curve([(40, -6), (100, 0), (400, -8), (1500, -18), (6000, -34)]), r) * slow(n, 6, r, 0.4, 1)
    for t0 in (np.arange(11) + r.uniform(-0.3, 0.3, 11)) * seconds / 11:
        a = db(r.normal(0, 3))
        t0 %= seconds
        for f, tau, g, m in ((spread(r, 80, 180, 3), 0.045, 0.16, 1), (spread(r, 250, 700, 5), 0.028, 0.17, 1), (spread(r, 700, 2500, 6), 0.025, 0.13, 1)):
            grains(n, t0 + r.uniform(0, 0.004, len(f)), f, tau, g * a, wrap=True, attack=0.001, out=x)
        for k in range(r.integers(8, 22)):                                 # the chain goes on swinging
            tk = (t0 + r.gamma(1.3, 0.07)) % seconds
            f = spread(r, 1400, 6500, 4)
            grains(n, tk, f, r.uniform(0.004, 0.02), 0.14 * a * r.gamma(1.5, 0.6, 4), wrap=True, out=x)
    return x


# ---------- the shore ----------
def calm(r, seconds=9):
    """Almost no wind: now and then a wavelet a finger high licks gravel and roots."""
    n = int(SR * seconds)
    x = 0.006 * noise(n, curve([(100, -6), (400, 0), (1500, -12), (6000, -30)]), r) * slow(n, 0.5, r, 0.4, 1)
    t = r.uniform(0, 0.8)
    while t < seconds - 0.3:
        a = db(r.normal(0, 3))
        puff(x, t, r.uniform(0.15, 0.35), r.uniform(0.35, 0.7), [(200, -16), (700, -3), (1600, 0), (4000, -9), (10000, -24)], r, 0.04 * a, 30)
        drops(n, t + 0.12, int(r.poisson(16)), 0.11, r, 500, 2800, 0.09 * a, x)
        if r.random() < 0.5:
            gulp(n, (t + 0.2) % seconds, r.uniform(350, 800), 0.16 * a, r, x)
        t += r.uniform(0.8, 2.1)
    return x


def windy(r, seconds=9):
    """Waves of a hand's height or two breaking on stones: a slap, a crest of foam, water draining back."""
    n = int(SR * seconds)
    x = 0.09 * noise(n, curve([(100, -8), (400, 0), (1500, -3), (5000, -10), (12000, -24)]), r) * slow(n, 1.0, r, 0.5, 1)
    t = r.uniform(0, 0.3)
    while t < seconds - 0.2:
        a = db(r.normal(0, 2.5))
        puff(x, t, r.uniform(0.07, 0.2), r.uniform(0.35, 0.65), [(150, -10), (500, -2), (1400, 0), (4000, -5), (9000, -14), (15000, -24)], r, 0.55 * a, 45)
        puff(x, t + 0.3, 0.2, 0.6, [(800, -18), (3000, 0), (7000, -4), (14000, -18)], r, 0.16 * a, 120)
        bubbles_t = int(r.poisson(70))
        drops(n, t + 0.08, bubbles_t, 0.12, r, 380, 3200, 0.19 * a, x)
        for k in range(r.integers(1, 3)):
            gulp(n, (t + r.uniform(0.02, 0.3)) % seconds, r.uniform(160, 420), 0.7 * a, r, x)
        t += r.uniform(0.5, 1.1)
    return x


def dock(r, seconds=9):
    """Under the planks: water gulps between the posts and slaps the boards, hollow with almost no hiss."""
    n = int(SR * seconds)
    x = 0.012 * noise(n, curve([(80, -6), (300, 0), (900, -12), (4000, -30)]), r) * slow(n, 1.2, r, 0.3, 1)
    t = r.uniform(0, 0.3)
    while t < seconds - 0.15:
        a = db(r.normal(0, 3))
        if r.random() < 0.4:
            puff(x, t, 0.006, 0.09, [(150, -8), (500, 0), (1500, -6), (5000, -18), (12000, -32)], r, 0.22 * a)
            for lo, hi, m, g, ms in WOOD:
                grains(n, t, spread(r, lo, hi, m), ms / 1000, 0.22 * a * db(g) * r.gamma(2, 0.5, m) / np.sqrt(m) * 1.6, wrap=True, attack=0.001, out=x)
            drops(n, t + 0.06, int(r.poisson(6)), 0.09, r, 700, 2400, 0.08 * a, x)
        else:
            for k in range(r.integers(1, 4)):
                gulp(n, (t + k * r.uniform(0.07, 0.2)) % seconds, r.uniform(120, 480), 0.4 * a, r, x)
        t += r.gamma(3, 0.18) + 0.08
    return room(x, 0.25, r, 0.3, 1800, wrap=True, pre=0.004)


def whistle(n, t0, f0, d, a, r, out, wrap=False, rise=0.09):
    """A spring peeper: the throat sac gives one clear note that climbs a little."""
    m = int(d * SR)
    u = np.arange(m) / m
    f = f0 * (1 + rise * (u ** 0.8 - 0.5))
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.clip(u / 0.12, 0, 1) ** 1.5 * np.clip((1 - u) / 0.25, 0, 1) * (0.75 + 0.25 * u)
    w = a * e * (np.sin(ph) + 0.018 * np.sin(2 * ph) + 0.006 * np.sin(3 * ph))
    i = int(t0 * SR) + np.arange(m)
    if wrap:
        np.add.at(out, i % n, w)
    else:
        out[i[i < n]] += w[i < n]
    return out


def peepers(r, seconds=8):
    """Some thirty tiny frogs round a spring pool, each on its own beat of about a second, near and far."""
    n = int(SR * seconds)
    near, far = np.zeros(n), np.zeros(n)
    for k in range(30):
        d = r.uniform(0, 1) ** 0.5 if k > 2 else 0.05
        f = r.uniform(2800, 3080)
        count = int(round(seconds / r.uniform(0.85, 1.35)))
        t0 = r.uniform(0, seconds)
        for c in range(count):
            t = (t0 + c * seconds / count + r.normal(0, 0.05)) % seconds
            whistle(n, t, f * np.exp(r.normal(0, 0.006)), r.uniform(0.12, 0.18), db(-22 * d + r.normal(0, 1)), r, far if d > 0.5 else near, True)
    return room(near, 0.5, r, 0.15, 5000, wrap=True, pre=0.01) + room(far, 1.1, r, 0.5, 3500, wrap=True, pre=0.03)


def frogs(r, seconds=10):
    """Summer night: green frogs twang like a slack banjo string; two bullfrogs far off answer 'rum'."""
    n = int(SR * seconds)
    x = np.zeros(n)
    for k in range(5):
        f = spread(r, 215, 390, 1)[0]
        a = db(-10 * r.random())
        for t in (r.uniform(0, seconds) + np.arange(3) * seconds / 3 + r.normal(0, 0.5, 3)) % seconds:
            h = np.arange(1, 9)
            amp = a * np.array([1, .8, .65, .4, .3, .2, .13, .09]) * r.uniform(0.8, 1.2, 8)
            grains(n, t, f * h * (1 + 0.002 * h * h), 0.09 / h ** 0.6, amp * 0.6, wrap=True, bend=-0.035, attack=0.002, out=x)
    b = np.zeros(n)
    for k, base in enumerate((98, 116)):
        m = r.integers(3, 6)
        start = (1.0 + 4.8 * k + r.uniform(0, 0.8))
        notes = [(0.02 + i * 1.05, r.uniform(0.6, 0.75), base * 1.04, base * 0.96, 1.0 if i else 0.7) for i in range(m)]
        y = caller(int(SR * (m * 1.05 + 0.5)), notes, [(200, 70, 0), (420, 160, -8), (1350, 350, -15)], r, 0.1)
        np.add.at(b, (int(start * SR) + np.arange(len(y))) % n, y * (0.8 if k else 1.0))
    b = ring(b, curve([(70, -8), (130, 0), (600, -3), (1500, -12), (4000, -36)]))
    x += 0.75 * b * np.sqrt(np.mean(x * x)) / (np.sqrt(np.mean(b * b)) + 1e-9)
    x = room(x, 1.2, r, 0.3, 2500, wrap=True, pre=0.03)
    return x + 0.004 * noise(n, curve([(100, -6), (500, 0), (3000, -10), (9000, -18)]), r)


# ---------- single sounds ----------
def chuff(n, t0, a, r, x):
    """One compression or firing of the single cylinder: a soft thump and a puff from the exhaust."""
    grains(n, [t0] * 3, [r.uniform(62, 80), r.uniform(120, 160), r.uniform(230, 300)], [0.028, 0.018, 0.01], a * np.array([0.45, 0.45, 0.35]), attack=0.003, out=x)
    puff(x, t0, 0.006, 0.07, [(100, -6), (350, 0), (1200, -8), (5000, -24)], r, 0.2 * a, wrap=False)
    return hit(n, t0, [(900, 3000, 5, -16, 5)], r, 0.5 * a, x)


def start(r, i=0):
    """Recoil starter: the rope whirs out, pawls tick, each compression comes slower; it coughs, the third catches."""
    n = int(SR * 1.9)
    x = burst(n, 0.02, 0.06, 0.1, 0.28, [(200, -14), (900, 0), (2800, -4), (8000, -20)], r, 0.12, 140)
    k = 0.02 + np.cumsum(1 / np.linspace(48, 17, 17))
    k = k[k < 0.5]
    for t in k:
        hit(n, t, [(1500, 4500, 4, -10, 3), (600, 1200, 2, -14, 5)], r, 0.9, x)
    t, gap = 0.06, r.uniform(0.085, 0.1)
    while t < (0.55 if i == 2 else 0.8):
        chuff(n, t, 0.8 - 0.25 * t, r, x)
        hull(n, t, 0.05, r, x, short=0.6)
        t += gap
        gap *= 1.2
    if i < 2:
        for j in range(1 + i):                                  # it coughs and dies
            tc = t + 0.02 + 0.2 * j
            chuff(n, tc, 1.5 - 0.5 * j, r, x)
            puff(x, tc, 0.004, 0.16, [(150, -4), (500, 0), (2000, -9), (7000, -24)], r, 0.3 * (1 - 0.3 * j), 90, False)
        chuff(n, tc + 0.2, 0.35, r, x)
        hit(n, tc + 0.42, [(300, 900, 6, -6, 14), (1500, 4000, 6, -10, 6)], r, 0.35, x)       # handle home
    else:
        t, gap, a = t + 0.01, 0.13, 1.4
        while t < 1.86:
            chuff(n, t, a, r, x)
            hull(n, t, 0.05 * a, r, x, short=0.6)
            t += gap * np.exp(r.normal(0, 0.05 * gap / 0.1))
            gap = max(0.042, gap * 0.87)
            a = max(0.9, a * 0.95)
        x[-1500:] *= np.linspace(1, 0.15, 1500)
    return x


def stop(r):
    """The ignition goes: two or three last chuffs bubble under water, then the exhaust swallows a gulp."""
    n = int(SR * 0.8)
    x = np.zeros(n)
    t = 0.01
    for k in range(r.integers(2, 4)):
        a = 1 - 0.2 * k
        chuff(n, t, 0.8 * a, r, x)
        drops(n, t + 0.01, 22, 0.02, r, 160, 800, 0.22 * a, x, False, 1.2)
        hull(n, t, 0.07 * a, r, x, short=0.6)
        t += 0.1 + 0.05 * k + 0.02 * r.random()
    x = eq(x, curve([(100, 0), (600, -2), (2000, -15), (8000, -34)]))
    gulp(n, t + 0.04, r.uniform(150, 220), 0.9, r, x, False)
    return drops(n, t + 0.1, 8, 0.05, r, 500, 1500, 0.1, x, False)


def slap(r):
    """The flat bottom lands on a wave at speed: a crack of water, the whole sheet booms, spray after."""
    n = int(SR * 0.6)
    x = burst(n, 0.004, 0.0015, 0.008, 0.06, [(80, -6), (400, 0), (2500, -2), (8000, -10), (15000, -20)], r, 1.3, 500)
    hull(n, 0.005, 2.3 * db(r.normal(0, 1.5)), r, x, attack=0.0006, short=0.9)
    hit(n, 0.006, [(800, 2200, 10, -6, 12), (2500, 6000, 10, -12, 5)], r, 1.1, x)
    t = r.uniform(0.06, 0.13)
    x += burst(n, t, 0.04, 0.02, 0.3, [(400, -18), (1500, -5), (4500, 0), (10000, -7), (16000, -20)], r, 0.13, 80)
    return drops(n, t + 0.05, int(r.poisson(45)), 0.06, r, 900, 5000, 0.12, x, False)


def bump_dock(r):
    """Gunwale against the dock: the plank gives a dull knock, the sheet rings shortly."""
    n = int(SR * 0.7)
    x = hit(n, 0.005, WOOD, r, 1.0, attack=0.0015)
    hull(n, 0.006, 0.8, r, x, short=0.7)
    hit(n, 0.006, TIN, r, 0.16, x)
    if r.random() < 0.6:
        t = 0.09 + 0.08 * r.random()
        hit(n, t, WOOD, r, 0.25, x)
        hull(n, t, 0.2, r, x, short=0.6)
    return x


def oar(r):
    """One stroke: the blade dips, pulls a swirl with bubbles, the oarlock creaks, the blade drips."""
    n = int(SR * 1.3)
    x = burst(n, 0.02, 0.02, 0.01, 0.14, [(200, -10), (900, 0), (3500, -7), (10000, -22)], r, 0.11, 90)
    gulp(n, 0.05, r.uniform(260, 420), 0.35, r, x, False)
    x += burst(n, 0.1, 0.2, 0.15, 0.3, [(100, -12), (300, 0), (900, -3), (2500, -16), (8000, -34)], r, 0.09, 22)
    drops(n, 0.12, 55, 0.11, r, 350, 1800, 0.08, x, False)
    stick(n, r.uniform(0.2, 0.35), r.uniform(0.2, 0.3), 55, 90, [(spread(r, 420, 560, 1)[0], 9, 0), (spread(r, 1100, 1500, 1)[0], 5, -5), (2600, 2, -12)], r, 0.11, x)
    hit(n, 0.19, [(120, 300, 4, 0, 20), (700, 1600, 4, -8, 8)], r, 0.12, x)
    x += burst(n, 0.68, 0.03, 0.02, 0.2, [(500, -16), (2000, 0), (7000, -10)], r, 0.03, 60)
    return drops(n, 0.74, 16, 0.14, r, 1100, 3600, 0.12, x, False)


def winch(r):
    """Trailer winch: the pawl drops over every tooth while the strap takes up and creaks."""
    n = int(SR * 1.6)
    x = np.zeros(n)
    t = 0.01
    while t < 1.5:
        hit(n, t, [(1400, 2600, 4, 0, 8), (3200, 7000, 5, -6, 3), (400, 900, 3, -8, 12)], r, 0.55 * db(r.normal(0, 1.5)), x)
        t += r.uniform(0.075, 0.1) * (1 + 1.2 * (t / 1.5) ** 2) + (0.14 if r.random() < 0.08 else 0)
    for t0 in (0.35, 1.0):
        stick(n, t0 + r.uniform(-0.08, 0.08), r.uniform(0.25, 0.4), 45, 110, [(r.uniform(350, 500), 8, 0), (r.uniform(900, 1300), 5, -4)], r, 0.13, x)
    return x


def launch(r):
    """The hull slides off the carpeted bunks, faster and faster, and settles with one broad low splash."""
    n = int(SR * 2.2)
    x = burst(n, 0.02, 0.6, 0.35, 0.12, [(100, -8), (300, 0), (1200, -6), (4000, -18), (10000, -32)], r, 0.09, 45)
    k = 0.04 + np.cumsum(1 / np.linspace(25, 110, 80))
    k = k[k < 1.05]
    hull(n, k, 0.09 * (0.3 + k) * r.gamma(1.5, 0.7, len(k)), r, x, short=0.7)
    t = 1.12 + 0.05 * r.random()
    hull(n, t, 1.1, r, x, attack=0.008)
    x += burst(n, t - 0.02, 0.05, 0.05, 0.6, [(60, -6), (200, 0), (900, -3), (3000, -9), (10000, -22)], r, 0.28, 30)
    x += burst(n, t + 0.1, 0.1, 0.1, 0.55, [(600, -18), (2500, 0), (8000, -6), (15000, -20)], r, 0.06, 90)
    drops(n, t + 0.05, 90, 0.13, r, 300, 3000, 0.11, x, False)
    gulp(n, t + 0.25, r.uniform(130, 200), 0.5, r, x, False)
    return x


def rope(r):
    """A mooring line comes taut: fibres creak round the cleat, then the boat brings up with a small thud."""
    n = int(SR * 0.9)
    x = stick(n, 0.02, r.uniform(0.45, 0.7), r.uniform(25, 45), r.uniform(80, 150),
              [(r.uniform(300, 480), 7, 0), (r.uniform(700, 1100), 4, -3), (r.uniform(1800, 2800), 2, -9)], r, 0.5)
    x += burst(n, 0.02, 0.2, 0.15, 0.2, [(500, -16), (2000, 0), (6000, -10)], r, 0.012, 120)
    hit(n, r.uniform(0.5, 0.68), [(90, 220, 4, 0, 30), (400, 900, 4, -9, 12)], r, 0.3, x)
    return x


def dock_creak(r):
    """A floating dock shifts: a joint groans, then a post knocks in its ring."""
    n = int(SR * 1.1)
    x = stick(n, 0.02, r.uniform(0.45, 0.75), r.uniform(18, 40), r.uniform(45, 100),
              [(r.uniform(170, 300), 14, 0), (r.uniform(420, 700), 9, -3), (r.uniform(1100, 1900), 4, -10)], r, 0.45)
    t = r.uniform(0.55, 0.85)
    hit(n, t, WOOD, r, 0.5, x, 0.002)
    puff(x, t, 0.02, 0.15, [(200, -8), (600, 0), (2500, -14)], r, 0.025, wrap=False)
    return x


def peeper(r):
    """A lone autumn peeper: one or two whistles from the dry woods."""
    n = int(SR * 0.5)
    x = np.zeros(n)
    f, d = r.uniform(2750, 3050), r.uniform(0.11, 0.17)
    whistle(n, 0.01, f, d, 1.0, r, x, rise=r.uniform(0.07, 0.13))
    if r.random() < 0.5:
        whistle(n, 0.02 + d + r.uniform(0.04, 0.1), f * r.uniform(0.98, 1.02), d * 0.8, 0.7, r, x)
    return room(x, 0.25, r, 0.12, 5000)[:n]


def voice(f, e, harm):
    """A tone from a pitch line and a loudness line, with a few weak harmonics."""
    ph = 2 * np.pi * np.cumsum(f) / SR
    return e * sum(a * np.sin(k * ph) for k, a in enumerate(harm, 1))


def far_shore(x, seconds, r):
    """Open water: a soft long tail and the same call coming back off the trees across the lake."""
    n = int(SR * seconds)
    y = np.zeros(n)
    y[:len(x)] = x
    d = int(SR * r.uniform(0.48, 0.62))
    echo = eq(y, curve([(300, -6), (700, 0), (1500, -3), (4000, -18)]))
    y[d:] += 0.2 * echo[:n - d]
    y = room(y, 1.8, r, 0.28, 3000, pre=0.05)[:n]
    y[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR)) ** 1.5
    return y


def loon_wail(r):
    """The long call: a flute note that jumps up, holds, and falls back (oo-OOO-oo)."""
    lo, hi = r.uniform(680, 730), r.uniform(1090, 1200)
    a, b = r.uniform(0.4, 0.5), r.uniform(1.3, 1.5)
    T = b + 0.4
    t = np.arange(int(T * SR)) / SR
    f = np.interp(t, [0, 0.1, a, a + 0.09, a + 0.25, b, b + 0.12, T], [lo * 0.93, lo, lo * 1.02, hi * 0.98, hi, hi * 0.99, lo * 1.04, lo * 0.94])
    f *= 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - a - 0.3) * 2, 0, 1)
    e = np.interp(t, [0, 0.14, a, a + 0.12, b, b + 0.15, T], [0, 0.5, 0.55, 1.0, 0.85, 0.45, 0])
    x = voice(f, e, (1.0, 0.09, 0.035)) + 0.012 * e * noise(len(t), curve([(400, -20), (1100, 0), (3000, -18)]), r)
    return far_shore(x, 2.6, r)


def loon_tremolo(r):
    """The laugh: the pitch and breath shake about ten times a second between two notes."""
    T = r.uniform(0.95, 1.05)
    t = np.arange(int(T * SR)) / SR
    rate, mid = r.uniform(8.5, 11.5), r.uniform(1080, 1160)
    ph = 2 * np.pi * rate * t
    f = np.interp(t, [0, 0.12, T], [mid * 0.86, mid, mid * r.uniform(0.95, 1.05)]) * (1 + 0.14 * np.sin(ph) + 0.03 * np.sin(2 * ph))
    e = bump(len(t), 0, 0.08, T - 0.25, 0.17) * (0.62 + 0.38 * np.sin(ph + 0.9))
    return far_shore(voice(f, e, (1.0, 0.11, 0.04)), 1.6, r)


def fish(r):
    """A fish leaves the water and falls back: a plop, then drops making small rings."""
    n = int(SR * 0.7)
    x = burst(n, 0.005, 0.004, 0.005, 0.07, [(300, -10), (1200, 0), (4000, -7), (11000, -22)], r, 0.11, 300)
    f = r.uniform(220, 420)
    grains(n, [0.03 + 0.02 * r.random()], f, 9 / f, 0.9, bend=0.13, attack=0.004, out=x)
    x += burst(n, 0.06, 0.02, 0.02, 0.15, [(500, -14), (2000, 0), (6000, -8), (12000, -22)], r, 0.04, 120)
    return drops(n, 0.1, int(r.poisson(18)), 0.08, r, 900, 3800, 0.13, x, False)


ONCE = {  # name: (function, count, arguments, trim floor dB)
    'boat/start': (start, 3, (), -50), 'boat/stop': (stop, 2, (), -48), 'boat/slap': (slap, 8, (), -48), 'boat/bump': (bump_dock, 5, (), -48),
    'boat/oar': (oar, 5, (), -50), 'boat/winch': (winch, 2, (), -50), 'boat/launch': (launch, 2, (), -48), 'boat/rope': (rope, 4, (), -46),
    'lake/dock_creak': (dock_creak, 4, (), -46), 'lake/peeper': (peeper, 4, (), -46), 'lake/loon_wail': (loon_wail, 2, (), -55),
    'lake/loon_tremolo': (loon_tremolo, 2, (), -55), 'lake/fish': (fish, 4, (), -48)}
LOOPS = {
    'boat/lap': (lap, ()), 'boat/wash': (wash, ()), 'boat/spray': (spray, ()), 'boat/prop_air': (prop_air, ()), 'boat/scrape': (keel, ()), 'boat/trailer': (trailer, ()),
    'lake/calm': (calm, ()), 'lake/windy': (windy, ()), 'lake/dock': (dock, ()), 'lake/peepers': (peepers, ()), 'lake/frogs': (frogs, ())}
NAMES = list(LOOPS) + list(ONCE)


def one(name):
    if name in LOOPS:
        fn, a = LOOPS[name]
        return seam(fn(*a, rng(name)))
    fn, count, a, floor = ONCE[name]
    return [trim(fn(*a, rng(name, i), **({'i': i} if fn is start else {})), floor) for i in range(count)]


def make():
    from multiprocessing import Pool
    with Pool() as p:
        return dict(zip(NAMES, p.map(one, NAMES, 1)))
