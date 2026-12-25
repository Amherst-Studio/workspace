"""Footsteps. A step is a small story, not one hit: heel, sole, and the push of the toes.

Hard ground: a short push sets off many heavily damped resonances of shoe and floor, plus grit rubbed under the sole.
Loose ground: hundreds of tiny collisions whose number and force follow the weight on the foot (Cook's idea).
Every variant draws its own timing, weights, resonances and grains.
"""
import numpy as np
from snd import SR, rng, db, curve, noise, eq, grains, spread, rough, trim, bump

GAITS = {'walk': 9, 'run': 9, 'jump': 8, 'land': 8}

# body: [low Hz, high Hz, dB, decay ms] groups of resonances; grit: dB of rubbing, its band; width: ms the push lasts
HARD = {
    'asphalt': dict(snap=1000, snapdb=-1, body=[(70, 170, 0, 16), (220, 620, -5, 9), (700, 1900, -15, 4)], width=2.6, grit=-19, band=(1500, 6500), specks=26, speck=(1800, 6500)),
    'concrete': dict(snap=1500, body=[(80, 190, -2, 14), (260, 800, -3, 8), (900, 3000, -11, 4)], width=1.7, grit=-23, band=(2000, 8000), specks=12, speck=(2500, 8000)),
    'brick': dict(snap=1300, body=[(80, 200, -2, 15), (330, 1100, -3, 9), (1200, 3400, -12, 5)], width=1.9, grit=-21, band=(1400, 6000), specks=18, speck=(1600, 5200), edge=0.55),
    'tile': dict(snap=2300, body=[(90, 210, -5, 14), (420, 1300, -4, 11), (1700, 5200, -8, 6)], width=1.0, grit=-30, band=(3000, 9000), specks=2, speck=(3500, 9000), squeak=0.2),
    'wood': dict(snap=800, snapdb=-5, body=[(75, 160, 1, 55), (170, 420, 0, 38), (450, 1100, -9, 16), (1200, 2800, -19, 6)], width=2.4, grit=-28, band=(1200, 5000), specks=3, speck=(1500, 5000), few=7, creak=0.3),
    'stairs': dict(snap=1700, body=[(90, 210, -4, 13), (330, 950, -3, 9), (1100, 3600, -9, 5)], width=1.5, grit=-20, band=(1800, 7500), specks=14, speck=(2200, 7500), toe=1.0),
    'stairs_wood': dict(snap=900, snapdb=-4, body=[(95, 190, 2, 70), (200, 480, 0, 45), (520, 1300, -8, 18), (1400, 3000, -18, 6)], width=2.2, grit=-27, band=(1200, 5000), specks=3, speck=(1500, 5000), few=7, creak=0.45, toe=1.0),
    'carpet': dict(snap=420, snapdb=-13, body=[(60, 140, 1, 24), (170, 380, -8, 12), (450, 900, -22, 5)], width=6.0, grit=-16, band=(500, 2600), specks=0, speck=(1500, 3000)),
}
# bits: collisions of a full step; pitch and decay (ms) of one; hush: smooth rub, dB and band; thud: the weight, dB
LOOSE = {
    'gravel': dict(bits=420, pitch=(1100, 6800), decay=(0.5, 2.6), big=26, bigpitch=(520, 1900), bigdecay=(2, 6), bigdb=3, hush=-25, band=(1500, 7000), thud=-7),
    'grass': dict(bits=130, pitch=(1500, 6500), decay=(0.3, 1.1), big=5, bigpitch=(500, 1500), bigdecay=(1, 3), bigdb=-8, hush=-3, band=(900, 5200), thud=-2),
    'leaves_dry': dict(bits=620, pitch=(1500, 9500), decay=(0.12, 0.9), big=40, bigpitch=(800, 3800), bigdecay=(0.5, 2.2), bigdb=4, hush=-13, band=(2200, 9500), thud=-12),
    'leaves_wet': dict(bits=170, pitch=(500, 2900), decay=(0.5, 2.2), big=14, bigpitch=(260, 1100), bigdecay=(2, 6), bigdb=1, hush=-7, band=(500, 3200), thud=-3, suck=0.6),
}
SURFACES = list(HARD) + list(LOOSE)


