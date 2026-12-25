"""The town itself: wind, leaves, roads far off, people, bells, crows and geese, insects, machines, water and weather."""
import numpy as np
from snd import SR, rng, db, curve, noise, slow, eq, ring, grains, poisson, spread, bump, rough, trim, room
from vehicles import hit, burst


# ---------- wind ----------
def wind_leaves(gust, r, seconds=9):
    """October crowns: dry leaves striking each other. Calm is separate flutters, a gust is a roar of them."""
    n = int(SR * seconds)
    body = [(120, -20), (400, -11), (1200, -5), (3200, 0), (6500, -4), (11000, -14), (16000, -28)] if gust else \
        [(200, -26), (700, -14), (1800, -4), (4200, 0), (8000, -5), (13000, -20)]
    x = np.zeros(n)
    for k in range(5):                      # branches at different places move at different times
        q = np.exp(r.normal(0, 0.22))
        x += noise(n, curve([(f * q, g) for f, g in body]), r) * slow(n, 0.9 if gust else 0.45, r, 0.25 if gust else 0.02, 1) ** 1.5 * slow(n, 7, r, 0.6, 1)
    x /= np.sqrt(np.mean(x * x))
    m = r.poisson((900 if gust else 420) * seconds)
    env = slow(n, 0.8, r, 0.02, 1) ** 2
    t = r.uniform(0, seconds, m)
    t = t[r.random(m) < env[(t * SR).astype(int)]]
    return grains(n, t, spread(r, 1500, 9000, len(t)), spread(r, 0.0002, 0.0016, len(t)), (0.7 if gust else 1.1) * r.gamma(0.5, 1.2, len(t)), wrap=True, out=x)


