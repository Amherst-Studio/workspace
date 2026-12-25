"""Everything on wheels that is not computed live: doors, switches, horns, knocks, scrapes, and the
rolling noise of other people's cars. The player's own engine, tyres and wind are the C# voices."""
import numpy as np
from snd import SR, rng, db, curve, noise, slow, eq, ring, grains, poisson, spread, bump, rough, trim, room


def hit(n, t0, groups, r, a=1.0, out=None, attack=0.0004):
    """Resonances set off by one knock: groups of (low Hz, high Hz, count, dB, decay ms)."""
    out = np.zeros(n) if out is None else out
    for lo, hi, m, g, ms in groups:
        grains(n, t0 + r.uniform(0, 0.0008, m), spread(r, lo, hi, m), ms / 1000 * np.exp(r.normal(0, 0.3, m)),
               a * db(g + r.normal(0, 2.5, m)) / np.sqrt(m), attack=attack, phase=r.uniform(0, 1, m), out=out)
    return out


def burst(n, t0, rise, hold, fall, pts, r, a=1.0, hz=200):
    return a * bump(n, t0, rise, hold, fall) * rough(n, hz, r, 1.2) * noise(n, curve(pts), r)


THUNK = [(60, 125, 6, -4, 38), (130, 330, 10, 0, 26), (350, 900, 14, -2, 14), (1000, 3200, 18, -10, 6)]
LATCH = [(700, 1800, 8, -10, 7), (2000, 5200, 12, -13, 4)]
TIN = [(180, 480, 9, 0, 45), (500, 1400, 14, -3, 38), (1500, 4200, 18, -9, 20)]


def door_open(kind, r):
    n = int(SR * 0.9)
    x = hit(n, 0.01, LATCH, r, 0.7)
    hit(n, 0.055 + 0.02 * r.random(), LATCH + [(200, 520, 8, -8, 14)], r, 1.0, x)
    x += burst(n, 0.09, 0.05, 0.12, 0.25, [(200, -20), (700, 0), (2500, -8), (7000, -22)], r, 0.035)
    if kind == 'truck' or r.random() < 0.3:   # a dry hinge
        k = 0.12 + np.cumsum(1 / np.linspace(110, 60, 22))
        for f in spread(r, 420, 1300, 3):
            grains(n, k, f, 0.006, 0.03 * np.hanning(24)[1:-1], out=x)
    return x


def door_shut(kind, r):
    n = int(SR * 0.8)
    low = {'car': 1.0, 'truck': 0.8, 'old': 1.15}[kind]
    g = [(a * low, b * low, c, d, e) for a, b, c, d, e in THUNK]
    # air is squeezed out, the seal meets the frame, then the latch falls twice
    x = burst(n, 0.0, 0.05, 0.005, 0.03, [(100, -10), (400, 0), (2000, -16)], r, 0.06)
    hit(n, 0.06, g, r, 1.0, x, 0.0015)
    hit(n, 0.062, LATCH, r, 0.8, x)
    hit(n, 0.062 + 0.018 + 0.01 * r.random(), LATCH + [(250, 700, 8, -9, 12)], r, 0.55, x)
    if kind != 'car':
        hit(n, 0.066, TIN, r, 0.22 if kind == 'truck' else 0.35, x)
        t = 0.08 + np.sort(r.uniform(0, 0.15, 7))      # the window rattles in its channel
        grains(n, t, spread(r, 900, 2600, 7), 0.005, 0.05 * np.linspace(1, 0.2, 7), out=x)
    return x


def knock(strength, r):
    """A bump: 0 a kerb or a pothole, 1 a touch with crumpling plastic, 2 a crash."""
    n = int(SR * [0.45, 0.9, 1.9][strength])
    x = hit(n, 0.005, [(42, 85, 5, 0, 50), (90, 260, 10, 2, 32), (300, 900, 14, -2, 15), (900, 2600, 14, -10, 7)], r, 1.0, attack=0.002)
    if strength == 0:
        hit(n, 0.03 + 0.03 * r.random(), [(60, 180, 6, 0, 30), (400, 1500, 8, -13, 9)], r, 0.5, x)
        return x
    hit(n, 0.006, TIN, r, [0, 0.45, 1.1][strength], x)
    m = r.poisson([0, 45, 220][strength])                                      # crumple: a crowd of small folds
    t = 0.006 + r.gamma(1.1, [0, 0.035, 0.09][strength], m)
    grains(n, t, spread(r, 280, 3800, m), spread(r, 0.002, 0.018, m), 0.3 * r.gamma(0.6, 1, m) * np.exp(-t * 5), out=x)
    x += burst(n, 0.004, 0.002, 0.01, [0, 0.12, 0.3][strength], [(200, -6), (900, 0), (4000, -7), (10000, -20)], r, [0, 0.25, 0.6][strength], 400)
    if strength == 2:
        m = 260                                                                # glass, and it goes on falling
        t = 0.03 + r.gamma(1.2, 0.17, m)
        grains(n, t, spread(r, 2600, 11000, m), spread(r, 0.002, 0.02, m), 0.09 * r.gamma(0.6, 1, m) * np.exp(-t * 1.5), out=x)
        hit(n, 0.35 + 0.3 * r.random(), TIN, r, 0.25, x)
    return x


