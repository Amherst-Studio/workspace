"""Drivers in a friendly small town: horn taps and pushes, brakes and tyres, a window going down, a startled
word that is no word, a sigh, and music thumping out of an open car window."""
import numpy as np
from snd import SR, rng, db, curve, noise, slow, eq, ring, grains, spread, bump, rough, trim
from vehicles import hit, burst, HORNS
from places import VOWELS
from boat import seam


# ---------- horns ----------
def blow(n, t0, dur, kind, r, x, wobble=0.0):
    """A disc horn pushed once: the partials of vehicles.horn, swelling in 15 ms while the pitch settles from 2 % under."""
    notes, up, rasp, peak = HORNS[kind]
    m = int((dur + 0.025) * SR)
    t = np.arange(m) / SR
    bend = 1 - 0.022 * np.exp(-t / 0.018)
    amp = bump(m, 0, r.uniform(0.012, 0.02), dur - 0.016, 0.025)
    if wobble:                                                  # the hand and the battery are not steady
        v = slow(m, 2.5, r, -1, 1)
        bend = bend * (1 + 0.003 * wobble * v)
        amp = amp * db(1.2 * wobble * v)
    base = 2 * np.pi * np.cumsum(bend) / SR
    y = np.zeros(m)
    for f in notes:
        for h in range(1, int(9000 / f) + 1):
            hz = h * f
            a = (1 / h ** 0.55) * db(-10 * np.log2(max(hz, peak) / peak) + -4 * abs(np.log2(hz / peak))) * (1 if h == 1 else up)
            a *= db(3 * np.cos(h * 2.1 + f))
            w = r.uniform(2, 7)
            y += a * np.sin(hz * base + h * h * 0.31 + 0.05 * rasp * h * np.sin(2 * np.pi * w * t)) / len(notes)
    y += 0.015 * rasp * noise(m, curve([(500, -12), (peak, 0), (9000, -20)]), r)
    i = int(t0 * SR)
    k = min(m, n - i)
    x[i:i + k] += (y * amp)[:k]
    return x


def tap(kind, r, i=0):
    """Two light touches on the wheel: 'hello, the light is green'."""
    n = int(SR * 0.45)
    d, e, gap = r.uniform(0.07, 0.095), r.uniform(0.08, 0.11), r.uniform(0.07, 0.1)
    x = blow(n, 0.002, d, kind, r, np.zeros(n))
    return blow(n, 0.002 + d + gap, e, kind, r, x)


def annoyed(kind, r, i=0):
    """One firm push, or a short one and then a long one."""
    n = int(SR * 0.9)
    if i == 0:
        return blow(n, 0.002, r.uniform(0.58, 0.72), kind, r, np.zeros(n), 0.3)
    x = blow(n, 0.002, 0.11, kind, r, np.zeros(n))
    return blow(n, 0.2, r.uniform(0.55, 0.65), kind, r, x, 0.3)


def long(kind, r, i=0):
    """Leaning on it."""
    n = int(SR * 2.4)
    return blow(n, 0.002, 2.36, kind, r, np.zeros(n), 1.0)


# ---------- tyres, window ----------
def squeal(r, i=0, short=None):
    """Tread blocks sticking and letting go: a few wandering tones that sink as the car slows, over rubber roar."""
    d = short or [0.55, 0.95, 0.7, 0.82, 0.62][i] * r.uniform(0.96, 1.04)
    n = int(SR * d)
    t = np.arange(n) / SR
    env = bump(n, 0, 0.03 if short else 0.07, d * 0.55, d * 0.45 - (0.035 if short else 0.075))
    fall = 1 - (0.08 if short else 0.24) * (t / d) ** 1.5
    x = np.zeros(n)
    tones = np.array([r.uniform(760, 900), r.uniform(950, 1150), r.uniform(1200, 1550)])
    for k, f0 in enumerate(tones):
        f = f0 * fall * (1 + slow(n, 9, r, -0.025, 0.025) + slow(n, 60, r, -0.006, 0.006))
        ph = 2 * np.pi * np.cumsum(f) / SR
        e = slow(n, 6, r, 0.15, 1) * slow(n, 30, r, 0.55, 1)
        x += [1.0, 0.8, 0.55][(k + i) % 3] * e * (np.sin(ph) + 0.3 * np.sin(2 * ph + 1) + 0.12 * np.sin(3 * ph))
    x *= 0.52
    x += 0.24 * noise(n, curve([(100, -20), (300, -2), (550, 0), (900, -3), (2000, -14), (8000, -30)]), r) * rough(n, 70, r, 1.0)
    x += 0.07 * noise(n, curve([(700, -14), (1100, 0), (2500, -6), (7000, -20)]), r) * rough(n, 200, r, 1.0)
    return x * env