def contacts(gait, r, toe_first=0.0):
    """[(start s, strength, seconds of weight, share of rubbing)]: when and how the shoe meets the ground."""
    g = r.normal
    if gait == 'walk':
        heel, slap, push = 1.0 * db(g(0, 1.2)), 0.42 * db(g(0, 2.2)), 0.11 * db(g(0, 2.5))
        a, b = 0.075 + 0.022 * r.random() + 0.012 * g(), 0.36 + 0.07 * r.random()
        if toe_first:  # on stairs the ball of the foot lands first and the heel often stays off
            heel, slap, a = 0.9 * db(g(0, 1.4)), 0.3 * db(g(0, 4)), 0.055 + 0.03 * r.random()
        return [(0, heel, 0.05, 0.6), (a, slap, 0.09, 1.0), (b, push, 0.11, 2.6)]
    if gait == 'run':
        return [(0, 1.0 * db(g(0, 1.3)), 0.04, 0.9), (0.017 + 0.018 * r.random(), 0.6 * db(g(0, 2)), 0.06, 1.0), (0.15 + 0.05 * r.random(), 0.17 * db(g(0, 2.5)), 0.06, 2.8)]
    if gait == 'jump':
        lag = 0.10 + 0.05 * r.random()
        return [(0, 0.22 * db(g(0, 2)), 0.09, 2.6), (lag, 0.55 * db(g(0, 1.5)), 0.07, 2.4), (lag + 0.012 + 0.03 * r.random(), 0.42 * db(g(0, 2)), 0.05, 1.8)]
    second = 0.012 + 0.045 * r.random()
    return [(0, 1.0 * db(g(0, 1)), 0.05, 1.0), (second, 0.85 * db(g(0, 1.5)), 0.06, 1.0), (0.045 + 0.03 * r.random(), 0.6 * db(g(0, 2)), 0.09, 1.0),
            (0.24 + 0.12 * r.random(), 0.12 * db(g(0, 3)), 0.12, 2.5)]