def scrape(kind, r, seconds=3.0):
    """A loop: metal along stone, or a flank through a hedge."""
    n = int(SR * seconds)
    if kind == 'hedge':
        x = 0.4 * noise(n, curve([(400, -20), (1500, -3), (4000, 0), (9000, -10)]), r) * slow(n, 9, r, 0.4, 1)
        t = poisson(160, seconds, r)
        return grains(n, t, spread(r, 700, 5000, len(t)), spread(r, 0.001, 0.006, len(t)), 0.25 * r.gamma(0.6, 1, len(t)), wrap=True, out=x)
    # stick and slip: grains at an uneven rate through the panel's own resonances
    k = np.cumsum(r.gamma(3, 1 / (3 * 420.0), int(seconds * 460)))
    k = k[k < seconds]
    x = np.zeros(n)
    f = np.concatenate([spread(r, 240, 900, 5), spread(r, 1000, 3200, 8), spread(r, 3500, 7500, 6)])
    for i, fr in enumerate(f):
        pick = k[r.random(len(k)) < 0.55]
        grains(n, pick, fr * (1 + 0.02 * r.standard_normal(len(pick))), 0.02 if i < 5 else 0.009, (0.06 if i < 13 else 0.03) * r.gamma(0.8, 1, len(pick)), wrap=True, out=x)
    x *= slow(n, 7, r, 0.35, 1.0)
    return x + 0.12 * noise(n, curve([(500, -18), (2000, 0), (7000, -6), (12000, -20)]), r) * slow(n, 14, r, 0.3, 1)


# note(s) in Hz, share of the upper notes, roughness of the diaphragm, brightness (peak of the trumpet)
HORNS = {
    'small': ([438.0], 1.0, 0.8, 2600),            # one cheap disc: hatchback, taxi
    'car': ([402.0, 504.0], 0.9, 0.5, 2300),       # a pair a third apart: sedan, SUV, police
    'big': ([312.0, 392.0], 0.8, 0.45, 1700),      # pickup, van, coupe
    'bus': ([277.0, 348.0, 415.0], 0.7, 0.3, 1300),
    'air': ([152.0, 191.0, 228.0], 0.9, 0.35, 1100),   # fire engine
    'motorcycle': ([466.0], 0.9, 1.0, 2900),
    'scooter': ([560.0], 1.0, 1.4, 3300),
}


def horn(kind, r, seconds=1.0):
    """The held note as a loop with a whole number of waves. The game shapes start and end."""
    notes, up, rasp, peak = HORNS[kind]
    n = int(SR * seconds)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f in notes:
        f = round(f * seconds) / seconds
        for h in range(1, int(9000 / f) + 1):
            hz = h * f
            a = (1 / h ** 0.55) * db(-10 * np.log2(max(hz, peak) / peak) + -4 * abs(np.log2(hz / peak))) * (1 if h == 1 else up)
            a *= db(3 * np.cos(h * 2.1 + f))
            w = round(r.uniform(2, 7) * seconds) / seconds
            x += a * np.sin(2 * np.pi * hz * t + h * h * 0.31 + 0.05 * rasp * h * np.sin(2 * np.pi * w * t)) / len(notes)
    return x + 0.015 * rasp * noise(n, curve([(500, -12), (peak, 0), (9000, -20)]), r)


def indicator(r, tock):
    n = int(SR * 0.09)
    f = 0.82 if tock else 1.0
    x = hit(n, 0.003, [(420 * f, 900 * f, 5, -4, 7), (1500 * f, 2600 * f, 7, 0, 5), (3000 * f, 6000 * f, 8, -7, 3)], r)
    return hit(n, 0.0055 + 0.002 * r.random(), [(1700 * f, 3000 * f, 5, -6, 4)], r, 0.5, x)


def roll(surface, r, seconds=4.0):
    """Tyres of a car that passes, as heard from the kerb at 50 km/h. The game turns the level with 30 log(speed)."""
    n = int(SR * seconds)
    if surface == 'gravel':
        t = poisson(900, seconds, r)
        x = 0.5 * noise(n, curve([(90, -8), (250, -4), (1500, 0), (5000, -5), (10000, -18)]), r) * slow(n, 12, r, 0.5, 1)
        return grains(n, t, spread(r, 700, 6500, len(t)), spread(r, 0.0006, 0.004, len(t)), 0.6 * r.gamma(0.5, 1.2, len(t)), wrap=True, out=x)
    x = noise(n, curve([(60, -16), (150, -11), (500, -6), (950, 0), (1500, -3), (3000, -11), (8000, -24)]), r) * slow(n, 5, r, 0.8, 1)
    if surface == 'wet':
        x = 0.7 * x + 0.9 * noise(n, curve([(900, -20), (2500, -4), (5500, 0), (11000, -6), (16000, -20)]), r) * slow(n, 9, r, 0.7, 1)
        t = poisson(500, seconds, r)
        f = spread(r, 1500, 6000, len(t))
        grains(n, t, f, 2.5 / f, 0.25 * r.gamma(0.5, 1, len(t)), wrap=True, bend=0.1, out=x)
    return x