def chirp(r, i=0):
    """A tyre breaks loose for a blink."""
    return np.pad(squeal(r, i, r.uniform(0.11, 0.19)), (0, int(SR * 0.05)))


def window(r, i=0):
    """A little geared motor runs the glass down until it meets the rubber."""
    n = int(SR * 1.1)
    t = np.arange(n) / SR
    d = r.uniform(0.82, 0.9)
    load = 1 - 0.03 * t / d - 0.14 * np.clip((t - d + 0.08) / 0.08, 0, 1) + slow(n, 8, r, -0.008, 0.008)
    f = r.uniform(92, 108) * (0.6 + 0.4 * np.clip(t / 0.06, 0, 1) ** 0.5) * load
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(a * np.sin(k * ph + k * k) for k, a in ((1, .35), (2, .5), (3, .25), (6, .4), (7, .3), (12, .14), (19, .06)))
    x *= 0.2 * bump(n, 0.01, 0.03, d - 0.05, 0.025) * slow(n, 14, r, 0.8, 1)
    x += burst(n, 0.01, 0.04, d - 0.06, 0.03, [(200, -14), (900, -2), (2500, 0), (7000, -18)], r, 0.045, 60)
    return hit(n, d + 0.01, [(70, 190, 6, 0, 32), (250, 700, 8, -5, 16), (900, 2500, 6, -16, 6)], r, 0.3, x, 0.002)


# ---------- voices ----------
def vowels(n, t, hz, shapes, amp, size, r, x, breathy=0.0):
    """Pulses of the vocal folds at times t, each ringing four resonances of the mouth (as places.talk)."""
    for k, (g, bw) in enumerate(((0, 80), (-6, 100), (-13, 140), (-19, 220))):
        grains(n, t, shapes[:, k] * size, 1 / (np.pi * bw * (1.2 if size > 1 else 1)), amp * db(g), attack=0.0007, out=x)
    return grains(n, t, hz, 0.004, amp * 0.5, attack=0.001, out=x)


def breath(n, t0, rise, hold, fall, shape, size, r, a):
    """Air through an open mouth: noise with the vowel's resonances."""
    f = np.fft.rfftfreq(n, 1 / SR)
    def mag(hz):
        y = sum(g / np.sqrt(1 + ((hz - q * size) / bw) ** 2) for q, bw, g in zip(shape, (130, 160, 220, 320), (1, 0.7, 0.45, 0.25)))
        return y * np.clip(hz / 300, 0, 1) ** 2 / (1 + (hz / 6000) ** 3)
    return a * noise(n, mag, r) * bump(n, t0, rise, hold, fall)


# syllable, length, pitch line (share of the speaker's own pitch at 0, .3, .6, 1), vowels at those moments, h first
OH = [('oh', 0.42, (1.25, 1.5, 1.2, 0.9), (3, 3, 3, 4), False), ('ah', 0.36, (1.6, 1.45, 1.2, 1.0), (0, 0, 0, 7), False),
      ('hey', 0.5, (1.15, 1.4, 1.55, 1.2), (1, 1, 5, 2), True), ('ugh', 0.38, (1.15, 1.0, 0.85, 0.72), (8, 8, 6, 6), False),
      ('oh', 0.62, (1.1, 1.65, 1.35, 0.95), (8, 3, 3, 4), False), ('ah', 0.52, (1.3, 1.7, 1.25, 0.95), (5, 0, 0, 0), True),
      ('hey', 0.4, (1.5, 1.7, 1.3, 1.05), (1, 1, 1, 2), True), ('ugh', 0.55, (1.35, 1.2, 1.0, 0.8), (6, 8, 8, 4), False)]