def wind_bare(r, seconds=9):
    """No leaves: twigs and branches sing. Pitch = 0.2 x wind / thickness, thousands of thicknesses at once."""
    n = int(SR * seconds)
    x = np.zeros(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    for k in range(26):
        c = float(spread(r, 150, 1500, 1)[0])
        band = noise(n, lambda hz, c=c: 1 / (1 + ((hz - c) / (0.045 * c)) ** 2) ** 1.0 * (hz > 60), r)
        # pitch drifts with the gust: read the band at a slowly changing rate that comes back to where it began
        sway = slow(n, 0.35, r, -1, 1)
        shift = np.cumsum(sway - sway.mean()) * 0.10
        i = np.arange(n) + shift
        j = np.floor(i).astype(int)
        band = band[j % n] + (band[(j + 1) % n] - band[j % n]) * (i - j)
        x += band * slow(n, 0.3, r, 0.0, 1) ** 2 * (c / 300) ** -0.7
    x /= np.sqrt(np.mean(x * x))
    return x + 0.5 * noise(n, curve([(60, -8), (200, 0), (600, -7), (2500, -17), (9000, -36)]), r) * slow(n, 0.5, r, 0.3, 1)


def wind_open(r, seconds=9):
    """Fields: air over ground and past the ears, with dry grass and maize stubble low down."""
    n = int(SR * seconds)
    x = noise(n, curve([(40, -12), (90, -3), (220, 0), (500, -8), (1500, -20), (5000, -34)]), r) * slow(n, 0.6, r, 0.25, 1)
    x += 0.22 * noise(n, curve([(900, -22), (2600, -3), (5200, 0), (9500, -12)]), r) * slow(n, 0.9, r, 0.05, 1) ** 2
    return x


def wind_pine(r, seconds=8):
    """Needles hiss rather than rattle: smooth, lower, swelling."""
    n = int(SR * seconds)
    x = np.zeros(n)
    for k in range(4):
        q = np.exp(r.normal(0, 0.18))
        x += noise(n, curve([(120 * q, -14), (420 * q, -3), (900 * q, 0), (2200 * q, -5), (6000 * q, -20)]), r) * slow(n, 0.4, r, 0.2, 1) ** 1.3
    return x


def curb_leaves(r):
    """A few dry leaves chased along the kerb: hop, scrape, hop, and still."""
    d = r.uniform(0.9, 2.2)
    n = int(SR * (d + 0.3))
    x = np.zeros(n)
    for leaf in range(r.integers(1, 4)):
        t = r.uniform(0, 0.3)
        f0 = float(spread(r, 1600, 3600, 1)[0])
        while t < d:
            go = 1 - 0.75 * t / d
            length = r.uniform(0.03, 0.22) * (0.5 + go)
            m = max(3, r.poisson(330 * length * go + 3))
            k = t + np.sort(r.uniform(0, length, m))
            a = 0.25 * go * r.gamma(0.8, 1, m) * np.sin(np.pi * np.clip((k - t) / length, 0.03, 1)) ** 0.5
            for mul, g, ms in ((1, 1, 1.5), (1.9, 0.8, 0.8), (3.1, 0.5, 0.4)):
                grains(n, k, f0 * mul * np.exp(r.normal(0, 0.1, m)), ms / 1000, a * g, phase=r.uniform(0, 6, m), out=x)
            t += length + r.exponential(0.10) / (0.3 + go)
    return x


# ---------- roads and people ----------
def road_far(r, seconds=12):
    """A main road half a mile away: no single car, only swelling tyre hiss with the top taken by the air."""
    n = int(SR * seconds)
    x = np.zeros(n)
    for k in range(7):
        q = np.exp(r.normal(0, 0.25))
        x += noise(n, curve([(35, -14), (75, -5), (160, -4), (420 * q, -3), (800 * q, 0), (1300 * q, -8), (2600, -24), (6000, -50)]), r) * slow(n, 0.16, r, 0.05, 1) ** 1.6
    x /= np.sqrt(np.mean(x * x))
    return x + 0.5 * noise(n, curve([(30, -8), (55, 0), (110, -6), (300, -26)]), r) * slow(n, 0.2, r, 0.2, 1)


VOWELS = np.array([[730, 1090, 2440, 3400], [530, 1840, 2480, 3500], [270, 2290, 3010, 3600], [570, 840, 2410, 3300],
                   [300, 870, 2240, 3200], [660, 1720, 2410, 3500], [490, 1350, 1690, 3200], [440, 1020, 2240, 3300], [520, 1190, 2390, 3400]], float)


def talk(n, r, wrap=True, busy=0.5):
    """One person talking without words: a chain of vowels, stops and hisses with the melody of speech.
    Voice = pulses of the vocal folds, each setting off four resonances of the mouth."""
    out = np.zeros(n)
    seconds = n / SR
    high = r.random() < 0.5
    base = r.uniform(175, 235) if high else r.uniform(90, 135)
    size = 1.16 if high else 1.0
    pace = r.uniform(3.8, 5.6)
    t = r.uniform(0, 2)
    pt, pf, pa, pv = [], [], [], []
    hiss = []
    while t < seconds - 0.4:
        phrase = r.integers(3, 15)
        top = r.uniform(1.05, 1.4)
        loud = db(r.normal(0, 2.5))
        prev = VOWELS[r.integers(len(VOWELS))]
        for s in range(phrase):
            d = r.gamma(9, 1 / (9 * pace)) * (1.5 if s == phrase - 1 else 1)
            v = VOWELS[r.integers(len(VOWELS))]
            stress = 1.0 if r.random() < 0.4 else 0.55
            f0 = base * (top - (top - 0.86) * s / phrase) * (1 + 0.10 * (stress > 0.9))
            c = r.random()
            if c < 0.30:
                hiss.append((t, 0.05 + 0.05 * r.random(), r.uniform(3200, 6500), 0.16 * loud))
            elif c < 0.62:
                hiss.append((t + 0.03, 0.012, r.uniform(1200, 4200), 0.24 * loud))
            u = 0.045 if c < 0.62 else 0.0
            while u < d:
                w = u / d
                hz = f0 * (1 + 0.05 * np.sin(np.pi * w)) * (1 + 0.012 * r.normal())
                pt.append(t + u)
                pf.append(hz)
                pv.append((prev + (v - prev) * min(1, w * 2.6)) * size)
                pa.append(loud * stress * np.sin(np.pi * np.clip(w * 0.94 + 0.05, 0, 1)) ** 0.6)
                u += 1 / hz
            prev = v
            t += d
            if t > seconds - 0.3:
                break
        t += r.exponential(1.0 / max(busy, 0.05)) + 0.25
    if pt:
        pt, pa, pv = np.array(pt), np.array(pa), np.array(pv)
        for k, (g, bw) in enumerate(((0, 80), (-6, 100), (-13, 140), (-19, 220))):
            grains(n, pt, pv[:, k], 1 / (np.pi * bw * (1.25 if high else 1)), pa * db(g), wrap=wrap, attack=0.0007, phase=0.0, out=out)
        grains(n, pt, np.array(pf), 0.004, pa * 0.5, wrap=wrap, attack=0.001, out=out)
    if hiss:
        h = np.zeros(n)
        nz = r.standard_normal(n)
        for t0, d, f, a in hiss:
            i = int(t0 * SR)
            m = int(d * SR)
            if i + m >= n:
                continue
            w = nz[i:i + m] * np.hanning(m)
            s = np.fft.rfft(w, 8192)
            fr = np.fft.rfftfreq(8192, 1 / SR)
            s *= np.exp(-(np.log(np.maximum(fr, 1) / f) / 0.35) ** 2)
            h[i:i + m] += a * 3 * np.fft.irfft(s, 8192)[:m]
        out += h
    return out


def murmur(kind, r, seconds=14):
    """Many people: near ones clearer, far ones only a warm hum. Nobody says a word one could make out."""
    n = int(SR * seconds)
    x = np.zeros(n)
    people = {'campus': 22, 'room': 26}[kind]
    for k in range(people):
        d = r.uniform(0, 1) ** 0.7
        v = talk(n, r, busy=0.45 if kind != 'room' else 0.8)
        v = ring(v, curve([(120, -8), (300, 0), (1500 - 700 * d, -2), (3500 - 1500 * d, -14 - 10 * d), (9000, -44)]))
        x += v / (np.sqrt(np.mean(v * v)) + 1e-9) * db(-13 * d)
    x /= np.sqrt(np.mean(x * x))
    if kind == 'room':
        x = room(x, 0.7, r, 0.55, 3000, wrap=True, pre=0.008)
        x += 0.16 * noise(n, curve([(50, -4), (120, 0), (400, -9), (2000, -22), (8000, -44)]), r)
    else:
        x = room(x, 1.6, r, 0.6, 2000, wrap=True, pre=0.05)
    return x


def cup(r):
    """Porcelain on porcelain, sometimes a spoon."""
    n = int(SR * 0.6)
    x = np.zeros(n)
    f0 = r.uniform(1500, 2600)
    t = 0.004
    for k in range(r.integers(1, 5)):
        a = r.uniform(0.3, 1)
        for m, g, ms in ((1, 0, 30), (1.52, -3, 24), (2.31, -4, 18), (2.94, -8, 14), (4.1, -11, 9)):
            grains(n, t, f0 * m * (1 + 0.004 * r.normal()), ms / 1000 * r.uniform(0.6, 1.3), a * db(g + r.normal(0, 3)), out=x)
        hit(n, t, [(300, 900, 6, -8, 8)], r, a, x)
        t += r.uniform(0.02, 0.13)
    return x


def steam(r):
    """The wand of a coffee machine in milk: hiss that tears into a low growl."""
    n = int(SR * 1.8)
    x = burst(n, 0.02, 0.05, 1.3, 0.25, [(300, -24), (1500, -8), (5000, 0), (9000, -3), (15000, -14)], r, 0.35, 500)
    m = r.poisson(420)
    t = np.sort(r.uniform(0.35, 1.5, m))
    grains(n, t, spread(r, 300, 1100, m), 0.005, 0.5 * r.gamma(0.7, 1, m) * np.clip((t - 0.3) * 2, 0, 1), bend=0.2, attack=0.001, out=x)
    return hit(n, 0.006, [(900, 2600, 6, -8, 8)], r, 1, x)


def grinder(r):
    n = int(SR * 2.6)
    t = np.arange(n) / SR
    f = 148 * (1 - 0.6 * np.exp(-t / 0.06)) * (1 + 0.02 * slow(n, 3, r, -1, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = bump(n, 0.01, 0.06, 2.1, 0.35)
    x = e * sum(np.sin(k * ph + k * k) / k ** 0.7 for k in (1, 2, 3, 4, 6, 8, 12)) * 0.12
    m = 2600
    k = np.sort(r.uniform(0.05, 2.3, m))
    grains(n, k, spread(r, 900, 6500, m), 0.0014, 0.16 * r.gamma(0.5, 1, m) * e[(k * SR).astype(int)], out=x)
    return x + e * 0.12 * noise(n, curve([(300, -10), (1500, 0), (6000, -6), (12000, -22)]), r)


def chair(r):
    """Wooden legs over a tiled floor: stick and slip with a pitch that wanders."""
    d = r.uniform(0.25, 0.6)
    n = int(SR * (d + 0.25))
    k = np.cumsum(1 / (np.interp(np.linspace(0, 1, 200), np.linspace(0, 1, 5), r.uniform(90, 230, 5)) * np.exp(r.normal(0, 0.05, 200))))
    k = k[k < d]
    x = np.zeros(n)
    for f in np.concatenate([spread(r, 220, 700, 5), spread(r, 800, 2400, 6)]):
        grains(n, k + 0.01, f, 0.007, 0.12 * np.sin(np.pi * k / d) ** 0.6 * r.uniform(0.5, 1, len(k)), out=x)
    return hit(n, d + 0.02, [(150, 500, 7, -6, 14)], r, 0.5, x)


def shop_bell(r):
    """A small brass bell on a spring over the door. The door gives it two or three swings."""
    n = int(SR * 2.6)
    x = np.zeros(n)
    f0 = 2050 * (1 + 0.004 * r.normal())
    t, a = 0.02, 1.0
    for k in range(r.integers(6, 11)):
        for m, g, d in ((1, 0, .55), (1.003, -3, .5), (1.73, -6, .32), (2.62, -5, .24), (3.9, -11, .12), (5.1, -15, .07)):
            grains(n, t, f0 * m, d * r.uniform(0.85, 1.1), a * db(g + r.normal(0, 3.5)), attack=0.0003, out=x)
        t += r.uniform(0.07, 0.2) * (1 + 0.09 * k)
        a *= r.uniform(0.55, 0.95)
    return x


def door(kind, r):
    """Doors of buildings: a latch and wood, or a heavy glass door on a closer."""
    n = int(SR * 1.2)
    x = hit(n, 0.01, [(500, 1500, 8, -6, 8), (1800, 4200, 9, -10, 4)], r, 0.7)
    if kind == 'wood':
        hit(n, 0.62, [(85, 190, 6, 2, 40), (220, 620, 10, 0, 22), (700, 2200, 12, -9, 9)], r, 1, x)
        return hit(n, 0.645, [(900, 2600, 8, -8, 6)], r, 0.8, x)
    x += burst(n, 0.03, 0.25, 0.4, 0.3, [(150, -8), (500, 0), (2500, -10), (8000, -26)], r, 0.10, 40)
    hit(n, 0.95, [(60, 150, 6, 2, 50), (180, 500, 8, -3, 25), (900, 2500, 10, -14, 10)], r, 0.9, x)
    return x


# ---------- bells ----------
BELLS = {   # strike note Hz, weight (longer ring), brightness dB. Notes are invented; the towers are real.
    'college': (330.0, 1.0, 0), 'chapel': (392.0, 0.85, 1), 'main_street': (294.0, 1.1, -1), 'grace': (440.0, 0.75, 1)}


def bell(kind, r, seconds=5.2):
    """Hum, prime, minor third, fifth, octave and up, each a pair that beats because no bell is quite round."""
    f, w, up = BELLS[kind]
    n = int(SR * seconds)
    x = np.zeros(n)
    for m, g, d in ((.5, -9, 9), (1, -4, 4.2), (1.19, -3, 3.4), (1.5, -13, 1.6), (2, 0, 1.9), (2.5, -9, 1.0), (2.67, -11, .9), (3, -5, .9), (4.02, -9, .55), (5.1, -13, .35), (6.3, -16, .24), (7.6, -19, .17)):
        hz = f * m * (1 + 0.002 * r.normal())
        split = r.uniform(0.25, 0.9)
        for q, a in ((hz, 0.6), (hz + split, 0.4)):
            grains(n, 0.003, q, d * w / 2, a * db(g + (up if m > 2 else 0)), attack=0.0012 if m > 2 else 0.004, phase=r.uniform(0, 6.28), out=x)
    hit(n, 0.002, [(900, 4200, 18, -12, 10)], r, 1.0, x)
    return x * np.clip((n - np.arange(n)) / (SR * 1.2), 0, 1)


# ---------- animals ----------
def caller(n, notes, formants, r, harsh=0.0, air=0.0):
    """Birds with a voice box: pulses at the pitch through broad resonances, roughened. notes: (start, length, f0, f1, strength)."""
    x = np.zeros(n)
    for t0, d, f0, f1, a in notes:
        t, k = 0.0, 0
        pt, pa = [], []
        while t < d:
            w = t / d
            f = f0 + (f1 - f0) * w
            pt.append(t0 + t)
            pa.append(a * np.sin(np.pi * np.clip(w, 0.02, 1)) ** 0.45 * (1 - harsh * 0.5 * (k % 2)) * np.exp(r.normal(0, 0.35 * harsh)))
            t += 1 / (f * np.exp(r.normal(0, 0.05 * harsh + 0.004)))
            k += 1
        pt, pa = np.array(pt), np.array(pa)
        for f, bw, g in formants:
            f *= np.exp(r.normal(0, 0.03))
            grains(n, pt, f, 1 / (np.pi * bw), pa * db(g), attack=0.0001, out=x)
        if air:
            x += air * a * bump(n, t0, d * 0.2, d * 0.5, d * 0.3) * noise(n, curve([(f0, -14), (formants[0][0], 0), (formants[-1][0] * 1.4, -8), (12000, -30)]), r)
    return x


def crow(r):
    m = r.integers(2, 5)
    n = int(SR * (0.5 * m + 0.5))
    base = r.uniform(430, 540)
    k = 0.01
    notes = []
    for i in range(m):
        d = r.uniform(0.2, 0.3)
        notes.append((k, d, base * r.uniform(1.02, 1.12), base * r.uniform(0.8, 0.9), db(r.normal(0, 1.5))))
        k += d + r.uniform(0.12, 0.24)
    return caller(n, notes, [(1150, 330, 0), (1750, 380, -2), (2700, 600, -9), (4200, 1200, -19)], r, 0.9, 0.10)


def goose(r):
    """One bird, one call: a low start that breaks upward."""
    n = int(SR * 0.6)
    lo, hi = r.uniform(300, 380), r.uniform(480, 640)
    d = r.uniform(0.06, 0.13)
    e = r.uniform(0.14, 0.26)
    return caller(n, [(0.005, d, lo, lo * 1.1, 0.55), (0.005 + d, e, hi * 1.05, hi * 0.9, 1.0)], [(780, 260, -3), (1350, 330, 0), (2300, 500, -7), (3600, 900, -17)], r, 0.35, 0.03)


def jay(r):
    m = r.integers(2, 4)
    n = int(SR * (0.42 * m + 0.4))
    notes = [(0.01 + i * r.uniform(0.34, 0.4), r.uniform(0.2, 0.28), 1250 * r.uniform(0.97, 1.05), 1020, 1.0) for i in range(m)]
    return caller(n, notes, [(2500, 500, -2), (3500, 600, 0), (5200, 1200, -10)], r, 0.6, 0.07)


def nuthatch(r):
    m = r.integers(3, 7)
    n = int(SR * (0.24 * m + 0.4))
    f = r.uniform(620, 700)
    return caller(n, [(0.01 + i * 0.215 + 0.01 * r.random(), 0.12, f, f * 1.04, db(r.normal(0, 1))) for i in range(m)], [(1900, 320, 0), (2600, 380, -1), (3900, 900, -14)], r, 0.12, 0.01)


def wings(r):
    """A crow or a flock of starlings leaving at once."""
    n = int(SR * 1.4)
    k = np.cumsum(1 / np.linspace(r.uniform(9, 11), r.uniform(6, 7.5), 9))
    x = np.zeros(n)
    for i, t in enumerate(k[k < 1.15]):
        x += burst(n, t - 0.05, 0.03, 0.004, 0.05, [(150, -8), (500, 0), (1800, -5), (6000, -20)], r, db(-2.2 * i), 200)
    return x


def crickets(r, seconds=8):
    """A cool October field: the fall field crickets' slow chirps far and near, and one even trill of a tree cricket.
    The game's own seven crickets stay; this is the field behind them."""
    n = int(SR * seconds)
    x = np.zeros(n)
    for k in range(34):
        f = r.uniform(4300, 5100)
        every = seconds / max(1, round(seconds / r.uniform(0.85, 1.7)))
        a = db(-r.uniform(0, 24)) * 0.12
        start = np.arange(0, seconds - 1e-6, every) + r.uniform(0, every)
        for p in range(3 + (k % 2)):
            keep = r.random(len(start)) < 0.93
            grains(n, start[keep] + p * 0.042 + r.normal(0, 0.002, keep.sum()), f * (1 + 0.004 * p), 0.0062, a, wrap=True, attack=0.007, out=x)
    tr = np.arange(0, seconds - 1e-6, seconds / round(seconds * 31))
    grains(n, tr, 2850, 0.006, 0.010 * (0.4 + 0.6 * slow(n, 0.12, r)[(tr * SR).astype(int)]), wrap=True, attack=0.006, out=x)
    return x + 0.0022 * noise(n, curve([(1800, -20), (4200, 0), (5200, 0), (9000, -26)]), r)


# ---------- machines ----------
def leaf_blower(r, seconds=10):
    """A two-stroke on somebody's back three gardens away: it revs, rests, revs again."""
    n = int(SR * seconds)
    t = np.arange(n) / SR
    rev = np.clip(slow(n, 0.35, r, -0.5, 1.6), 0, 1)
    f = 62 + 58 * ring(rev, lambda hz: 1 / (1 + (hz / 1.5) ** 2)) * (1 + 0.012 * slow(n, 4, r, -1, 1))
    turns = f.sum() / SR
    f *= round(turns) / turns                                     # whole turns, so the loop closes
    ph = 2 * np.pi * np.cumsum(f) / SR
    power = (f / 120) ** 2.2
    x = sum(np.sin(k * ph + 0.7 * k * k) * k ** -0.55 for k in range(1, 26)) * 0.16 * (0.35 + 0.65 * power)
    x += power * (0.55 * noise(n, curve([(250, -14), (900, -2), (2400, 0), (5000, -5), (11000, -18)]), r) + 0.06 * np.sin(11 * ph) + 0.05 * np.sin(22 * ph + 1))
    return x


def fan(kind, r, seconds=4):
    """Machines behind shops. All tones are whole numbers of waves in the loop."""
    n = int(SR * seconds)
    t = np.arange(n) / SR
    q = lambda f: round(f * seconds) / seconds
    s = lambda f, a, p=0.0: a * np.sin(2 * np.pi * q(f) * t + p)
    if kind == 'condenser':
        x = s(119.8, .30) + s(59.9, .16) + s(239.7, .10, 1) + s(359.6, .05, 2) + s(71.5, .16, 1) + s(143, .07)
        x += 0.30 * noise(n, curve([(60, -10), (180, 0), (600, -5), (2000, -14), (7000, -32)]), r) * (1 + 0.15 * s(17.9, 1))
    elif kind == 'kitchen':
        x = s(176, .13) + s(352, .07, 1) + s(528, .04, 2) + s(59.4, .10)
        x += 0.5 * noise(n, curve([(70, -9), (250, 0), (900, -3), (2500, -10), (8000, -27)]), r) * (1 + 0.10 * s(29.3, 1)) * slow(n, 3, r, 0.85, 1)
    elif kind == 'transformer':
        x = s(120, .5) + s(240, .28, 1) + s(360, .16, 2) + s(480, .12, .5) + s(600, .06, 3) + s(840, .03) + 0.01 * noise(n, curve([(400, -10), (1200, 0), (5000, -20)]), r)
    else:                                                        # the drinks cooler in a cafe or shop
        x = s(119.7, .24) + s(179.6, .10, 1) + s(299.3, .05, 2) + 0.12 * noise(n, curve([(80, -4), (200, 0), (900, -12), (4000, -34)]), r)
    return x


def train_roll(r, seconds=9.72):
    """Freight at 40 km/h on jointed rail, half a mile off: weight below, a pair of double knocks for every joint."""
    n = int(SR * seconds)
    x = noise(n, curve([(28, -10), (48, 0), (95, -3), (240, -9), (700, -12), (1600, -22), (5000, -50)]), r) * slow(n, 0.7, r, 0.5, 1)
    every = seconds / round(seconds / 1.08)                       # 12 m rails at 11 m/s
    for k in np.arange(0, seconds - 1e-6, every):
        for d in (0, 0.16, 0.52, 0.68):
            hold = r.uniform(0.5, 1)
            m = 9
            grains(n, (k + d + 0.006 * r.normal()) % seconds, spread(r, 70, 480, m), 0.05, 1.5 * hold * db(r.normal(0, 3, m)) / 3, wrap=True, attack=0.004, out=x)
    f = np.cumsum(1 + 0.004 * slow(n, 0.5, r, -1, 1))
    x += 0.05 * ring(noise(n, curve([(1900, -60), (2050, 0), (2250, 0), (2400, -60)]), r), lambda hz: 1.0 * (hz > 0)) * slow(n, 0.25, r, -0.6, 1).clip(0) ** 2
    return x


def train_horn(r):
    """Long, long, short, long, as at every crossing. Five trumpets of a common horn, far enough to have lost its edge."""
    marks = [(0.05, 2.0), (2.6, 2.0), (5.2, 0.55), (6.35, 2.9)]
    n = int(SR * 10.6)
    t = np.arange(n) / SR
    e = np.zeros(n)
    sag = np.ones(n)
    for a, d in marks:
        e = np.maximum(e, np.clip((t - a) / 0.09, 0, 1) * np.clip((a + d - t) / 0.16, 0, 1))
        sag -= 0.03 * np.exp(-np.maximum(0, t - a) / 0.05) * (t >= a) + 0.02 * np.clip((t - a - d + 0.16) / 0.16, 0, 1) * (t < a + d + 0.3)
    x = np.zeros(n)
    for f, g in ((311, 0), (370, -1), (415, 0), (494, -1), (622, -2)):
        f *= 1 + 0.003 * r.normal()
        ph = 2 * np.pi * np.cumsum(f * sag * (1 + 0.0015 * slow(n, 5, r, -1, 1))) / SR
        for h in range(1, 8):
            x += db(g) * h ** -0.8 * np.sin(h * ph + h) * e ** (0.6 + 0.35 * h) * db(-0.004 * max(0, f * h - 900))
    x += 0.10 * e * noise(n, curve([(300, -10), (900, 0), (3000, -10), (7000, -30)]), r)
    return room(x, 3.2, r, 0.42, 1300, pre=0.18)[:int(SR * 12.0)] * np.clip((12.0 - np.arange(int(SR * 12.0)) / SR) / 1.4, 0, 1)


# ---------- water and weather ----------
def bubbles(n, seconds, rate, r, lo, hi, out, gain=1.0, env=None, steep=1.4):
    """Drops and bubbles: a bubble rings at 3.3 / radius, small ones are many, and the pitch climbs as it rises."""
    t = poisson(rate, seconds, r)
    if env is not None:
        t = t[r.random(len(t)) < env[(t * SR).astype(int) % n]]
    f = spread(r, lo, hi, len(t))
    a = gain * (f / lo) ** -(steep / 2) * r.gamma(0.7, 1, len(t))
    return grains(n, t, f, 0.9 * 13 / f ** 1.02, a, wrap=True, bend=r.uniform(0.005, 0.06, len(t)), attack=1.2 / f, out=out)


def rain(where, r, seconds=8):
    """leaves: patter on a dry crown. roof: over a room. car: on sheet metal. ground: street and puddles."""
    n = int(SR * seconds)
    f = slow(n, 0.5, r, 0.8, 1)
    if where == 'leaves':
        x = 0.55 * noise(n, curve([(250, -18), (900, -7), (2800, -1), (6000, 0), (11000, -8), (17000, -22)]), r) * f
        t = poisson(1500, seconds, r)
        a = r.gamma(0.45, 1.3, len(t))
        grains(n, t, spread(r, 700, 5200, len(t)), spread(r, 0.0004, 0.003, len(t)), 0.9 * a, wrap=True, phase=r.uniform(0, 6, len(t)), out=x)
        t = poisson(26, seconds, r)                                # big drops that gathered on a twig
        return grains(n, t, spread(r, 260, 900, len(t)), 0.006, 2.0 * r.gamma(0.8, 1, len(t)), wrap=True, attack=0.0006, out=x)
    if where == 'roof':
        x = 0.7 * noise(n, curve([(60, -12), (160, -3), (420, 0), (1100, -9), (3000, -20), (9000, -38)]), r) * f
        t = poisson(420, seconds, r)
        return grains(n, t, spread(r, 140, 900, len(t)), spread(r, 0.004, 0.018, len(t)), 0.9 * r.gamma(0.5, 1.2, len(t)), wrap=True, attack=0.0008, out=x)
    if where == 'car':
        x = 0.45 * noise(n, curve([(90, -10), (300, -1), (900, 0), (2600, -9), (8000, -26)]), r) * f
        t = poisson(520, seconds, r)
        hits = 1.0 * r.gamma(0.45, 1.3, len(t))
        panel = np.array([172, 236, 318, 409, 533, 690, 871, 1130, 1480, 1900, 2450.])
        pick = r.integers(len(panel), size=(3, len(t)))
        for row in pick:
            grains(n, t, panel[row] * np.exp(r.normal(0, 0.03, len(t))), 0.014 * (400 / panel[row]) ** 0.5, hits * (panel[row] / 300) ** -0.35, wrap=True, attack=0.0004, phase=r.uniform(0, 1, len(t)), out=x)
        return grains(n, t, spread(r, 2500, 7000, len(t)), 0.0006, 0.35 * hits, wrap=True, out=x)
    x = 0.8 * noise(n, curve([(200, -18), (900, -8), (3500, 0), (8000, -2), (14000, -12)]), r) * f
    return bubbles(n, seconds, 700, r, 1100, 7500, x, 1.5)


def drip(r, i=0):
    """One drop from a branch or a gutter into a puddle."""
    n = int(SR * 0.25)
    f = 640 * 1.19 ** i * float(spread(r, 0.96, 1.04, 1)[0])       # every drop finds another puddle
    x = grains(n, [0.004], 2600, 0.0008, 0.5)
    return grains(n, [0.012 + 0.012 * r.random()], f, 14 / f, 1.0, bend=0.07, attack=0.002, out=x)


def thunder(where, r):
    """Lightning is miles of crooked wire, and every bend is heard at its own time. Each piece gives an N-shaped
    push; the pieces are added at the moment they arrive, and air eats the top on the way (Few, 1969)."""
    near, high, seconds, cut = {'near': (280, 2600, 4.5, 3.0), 'mid': (1900, 3400, 5.0, 6.0), 'far': (6500, 4300, 5.2, 8.0)}[where]
    n = int(SR * (seconds + 0.5))
    m = 5200
    # a crooked channel: up into the cloud, then along it
    turn = np.cumsum(r.normal(0, 0.16, (m, 3)), 0)
    turn -= np.linspace(0, 1, m)[:, None] * turn[-1] * 0.7
    step = turn * 0.6 + r.normal(0, 0.8, (m, 3))
    step[:, 2] += np.where(np.arange(m) < m * 0.45, 1.2, 0.1)
    step[:, 0] += np.where(np.arange(m) < m * 0.45, 0.0, r.choice([-1, 1]) * 0.9)
    step /= np.linalg.norm(step, axis=1)[:, None]
    p = np.cumsum(step * (high * 1.7 / m), 0) + [near, 0, 0]
    d = np.linalg.norm(p, axis=1)
    t = (d - d.min()) / 343 + 0.02
    seg = p[1:] - p[:-1]
    face = np.abs(np.einsum('ij,ij->i', seg, p[1:])) / (np.linalg.norm(seg, axis=1) * d[1:])
    a = (1 - face) ** 2 * (d.min() / d[1:]) * np.exp(r.normal(0, 0.5, m - 1))     # a wire is loudest from the side
    x = np.zeros(n)
    i = (t[1:] * SR).astype(int)
    ok = i < n - 2000
    np.add.at(x, i[ok], a[ok] * r.choice([1, 1, -1], ok.sum()))
    w = int(SR * {'near': 0.0035, 'mid': 0.006, 'far': 0.009}[where])
    pulse = np.linspace(1, -1, w)
    x = np.convolve(x, pulse)[:n]
    if where == 'near':
        x = eq(x, curve([(28, -8), (60, -3), (180, 0), (700, -3), (2500, -9), (8000, -22)]))
        x += 0.9 * x.std() * 6 * burst(n, 0.015, 0.002, 0.03, 0.35, [(300, -6), (1500, 0), (5000, -4), (12000, -16)], r, 0.25, 700)
    else:
        x = eq(x, curve([(25, -8), (50, 0), (110, -1), (260, -8), (700, -20), (2500, -46)] if where == 'mid' else [(22, -6), (42, 0), (80, -4), (170, -16), (500, -40)]))
    x = room(x, cut * 0.45, r, 0.45, 300 if where != 'near' else 900, pre=0.05)[:n]
    s = np.arange(n) / SR
    return x * np.clip((n / SR - s) / 2.0, 0, 1) ** 1.5


def stream(r, seconds=8):
    """A brook over stones."""
    n = int(SR * seconds)
    x = 0.12 * noise(n, curve([(120, -8), (400, 0), (1200, -3), (4000, -12), (10000, -28)]), r)
    bubbles(n, seconds, 420, r, 380, 2600, x, 1.0, slow(n, 1.2, r, 0.3, 1))
    return bubbles(n, seconds, 60, r, 210, 700, x, 1.2, slow(n, 0.7, r, 0.1, 1))


def falls(r, seconds=8):
    """Water over a low dam: a broad rush, lumps in it, bubbles below."""
    n = int(SR * seconds)
    x = noise(n, curve([(60, -9), (180, -1), (500, 0), (1500, -3), (5000, -10), (14000, -22)]), r) * slow(n, 3.0, r, 0.75, 1)
    x += 0.5 * noise(n, curve([(90, -4), (240, 0), (700, -10)]), r) * slow(n, 6.0, r, 0.2, 1)
    return bubbles(n, seconds, 160, r, 260, 1400, x, 1.5, slow(n, 1.0, r, 0.4, 1))


def shore(r, seconds=11):
    """Small waves on sand and roots: run up, sigh back, a few bubbles."""
    n = int(SR * seconds)
    x = np.zeros(n)
    k = 0.0
    while k < seconds - 1.2:
        up, back = r.uniform(0.35, 0.6), r.uniform(0.7, 1.2)
        a = db(r.normal(0, 3))
        i = np.arange(n) / SR
        u = (i - k) % seconds
        e = np.clip(u / up, 0, 1) ** 2 * np.clip(1 - (u - up) / back, 0, 1) ** 1.6 * (u < up + back)
        x += a * e * noise(n, curve([(150, -9), (500, -1), (1300, 0), (3500, -9), (9000, -24)]), r)
        m = r.poisson(26)
        t = (k + up * 0.7 + r.gamma(1.5, 0.22, m)) % seconds
        f = spread(r, 420, 2400, m)
        grains(n, t, f, 12 / f, 1.1 * a * r.gamma(0.7, 1, m), wrap=True, bend=0.15, attack=1 / f, out=x)
        k += up + r.uniform(0.9, 2.0)
    return x + 0.05 * noise(n, curve([(100, -4), (300, 0), (1500, -14), (6000, -34)]), r)


ONCE = {  # name: (function, count, arguments, trim floor dB)
    'leaves/curb': (curb_leaves, 6, (), -42), 'cafe/cup': (cup, 8, (), -50), 'cafe/steam': (steam, 2, (), -50), 'cafe/grinder': (grinder, 1, (), -50),
    'cafe/chair': (chair, 4, (), -50), 'door/shop_bell': (shop_bell, 3, (), -52), 'door/wood': (door, 3, ('wood',), -52), 'door/glass': (door, 3, ('glass',), -52),
    'bird/crow': (crow, 8, (), -50), 'bird/goose': (goose, 12, (), -46), 'bird/jay': (jay, 4, (), -50), 'bird/nuthatch': (nuthatch, 4, (), -50), 'bird/wings': (wings, 3, (), -46),
    'weather/drip': (drip, 8, (), -50), 'weather/thunder_near': (thunder, 2, ('near',), -55), 'weather/thunder_mid': (thunder, 2, ('mid',), -55), 'weather/thunder_far': (thunder, 2, ('far',), -55),
    'train/horn': (train_horn, 1, (), -60)}
LOOPS = {
    'wind/leaves_calm': (wind_leaves, (False,)), 'wind/leaves_gust': (wind_leaves, (True,)), 'wind/bare': (wind_bare, ()), 'wind/open': (wind_open, ()), 'wind/pine': (wind_pine, ()),
    'road/far': (road_far, ()), 'people/campus': (murmur, ('campus',)), 'cafe/room': (murmur, ('room',)),
    'insects/field': (crickets, ()), 'machine/leaf_blower': (leaf_blower, ()), 'machine/condenser': (fan, ('condenser',)), 'machine/kitchen': (fan, ('kitchen',)),
    'machine/transformer': (fan, ('transformer',)), 'machine/cooler': (fan, ('cooler',)), 'train/roll': (train_roll, ()),
    'rain/leaves': (rain, ('leaves',)), 'rain/roof': (rain, ('roof',)), 'rain/car': (rain, ('car',)), 'rain/ground': (rain, ('ground',)), 'water/stream': (stream, ()), 'water/falls': (falls, ()), 'water/shore': (shore, ())}


def one(name):
    if name in LOOPS:
        fn, a = LOOPS[name]
        return fn(*a, rng(name))
    if name.startswith('bell/'):
        return [trim(bell(name[5:], rng(name)), -58)]
    fn, count, a, floor = ONCE[name]
    return [trim(fn(*a, rng(name, i), **({'i': i} if fn is drip else {})), floor) for i in range(count)]


NAMES = list(LOOPS) + ['bell/' + k for k in BELLS] + list(ONCE)


def make():
    from multiprocessing import Pool
    with Pool() as p:
        return dict(zip(NAMES, p.map(one, NAMES, 1)))