def air_brake(r):
    n = int(SR * 1.3)
    x = burst(n, 0.01, 0.004, 0.05, 0.9, [(500, -26), (1800, -6), (4500, 0), (9000, -3), (15000, -12)], r, 0.5, 900)
    x *= np.exp(-np.arange(n) / SR * 4.2)
    return hit(n, 0.008, [(150, 500, 6, -6, 14), (900, 2600, 8, -8, 6)], r, 0.8, x)


def bus_door(r):
    n = int(SR * 1.9)
    x = burst(n, 0.01, 0.01, 0.35, 0.4, [(400, -24), (1500, -5), (5000, 0), (12000, -10)], r, 0.18, 700)
    x += burst(n, 0.25, 0.1, 0.7, 0.3, [(100, -8), (300, 0), (1200, -8), (4000, -24)], r, 0.10, 30)
    hit(n, 1.3, [(70, 200, 6, 0, 40), (300, 1100, 10, -5, 18)], r, 0.7, x)
    return hit(n, 1.42, LATCH, r, 0.4, x)


def tick(r):
    """Metal of a hot engine shrinking after the ignition is off."""
    n = int(SR * 0.12)
    return hit(n, 0.002, [(1900, 3800, 4, 0, 7), (4200, 7800, 5, -6, 4), (700, 1200, 2, -12, 6)], r)


def wiper(r):
    n = int(SR * 1.3)
    x = np.zeros(n)
    for t0, up in ((0.02, 1.0), (0.64, 0.8)):
        x += burst(n, t0, 0.12, 0.25, 0.14, [(250, -14), (900, 0), (3000, -7), (9000, -22)], r, 0.12 * up, 60)
        hit(n, t0 + 0.52, [(90, 260, 6, 0, 18), (500, 1300, 6, -11, 8)], r, 0.3, x)
    return x


def starter(r):
    """The electric motor turning a cold engine: whine held back by each compression, then it catches."""
    n = int(SR * 0.95)
    t = np.arange(n) / SR
    load = 1 + 0.16 * np.sin(2 * np.pi * 9.5 * t + 1)
    ph = 2 * np.pi * np.cumsum(205 * load * (0.55 + 0.45 * np.clip(t / 0.08, 0, 1))) / SR
    x = sum(a * np.sin(k * ph + k) for k, a in ((1, .5), (2, .35), (3, .3), (5, .25), (8, .16), (13, .10), (21, .05)))
    x = x * (0.65 + 0.35 * np.sin(2 * np.pi * 9.5 * t)) * bump(n, 0.012, 0.02, 0.72, 0.14) * 0.3
    x += burst(n, 0.012, 0.02, 0.7, 0.16, [(200, -8), (900, 0), (3500, -6), (8000, -20)], r, 0.05, 60)
    return hit(n, 0.008, [(300, 900, 8, -3, 12), (1200, 4000, 10, -6, 6)], r, 0.6, x)


def chain(r):
    """A freewheel: pawls clicking as a bicycle rolls by."""
    n = int(SR * 2.0)
    k = np.cumsum(1 / np.linspace(46, 40, 84))
    x = np.zeros(n)
    for lo, hi, g, ms in ((1800, 3200, 1, 2.2), (4000, 8500, 0.6, 1.2)):
        f = spread(r, lo, hi, 3)
        for q in f:
            grains(n, k + 0.02, q, ms / 1000, g * 0.15 * r.uniform(0.6, 1, len(k)), out=x)
    return x * bump(n, 0, 0.5, 0.7, 0.75)


ONCE = {'car/cooling': (tick, 8, ()), 'car/wiper': (wiper, 2, ()), 'car/starter': (starter, 2, ()), 'bus/air': (air_brake, 3, ()),
        'bus/door': (bus_door, 2, ()), 'bike/freewheel': (chain, 2, ())}
for _k in ('car', 'truck', 'old'):
    ONCE[f'car/open_{_k}'] = (door_open, 3, (_k,))
    ONCE[f'car/shut_{_k}'] = (door_shut, 4, (_k,))
for _i, _k in enumerate(('soft', 'mid', 'hard')):
    ONCE[f'car/bump_{_k}'] = (knock, 5 - _i, (_i,))
LOOPS = {f'horn/{_k}': (horn, _k) for _k in HORNS}
LOOPS.update({f'car/scrape_{_k}': (scrape, _k) for _k in ('metal', 'hedge')})
LOOPS.update({f'pass/{_k}': (roll, _k) for _k in ('asphalt', 'wet', 'gravel')})
NAMES = list(ONCE) + ['car/tick'] + list(LOOPS)


def one(name):
    if name == 'car/tick':                                      # tick, tock, tick, tock ...
        return [trim(indicator(rng('ind', i // 2, i % 2), i % 2), -50) for i in range(6)]
    if name in LOOPS:
        fn, k = LOOPS[name]
        return fn(k, rng(name))
    fn, count, a = ONCE[name]
    return [trim(fn(*a, rng(name, i)), -52) for i in range(count)]