# speaker: own pitch, size of the mouth. Even numbers are men, odd are women
WHO = [(112, 1.0), (215, 1.17), (98, 0.95), (195, 1.13), (128, 1.04), (232, 1.2), (105, 0.98), (205, 1.15)]


def oh(r, i=0):
    """A startled, friendly sound after a bump: one vowel with a jump of pitch, no word."""
    _, d, line, v, h = OH[i]
    base, size = WHO[i]
    n = int(SR * (d + 0.12))
    at = [0, 0.3, 0.6, 1]
    t0 = 0.075 if h else 0.012
    t, pt, hz, sh, amp = 0.0, [], [], [], []
    while t < d - t0 + 0.02:
        w = min(1.0, t / (d - t0 + 0.02))
        f = base * np.interp(w, at, line) * (1 + 0.006 * r.standard_normal())
        pt.append(t0 + t)
        hz.append(f)
        sh.append([np.interp(w, at, VOWELS[list(v), k]) for k in range(4)])
        amp.append(np.interp(w, [0, 0.07, 0.3, 0.7, 1], [0.45, 1, 0.95, 0.6, 0.05]) * np.exp(r.normal(0, 0.06)))
        t += 1 / f
    x = vowels(n, np.array(pt), np.array(hz), np.array(sh), np.array(amp), size, r, np.zeros(n))
    x /= np.abs(x).max()
    x += breath(n, 0.008, 0.05, d * 0.3, d * 0.6, VOWELS[v[1]], size, r, 0.012)
    if h:
        x += breath(n, 0.008, 0.03, 0.015, 0.06, VOWELS[v[0]], size, r, 0.09)
    return eq(x, curve([(60, -18), (150, -3), (300, 0), (4000, 0), (9000, -12)]))


def sigh(r, i=0):
    """A long breath let out, the folds only just touching at the start."""
    base, size = [(105, 1.0), (205, 1.15), (120, 1.03)][i]
    shape = VOWELS[[8, 6, 0][i]]
    n = int(SR * 0.9)
    d = r.uniform(0.66, 0.8)
    x = breath(n, 0.02, 0.14, 0.06, d - 0.2, shape, size, r, 0.16) * slow(n, 9, r, 0.75, 1)
    t, pt, hz = 0.07, [], []
    while t < 0.07 + d * 0.55:
        f = base * (1.3 - 0.45 * (t - 0.07) / (d * 0.55)) * (1 + 0.02 * r.standard_normal())
        pt.append(t)
        hz.append(f)
        t += 1 / f
    pt = np.array(pt)
    amp = 0.13 * np.sin(np.pi * np.clip((pt - 0.07) / (d * 0.55), 0.03, 0.97))
    return vowels(n, pt, np.array(hz), np.tile(shape, (len(pt), 1)), amp, size, r, x)


# ---------- music from a car window ----------
def note(x, t0, sig):
    """Lay one note on the ring."""
    np.add.at(x, (int(t0 * SR) + np.arange(len(sig))) % len(x), sig)


def pluck(midi, d, r, bright=1.0, tau=0.3, a=1.0, attack=0.004):
    """A string: harmonics that die the faster the higher they are."""
    f = 440 * 2 ** ((midi - 69) / 12)
    m = int(d * SR)
    t = np.arange(m) / SR
    x = sum((h ** -1.1 * bright ** (h - 1)) * np.sin(2 * np.pi * f * h * t + r.uniform(0, 6)) * np.exp(-t * h ** 0.6 / tau) for h in range(1, min(14, int(6000 / f)) + 1))
    return a * x * np.clip(t / attack, 0, 1) * np.clip((d - t) / 0.02, 0, 1)