def hard(name, gait, r):
    p = HARD[name]
    n = int(SR * 1.0)
    x = np.zeros(n)
    heavy = {'walk': 1.0, 'run': 0.88, 'jump': 1.05, 'land': 0.68}[gait]     # lower and fuller when more weight comes down
    tilt = r.normal(0, 1.6)                                                 # this step a little duller or brighter, dB per group
    for t0, s, hold, rub in contacts(gait, r, p.get('toe', 0)):
        t0 += 0.01
        hits = [(t0, s)]
        if r.random() < p.get('edge', 0.15):
            hits.append((t0 + 0.006 + 0.016 * r.random(), s * 0.45 * r.random()))
        for t, k in hits:
            wide = p['width'] / 1000 * (1.35 - 0.35 * min(1, k)) * np.exp(r.normal(0, 0.12))
            for q, (lo, hi, g, ms) in enumerate(p['body']):
                m = p.get('few', 14) if q < 2 else 16
                f = spread(r, lo, hi, m) * heavy
                # a push of length w excites little above 1/w
                soft = 1 / np.sqrt(1 + (f * wide * 1.1) ** 2)
                a = k * db(g - (11 if q == 0 else 3 if q == 1 else 0) + tilt * (q - 1) + r.normal(0, 3, m)) * soft / np.sqrt(m)
                grains(n, t + r.uniform(0, 0.0012, m), f, ms / 1000 * np.exp(r.normal(0, 0.25, m)), a, attack=wide * 0.4,
                       phase=r.uniform(0, 0.6, m), out=x)
            # the snap of the sole itself: a few milliseconds of everything, filling the middle between body and grit
            e = np.where(np.arange(n) / SR < t, 0, np.exp(-np.maximum(0, np.arange(n) / SR - t) / (0.0035 + 0.003 * r.random() + wide)))
            e *= np.clip((np.arange(n) / SR - t) / (wide * 0.35), 0, 1)
            c = p.get('snap', 1100) * np.exp(r.normal(0, 0.2)) * heavy
            x += 0.42 * k * db(p.get('snapdb', 0) + r.normal(0, 1.5)) * e * noise(n, curve([(c / 6, -20), (c / 2, -4), (c, 0), (c * 3, -6 + tilt), (c * 9, -22 + 2 * tilt)]), r)
        # rubbing and single specks
        e = bump(n, t0 - 0.004, 0.012, hold * 0.5, hold) * rough(n, 260, r)
        x += s * rub * db(p['grit'] + r.normal(0, 2)) * e * noise(n, curve([(p['band'][0] / 4, -24), (p['band'][0], 0), (p['band'][1], -3), (p['band'][1] * 1.8, -26)]), r)
        m = r.poisson(p['specks'] * rub * min(1, s + 0.2))
        grains(n, t0 + np.abs(r.normal(0, hold * 0.8, m)), spread(r, *p['speck'], m), spread(r, 0.0003, 0.0015, m), s ** 0.5 * 0.07 * r.gamma(0.6, 1, m), out=x)
    if r.random() < p.get('creak', 0) and gait in ('walk', 'land'):
        # a board gives: a train of tiny slips that slows down
        c = 0.12 + 0.15 * r.random()
        k = np.cumsum(1 / np.linspace(r.uniform(90, 140), r.uniform(40, 70), r.integers(9, 20)))
        for f in spread(r, 380, 1500, 4):
            grains(n, c + k, f * (1 + 0.05 * np.linspace(0, 1, len(k))), 0.004, 0.030 * np.hanning(len(k) + 2)[1:-1] * r.uniform(0.6, 1, len(k)), out=x)
    if r.random() < p.get('squeak', 0) and gait != 'land':
        c, d = 0.09 + 0.05 * r.random(), 0.05 + 0.05 * r.random()
        t = np.arange(n) / SR
        f = r.uniform(1700, 2600) * (1 + 0.25 * (t - c) / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x += 0.035 * bump(n, c, 0.015, d - 0.03, 0.02) * (np.sin(ph) + 0.4 * np.sin(2 * ph + 1))
    return x


def loose(name, gait, r):
    p = LOOSE[name]
    n = int(SR * 1.1)
    x = np.zeros(n)
    more = {'walk': 1.0, 'run': 1.15, 'jump': 1.0, 'land': 1.9}[gait]
    low = {'walk': 1.0, 'run': 0.92, 'jump': 1.0, 'land': 0.75}[gait]
    for t0, s, hold, rub in contacts(gait, r):
        t0 += 0.012
        # loose ground gives way: weight builds up over a moment and the bits go on settling
        rise, fall = 0.012 + 0.01 * r.random(), hold * (1.0 if gait == 'run' else 1.5)
        def when(m):
            return t0 + np.where(r.random(m) < 0.3, r.uniform(-0.3, 1, m) * rise, r.gamma(1.3, fall / 1.6, m))
        share = min(1.3, s + 0.25 * min(rub, 2)) * more
        m = r.poisson(p['bits'] * share * 0.6)
        t = when(m)
        fade = np.exp(-np.maximum(0, t - t0) / (fall * 1.7))
        grains(n, t, spread(r, *p['pitch'], m), spread(r, *(v / 1000 for v in p['decay']), m), 0.11 * s ** 0.6 * fade * r.gamma(0.5, 1.2, m), attack=0.00008, phase=r.uniform(0, 6.28, m), out=x)
        m = r.poisson(p['big'] * share * 0.6)
        t = when(m)
        grains(n, t, spread(r, *p['bigpitch'], m), spread(r, *(v / 1000 for v in p['bigdecay']), m), 0.12 * db(p['bigdb']) * s ** 0.6 * r.gamma(0.7, 1, m), attack=0.0002, out=x)
        e = bump(n, t0 - 0.006, 0.02 + rise, hold * 0.4, fall * 1.6) * rough(n, 120, r, 1.4)
        lo, hi = p['band']
        q = np.exp(r.normal(0, 0.12))
        x += 0.24 * s ** 0.8 * rub ** 0.5 * db(p['hush'] + r.normal(0, 1.5)) * e * noise(n, curve([(lo * q / 3, -26), (lo * q, 0), (hi * q, -4), (hi * q * 2, -30)]), r)
        f = spread(r, 55, 190, 9) * low
        grains(n, t0 + r.uniform(0, 0.006, 9), f, 0.017 * np.exp(r.normal(0, 0.2, 9)), 0.30 * s * db(p['thud'] + r.normal(0, 2, 9)) / 3, attack=0.004, out=x)
        if r.random() < p.get('suck', 0) and rub > 1.5:
            m = r.integers(3, 8)
            grains(n, t0 + np.sort(r.uniform(0.02, 0.1, m)), spread(r, 500, 1400, m), 0.008, 0.05 * r.random(m), bend=0.25, attack=0.002, out=x)
    return x


def wet(r):
    """A shoe in a film of water: laid over any hard step when the ground is wet."""
    n = int(SR * 0.5)
    e = bump(n, 0.008, 0.008, 0.02, 0.09 + 0.05 * r.random()) * rough(n, 300, r)
    x = 0.3 * e * noise(n, curve([(500, -24), (1800, -3), (5000, 0), (11000, -8)]), r)
    m = r.poisson(34)
    f = spread(r, 900, 5200, m)
    return grains(n, 0.012 + r.gamma(1.6, 0.035, m), f, 3.2 / f ** 0.8 * 0.9, 0.2 * r.gamma(0.6, 1, m), bend=0.12, attack=0.0008, out=x)


def cloth(r):
    """A sleeve and a bag strap, for running and jumping."""
    n = int(SR * 0.4)
    e = bump(n, 0.01, 0.05, 0.04, 0.12 + 0.08 * r.random()) * rough(n, 90, r)
    return e * noise(n, curve([(250, -20), (900, 0), (3000, -6), (8000, -26)]), r)


def one(s, g, i):
    x = (hard if s in HARD else loose)(s, g, rng('step', s, g, i))
    return trim(eq(x, curve([(40, -24), (75, -3), (110, 0)])), -46 if s in HARD else -34)


def extra(name):
    if name == 'step/wet':
        return [trim(wet(rng('stepwet', i)), -48) for i in range(10)]
    return [trim(cloth(rng('cloth', i)), -45) for i in range(8)]