def pad(midis, d, r, a=1.0):
    """A soft held chord, two slightly detuned voices to a note."""
    m = int((d + 0.15) * SR)
    t = np.arange(m) / SR
    x = np.zeros(m)
    for k in midis:
        for det in (0.997, 1.003):
            f = 440 * 2 ** ((k - 69) / 12) * det
            x += sum(h ** -1.4 * np.sin(2 * np.pi * f * h * t + r.uniform(0, 6)) for h in range(1, 7))
    return a * x / len(midis) * bump(m, 0, 0.12, d - 0.12, 0.15)


def drum(kind, r, a=1.0):
    """Kick: a skin whose pitch drops. Snare: skin and wires. Hat: a tick of thin metal."""
    if kind == 'kick':
        t = np.arange(int(0.25 * SR)) / SR
        return a * np.sin(2 * np.pi * (62 * t + 1.6 * (1 - np.exp(-t / 0.018)))) * np.exp(-t / 0.075) * np.clip(t / 0.002, 0, 1) * np.clip((0.25 - t) / 0.03, 0, 1)
    d, pts, tau = {'snare': (0.2, [(150, -10), (800, -2), (3000, 0), (9000, -14)], 0.05), 'brush': (0.22, [(600, -12), (2500, 0), (9000, -12)], 0.07),
                   'hat': (0.08, [(2000, -20), (6000, 0), (12000, -4)], 0.018)}[kind]
    m = int(d * SR)
    t = np.arange(m) / SR
    x = noise(m, curve(pts), r) * 0.35 * np.exp(-t / tau)
    if kind == 'snare':
        x += 0.6 * np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.04)
    return a * x * np.clip(t / 0.001, 0, 1) * np.clip((d - t) / 0.02, 0, 1)


def music(which, r):
    """A radio band heard from the pavement through one open window: the door panels boom and buzz on the
    bass, the top is soft. Plain progressions made up for this, no tune on top and no voice."""
    bpm, per, bars = {'a': (100, 4, 4), 'b': (75, 3, 4), 'c': (120, 4, 4)}[which]
    beat = 60 / bpm
    n = int(round(SR * beat * per * bars))
    bass, rest = np.zeros(n), np.zeros(n)
    hum = lambda: r.normal(0, 0.004)
    if which == 'a':        # easy funk: Dm7 G7 Dm7 Cmaj7
        for bar, (root, ch) in enumerate([(38, (60, 65, 69)), (43, (59, 65, 67)), (38, (60, 65, 72)), (36, (59, 64, 67))]):
            T = bar * per * beat
            for s, up, ln in ((0, 0, 0.9), (1.5, 12, 0.35), (2.0, 0, 0.45), (2.75, 7, 0.35), (3.5, 10, 0.4)):
                note(bass, T + s * beat + hum(), pluck(root + up, ln * beat, r, 0.75, 0.5))
            for s in (0, 1.75, 2.5):
                note(bass, T + s * beat, drum('kick', r, 1.0))
            for s in (1, 3):
                note(rest, T + s * beat, drum('snare', r, 0.9))
            for s in range(16):
                swing = 0.02 if s % 2 else 0.0
                note(rest, T + (s / 4 + swing) * beat + hum(), drum('hat', r, 0.4 if s % 4 == 0 else 0.22))
            for s in (0.5, 1.5, 2.25, 3.5):
                for m in ch:
                    note(rest, T + s * beat + hum(), pluck(m, 0.16, r, 0.85, 0.12, 0.2))
    elif which == 'b':      # slow country waltz: G C D G
        for bar, (root, ch) in enumerate([(43, (55, 59, 62, 67)), (36, (55, 60, 64, 67)), (38, (57, 62, 66, 69)), (43, (55, 59, 62, 71))]):
            T = bar * per * beat
            note(bass, T + hum(), pluck(root, 1.7 * beat, r, 0.65, 0.8, 1.1))
            note(bass, T + 2.5 * beat + hum(), pluck(root + 7, 0.5 * beat, r, 0.65, 0.5, 0.7))
            note(bass, T, drum('kick', r, 0.7))
            for s in (1, 2):
                note(rest, T + s * beat, drum('brush', r, 0.55))
                for k, m in enumerate(ch):
                    note(rest, T + s * beat + 0.012 * k + hum(), pluck(m, 0.9 * beat, r, 0.8, 0.35, 0.22))
            note(rest, T, pad([m - 0 for m in ch[:3]], per * beat, r, 0.09))
    else:                   # light pop: D F#m G Em
        for bar, (root, ch) in enumerate([(38, (62, 66, 69)), (42, (61, 66, 69)), (43, (62, 67, 71)), (40, (59, 64, 67))]):
            T = bar * per * beat
            for s in range(8):
                note(bass, T + s / 2 * beat + hum(), pluck(root + (12 if s == 5 else 0), 0.42 * beat, r, 0.7, 0.4, 1.0 if s % 2 == 0 else 0.7))
            for s in (0, 2, 2.5):
                note(bass, T + s * beat, drum('kick', r, 0.9))
            for s in (1, 3):
                note(rest, T + s * beat, drum('snare', r, 0.75))
            for s in range(8):
                note(rest, T + s / 2 * beat + hum(), drum('hat', r, 0.3))
            note(rest, T, pad(ch, per * beat, r, 0.2))
            for s in (0, 1.5, 3):
                for k, m in enumerate(ch):
                    note(rest, T + s * beat + 0.008 * k, pluck(m + 12, 0.6 * beat, r, 0.7, 0.2, 0.13))
    low = ring(bass, curve([(30, -20), (58, 0), (250, 0), (700, -8), (3000, -20), (8000, -40)]))
    # a loose trim panel: rattles only when the bass pushes hard
    hard = np.tanh(3 * low / np.percentile(np.abs(low), 99))
    env = ring(np.abs(low), curve([(1, 0), (25, 0), (60, -30)]))
    buzz = np.clip(env / np.percentile(env, 99), 0, 1.2) ** 2 * noise(n, curve([(200, -20), (450, 0), (1200, -4), (3000, -20)]), r) * np.clip(hard, 0, 1)
    buzz = ring(buzz, curve([(150, -20), (350, 0), (2000, -3), (5000, -24)]))
    scale = np.sqrt(np.mean(low ** 2))
    top = ring(rest, curve([(60, -24), (150, -7), (400, -2), (1500, 0), (3000, -3), (6000, -18), (12000, -36)]))
    return low + 0.9 * scale / (np.sqrt(np.mean(top ** 2)) + 1e-9) * 0.7 * top + 0.11 * scale / (np.sqrt(np.mean(buzz ** 2)) + 1e-9) * buzz


ONCE = {}  # name: (function, count, arguments, trim floor dB)
for _k in ('small', 'car', 'big', 'bus'):
    ONCE[f'driver/tap_{_k}'] = (tap, 2, (_k,), -50)
    ONCE[f'driver/annoyed_{_k}'] = (annoyed, 2, (_k,), -50)
    ONCE[f'driver/long_{_k}'] = (long, 1, (_k,), -50)
ONCE.update({'driver/squeal': (squeal, 5, (), -46), 'driver/chirp': (chirp, 3, (), -46), 'driver/window': (window, 2, (), -48),
             'driver/oh': (oh, 8, (), -44), 'driver/sigh': (sigh, 3, (), -44)})
LOOPS = {f'driver/music_{_k}': (music, (_k,)) for _k in 'abc'}
NAMES = list(LOOPS) + list(ONCE)


def one(name):
    if name in LOOPS:
        fn, a = LOOPS[name]
        return seam(fn(*a, rng(name)))
    fn, count, a, floor = ONCE[name]
    return [trim(fn(*a, rng(name, i), i=i), floor) for i in range(count)]


def make():
    from multiprocessing import Pool
    with Pool() as p:
        return dict(zip(NAMES, p.map(one, NAMES, 1)))
