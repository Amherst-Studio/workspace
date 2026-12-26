"""The insides of ten rooms: the air of each, people talking, machines and clocks, and the things that get handled."""
import numpy as np
from snd import SR, rng, db, curve, noise, slow, eq, ring, grains, poisson, spread, bump, rough, trim, room
from vehicles import hit, burst
from places import talk


def rms(x):
    return np.sqrt(np.mean(x * x)) + 1e-12


def air(n, pts, r, a=1.0, turn=0.0, depth=0.0):
    """A layer of moving air: shaped noise, swelling turn times a second by the share depth."""
    x = a * noise(n, curve(pts), r)
    return x * slow(n, turn, r, 1 - depth, 1) if turn else x


def hum(n, parts, r):
    """Steady tones of motors and mains: [(Hz, strength)], each moved to a whole number of waves in the loop."""
    t = np.arange(n) / n
    return sum(a * np.sin(2 * np.pi * round(f * n / SR) * t + r.uniform(0, 6.28)) for f, a in parts)


def modes(n, t, f0, parts, r, a=1.0, out=None, wrap=False, attack=0.0003, loose=0.004):
    """One knock on a thing with its own resonances: parts are (times f0, dB, decay ms)."""
    out = np.zeros(n) if out is None else out
    for m, g, ms in parts:
        grains(n, t, f0 * m * (1 + loose * r.normal()), ms / 1000 * r.uniform(0.8, 1.2), a * db(g + r.normal(0, 2)),
               attack=attack, phase=r.uniform(0, 1), wrap=wrap, out=out)
    return out


def scrape(n, t0, d, pts, r, a=1.0, hz=90, power=1.5):
    """One thing dragged over another: noise whose strength jerks with every catch."""
    return a * bump(n, t0, d * 0.25, d * 0.45, d * 0.3) * rough(n, hz, r, power) * noise(n, curve(pts), r)


# ---------- beds: the quiet air of each room ----------
def bed_restaurant(n, r):
    """The oven's fan pushing warm air, and the flame's low unrest behind it."""
    x = air(n, [(60, -18), (200, -1), (420, 0), (900, -5), (2200, -18), (8000, -36)], r, 1, 0.5, 0.15)
    x += air(n, [(30, -10), (55, 0), (110, -4), (240, -20)], r, 0.7, 7, 0.35)
    return x + hum(n, [(118, 0.06), (236, 0.03)], r)


def bed_books(n, r):
    """Still air between shelves of paper, and an old iron radiator ticking now and then as it warms."""
    x = air(n, [(50, -8), (130, 0), (300, -5), (800, -17), (2500, -32), (9000, -48)], r, 1, 0.3, 0.15)
    for t in (1.3, 1.95, 4.4, 6.1):
        modes(n, [t + r.uniform(-0.1, 0.1)], 1900 * r.uniform(0.9, 1.1), [(1, 0, 6), (1.71, -5, 4), (0.43, -6, 14)], r, 0.45, x, True)
    return x


def bed_cafe(n, r):
    """A low fan in the ceiling and the compressor of the cake case humming."""
    x = air(n, [(50, -10), (110, 0), (250, -3), (700, -13), (2500, -24), (9000, -40)], r, 1, 0.4, 0.12)
    x += hum(n, [(60, 0.22), (120, 0.36), (180, 0.14), (240, 0.09), (360, 0.035)], r) * slow(n, 0.3, r, 0.85, 1)
    return x + air(n, [(900, -30), (3000, -4), (6000, 0), (12000, -14)], r, 0.035)


def bed_library(n, r):
    """A tall soft hall: slow air from far grilles, its top eaten by carpet, books and height."""
    x = air(n, [(35, -14), (80, -1), (160, 0), (300, -5), (700, -20), (2000, -34), (8000, -52)], r, 1, 0.45, 0.35)
    x = room(x, 2.2, r, 0.7, 900, wrap=True, pre=0.04)
    return x / rms(x) + air(n, [(400, -12), (1500, 0), (5000, -10), (10000, -24)], r, 0.03, 0.4, 0.4)


def bed_garage(n, r):
    """Hard walls and a high roof: tube ballasts buzzing at 120 Hz and air drawn under the big door."""
    x = air(n, [(45, -8), (100, 0), (350, -7), (1200, -13), (4000, -23), (10000, -36)], r, 0.8, 0.3, 0.1)
    x += hum(n, [(120 * k, 0.24 * k ** -0.75 * (1.5 if k % 2 == 0 else 1)) for k in range(1, 22)], r)
    x += air(n, [(200, -28), (480, -3), (620, 0), (800, -6), (1800, -24)], r, 0.55, 0.45, 0.8)
    x += air(n, [(1500, -20), (3500, 0), (9000, -10)], r, 0.09, 0.45, 0.8)
    return room(x, 1.8, r, 0.45, 3500, wrap=True, pre=0.02)


def bed_diner(n, r):
    """The extractor hood over the griddle, broad and close, with a loose filter plate buzzing in it."""
    x = air(n, [(60, -14), (150, -2), (400, 0), (1200, -3), (2500, -12), (9000, -30)], r, 1, 0.8, 0.08)
    x += hum(n, [(172, 0.1), (344, 0.06), (516, 0.03)], r)
    t = np.arange(0, n / SR - 1e-6, n / SR / round(n / SR * 29))
    a = 0.085 * slow(n, 0.6, r, 0.15, 1)[(t * SR).astype(int)] * r.uniform(0.6, 1, len(t))
    for f, g in ((1740, 1), (2630, 0.6), (970, 0.5)):
        grains(n, t + r.normal(0, 0.0015, len(t)), f, 0.004, a * g, wrap=True, out=x)
    return x


def bed_shop(n, r):
    """A row of cooler compressors, none quite in step so they beat slowly, under tube lights."""
    s = n / SR
    x = air(n, [(60, -12), (150, -5), (500, 0), (1500, -7), (5000, -17), (12000, -30)], r, 0.55, 0.5, 0.1)
    for k, a in ((0, 0.3), (2, 0.24), (5, 0.18)):               # whole beats per loop
        f = 118 + k / s
        x += hum(n, [(f, a), (2 * f, a * 0.55), (3 * f, a * 0.3), (4 * f, a * 0.12)], r)
    return x + hum(n, [(120 * k, 0.05 * k ** -0.5) for k in range(8, 34, 2)], r)


def bed_barber(n, r):
    """A small quiet room with one little fan: five blades, their tone and a thin rush."""
    x = air(n, [(100, -20), (300, -7), (900, 0), (2200, -4), (5000, -13), (12000, -28)], r, 1, 23, 0.12)
    x += air(n, [(30, -6), (80, 0), (250, -12), (900, -30)], r, 0.6)
    return x + hum(n, [(115, 0.17), (230, 0.08), (345, 0.03)], r)


def bed_dining(n, r):
    """A big dining hall: ventilation in the roof and the kitchen rumbling behind two walls."""
    x = air(n, [(50, -12), (120, -4), (350, -2), (800, 0), (1600, -8), (4000, -20), (10000, -36)], r, 1, 0.4, 0.12)
    x = room(x, 2.0, r, 0.6, 2500, wrap=True, pre=0.035)
    x /= rms(x)
    return x + air(n, [(25, -8), (45, 0), (75, -2), (140, -14), (400, -36)], r, 0.9, 1.6, 0.6)


def bed_tower(n, r):
    """A high floor: wind leaning on the panes in slow swells, a faint moan at a seal, and the ventilation."""
    gust = slow(n, 0.28, r, 0.18, 1) ** 1.3
    x = air(n, [(35, 0), (70, -1), (150, -9), (350, -17), (900, -25), (3000, -36), (9000, -50)], r, 1.1) * (0.35 + gust)
    for f, g, turn in ((262, 0.42, 0.3), (388, 0.30, 0.45)):
        m = noise(n, lambda hz, f=f: 1 / (1 + ((hz - f) / 7.0) ** 2), r)
        i = np.arange(n) + np.cumsum((lambda w: w - w.mean())(slow(n, turn, r, -1, 1))) * 0.06
        j = np.floor(i).astype(int)
        x += g * (m[j % n] + (m[(j + 1) % n] - m[j % n]) * (i - j)) * gust
    x += air(n, [(300, -16), (1200, -3), (3000, 0), (7000, -12)], r, 0.16, 0.28, 0.6)
    return x + air(n, [(100, -14), (450, 0), (1500, -12), (6000, -30)], r, 0.25)


# ---------- people ----------
def voices(n, r, people, bases, hall):
    """People talking low, none of it words. In the hall a pool of talkers stands at many places and moments."""
    pool = [talk(n, r, busy=0.9 if hall else 0.55) for _ in range(bases)]
    x = np.zeros(n)
    for k in range(people):
        d = r.uniform(0, 1) ** 0.7 if hall else r.uniform(0, 0.5)
        v = np.roll(pool[k % bases], r.integers(n))
        v = ring(v, curve([(120, -8), (300 * r.uniform(0.8, 1.2), 0), (1500 - 700 * d, -2), (3600 - 1600 * d, -12 - 10 * d), (9000, -42)]))
        x += v / rms(v) * db(-13 * d + r.normal(0, 1))
    x /= rms(x)
    if hall:
        x = room(x, 1.3, r, 0.65, 3200, wrap=True, pre=0.025)
    else:
        x = room(x, 0.45, r, 0.35, 3500, wrap=True, pre=0.006)
    return x / rms(x) + air(n, [(50, -4), (120, 0), (400, -10), (2000, -24), (8000, -46)], r, 0.05 if hall else 0.02)


# ---------- machines and clocks ----------
def oven(n, r):
    """A deep pizza oven close by: the gas burner's fluttering roar, its fan, a thin hiss at the jets."""
    x = air(n, [(30, -10), (80, 0), (200, -1), (500, -9), (1500, -20), (6000, -36)], r, 1, 11, 0.5)
    x += air(n, [(150, -16), (500, -3), (900, 0), (2500, -10), (8000, -26)], r, 0.45, 0.8, 0.1)
    x += air(n, [(1500, -18), (4000, 0), (7000, -2), (13000, -18)], r, 0.07, 6, 0.3)
    return x + hum(n, [(95, 0.16), (190, 0.09), (285, 0.04), (475, 0.03)], r)


def mixer(n, r):
    """A dough mixer: a slow geared motor, and once a turn the hook slaps the lump against the bowl."""
    s, turns = n / SR, 5
    ph = 2 * np.pi * turns * np.arange(n) / n
    load = 1 + 0.35 * np.cos(ph - 2 * np.pi * turns * 0.3 / s)
    x = hum(n, [(60, 0.16), (120, 0.14), (180, 0.05)], r) + load * hum(n, [(311, 0.06), (622, 0.04), (933, 0.02)], r)
    x += air(n, [(100, -10), (300, 0), (1200, -12), (5000, -28)], r, 0.10) * load
    for k in range(turns):
        t = 0.3 + k * s / turns + r.normal(0, 0.008)
        for f, g, ms in ((68, 0, 60), (104, -2, 50), (171, -5, 35), (265, -10, 22)):
            grains(n, t % s, f * r.uniform(0.95, 1.05), ms / 1000, 0.55 * db(g), attack=0.006, wrap=True, out=x)
        x += np.roll(burst(n, 0.2, 0.012, 0.02, 0.09, [(150, -6), (500, 0), (1500, -9), (5000, -24)], r, 0.22), int((t - 0.2) * SR))
        modes(n, [(t + s / turns * 0.5) % s], 690, [(1, 0, 40), (1.63, -6, 25)], r, 0.05, x, True, 0.004)
    return x


def fridge(n, r):
    """A steel fridge: mains hum from the motor and the purr of the compressor shaking its mounts."""
    s = n / SR
    ph = 2 * np.pi * np.arange(n) / SR
    x = hum(n, [(60, 0.3), (120, 0.5), (180, 0.14), (240, 0.12), (360, 0.05), (480, 0.025)], r)
    x += air(n, [(80, -8), (220, 0), (600, -8), (2000, -22), (8000, -38)], r, 0.18) * (1 + 0.6 * np.sin(round(29 * s) / s * ph))
    return x + air(n, [(800, -18), (2500, 0), (6000, -12)], r, 0.012, 1.5, 0.6)


def fire(n, r):
    """A wood fire: the flames' soft flutter, sap and fibre crackling at uneven gaps, and now and then a pop."""
    s = n / SR
    x = air(n, [(35, -10), (90, 0), (220, -2), (600, -12), (2000, -26), (8000, -42)], r, 0.10, 7, 0.7) * slow(n, 0.6, r, 0.6, 1)
    x += air(n, [(1000, -20), (4000, 0), (9000, -6)], r, 0.006, 2, 0.6)
    t = r.uniform(0, 1)
    while t < s:
        for k in range(1 + r.poisson(1.3)):
            u = (t + r.exponential(0.018) * k) % s
            a = min(r.lognormal(-0.3, 0.8), 2.5) * 0.28
            grains(n, u + r.uniform(0, 0.0012, 5), spread(r, 1100, 7500, 5), spread(r, 0.00025, 0.0016, 5), a * r.uniform(0.4, 1, 5), wrap=True, attack=0.0001, phase=r.uniform(0, 6, 5), out=x)
        t += r.gamma(0.7, 0.19)
    for u in (1.7, 5.9):
        u += r.uniform(-0.3, 0.3)
        grains(n, u + r.uniform(0, 0.002, 14), spread(r, 350, 3500, 14), spread(r, 0.001, 0.009, 14), 0.55 * r.uniform(0.3, 1, 14), wrap=True, attack=0.0002, phase=r.uniform(0, 1, 14), out=x)
    return x


def tall_clock(n, r):
    """A long-case clock: the escape wheel strikes the pallets once a second, tick and tock, in a long wooden case."""
    x = air(n, [(60, -6), (200, 0), (900, -16), (5000, -40)], r, 0.0009)
    for k in range(4):
        tock = k % 2
        t = 0.2 + k + (0.012 if tock else 0)
        modes(n, [t], 2450 if not tock else 1750, [(1, 0, 1.6), (1.57, -4, 1.1), (2.33, -7, 0.8)], r, 0.55, x, True, 0.0002, 0.002)
        modes(n, [t + 0.0015], 1.0, [(196 if not tock else 165, 0, 90), (337 if not tock else 291, -4, 65), (523, -8 - 3 * tock, 45), (868 if not tock else 741, -13, 28), (112, -7, 130)], r, 0.22, x, True, 0.001, 0.003)
    return x


def clock(n, r):
    """A small wall clock: two thin ticks in a plastic case."""
    x = air(n, [(60, -6), (200, 0), (900, -16), (5000, -36)], r, 0.0007)
    for k in range(2):
        modes(n, [0.25 + k], 3900 - 500 * k, [(1, 0, 1.2), (1.41, -5, 0.9), (0.62, -8, 2.2)], r, 0.4, x, True, 0.0002)
        modes(n, [0.2512 + k], 1250 - 110 * k, [(1, 0, 8), (1.83, -6, 5)], r, 0.07, x, True, 0.0004)
    return x


def compressor(n, r):
    """A piston compressor: about fourteen strokes a second, valve slap and thud, and the tank ringing under them."""
    s = n / SR
    beats = int(round(14 * s))
    x = hum(n, [(60, 0.05), (120, 0.08), (240, 0.03)], r)
    for k in range(beats):
        t = (k * s / beats + 0.01 + r.normal(0, 0.0015)) % s
        a = (1.0, 0.82)[k % 2] * r.uniform(0.85, 1.1)
        modes(n, [t], 1.0, [(72, 0, 22), (141, -3, 18), (233, -7, 13)], r, 0.35 * a, x, True, 0.002, 0.02)
        modes(n, [t], 1.0, [(431, -2, 55), (1127, -9, 40), (1873, -15, 25)], r, 0.11 * a, x, True, 0.0008, 0.002)
        grains(n, t + 0.02 + r.uniform(0, 0.001, 7), spread(r, 1200, 4800, 7), 0.0022, 0.09 * a * r.uniform(0.3, 1, 7), wrap=True, out=x)
    return x + air(n, [(200, -12), (700, 0), (3000, -6), (9000, -24)], r, 0.07) * (1 + 0.7 * np.sin(2 * np.pi * beats * np.arange(n) / n))


def griddle(n, r):
    """Fat on a hot plate: thousands of tiny steam bubbles bursting, thicker where the food lies."""
    s = n / SR
    x = air(n, [(800, -20), (3000, -4), (6500, 0), (12000, -10)], r, 0.03, 5, 0.6)
    env = slow(n, 1.1, r, 0.25, 1)
    for rate, lo, hi, short, long, a in ((2600, 2500, 11000, 0.00012, 0.0007, 0.07), (260, 1200, 5000, 0.0004, 0.002, 0.11)):
        t = poisson(rate, s, r)
        t = t[r.random(len(t)) < env[(t * SR).astype(int)]]
        grains(n, t, spread(r, lo, hi, len(t)), spread(r, short, long, len(t)), a * np.minimum(r.gamma(0.9, 0.9, len(t)), 2.5), wrap=True, attack=0.00008, phase=r.uniform(0, 6, len(t)), out=x)
    return x


def tube(n, r):
    """A tired fluorescent ballast: the iron core singing at 120 Hz and far up its harmonics."""
    x = hum(n, [(120 * k, k ** -0.8 * (1.8 if k in (2, 5, 9, 17, 26) else 0.6)) for k in range(1, 46)], r)
    x += hum(n, [(60, 0.15)], r)
    return x * slow(n, 2, r, 0.88, 1) + air(n, [(1500, -20), (4000, 0), (10000, -10)], r, 0.04) * np.abs(hum(n, [(60, 1.0)], r)) ** 3


def clippers(n, r):
    """A barber's clippers: a magnet shakes the blade 120 times a second; the pitch holds, the voice thickens in hair."""
    load = np.clip(slow(n, 1.3, r, -0.8, 1.2), 0, 1)
    t = np.arange(n) / SR
    lo = sum(np.sin(2 * np.pi * 120 * k * t + 1.7 * k * k) * a for k, a in ((1, .5), (2, .45), (3, .25), (4, .15), (5, .12), (6, .1)))
    hi = sum(np.sin(2 * np.pi * 120 * k * t + 0.9 * k * k) * np.exp(-((np.log(120 * k / 2600)) / 0.75) ** 2) * 0.17 for k in range(7, 70))
    teeth = air(n, [(1500, -20), (3500, 0), (7000, -2), (13000, -16)], r, 0.22) * (0.25 + np.maximum(0, np.sin(2 * np.pi * 120 * t)) ** 4 * 2)
    return lo * (1 + 0.6 * load) + (hi + teeth) * (1 - 0.35 * load)


def dishwasher(n, r):
    """A conveyor dishwasher behind a wall: jets sloshing over the racks, the pump droning, all of it dull."""
    x = air(n, [(70, -10), (200, 0), (600, -2), (1500, -10), (4000, -24), (10000, -44)], r, 1, 2.3, 0.6) * slow(n, 0.5, r, 0.6, 1)
    x += air(n, [(40, -8), (90, 0), (250, -10), (900, -30)], r, 0.5, 4, 0.4)
    x += hum(n, [(116, 0.14), (232, 0.08), (348, 0.03)], r)
    for t in poisson(1.6, n / SR, r):
        modes(n, [t], r.uniform(500, 1100), [(1, 0, 30), (1.7, -6, 20), (2.6, -12, 12)], r, 0.13, x, True, 0.002)
    return room(ring(x, curve([(100, 0), (800, 0), (2500, -9), (9000, -28)])), 0.8, r, 0.45, 1500, wrap=True, pre=0.012)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def jukebox(n, r):
    """A record of an invented slow tune: walking-pace bass, brushes, electric piano and vibraphone, through a
    tired loudspeaker in a wooden cabinet. Eight bars of a plain turnaround in E flat, swung in threes."""
    s = n / SR
    beat = s / 32
    at = lambda bar, b: (bar * 4 + int(b) + (2 / 3 if b % 1 else 0)) * beat + 0.03
    chords = [(39, (55, 58, 62, 65)), (36, (55, 58, 63, 65)), (44, (55, 60, 63, 67)), (44, (56, 59, 63, 65)),
              (43, (53, 58, 62, 65)), (36, (52, 58, 62, 67)), (41, (56, 60, 63, 67)), (46, (56, 60, 62, 67))]
    x = np.zeros(n)

    def note(t, m, length, a, parts, attack):
        f = midi(m)
        for mul, g, share in parts:
            grains(n, t % s, f * mul, length * share, a * g, wrap=True, attack=attack, out=x)

    ep = ((1, 1, 1), (1.003, .5, .9), (2, .28, .5), (3, .1, .35), (7.1, .04, .08))
    vib = ((1, 1, 1), (3.98, .16, .25), (10.1, .03, .07))
    for bar, (root, c) in enumerate(chords):
        nxt = chords[(bar + 1) % 8][0]
        for b, m, a in ((0, root, 1), (1.5, root + 12, .45), (2, root + 7, .8), (3.5, nxt + 1, .55)):
            note(at(bar, b), m, 0.45, 0.42 * a, ((1, 1, 1), (2, .5, .6), (3, .2, .35), (4, .08, .2)), 0.012)
        for b, a in ((0, 1), (1.5, .55), (2.5, .7)):
            for k, m in enumerate(c):
                note(at(bar, b) + 0.011 * k, m, 0.55 if b == 0 else 0.25, 0.11 * a, ep, 0.006)
    # the vibraphone answers in short phrases, on notes of the chord under it
    before = 2
    for bar, (root, c) in enumerate(chords):
        for b in ((0.5, 1, 2.5), (1, 2.5, 3), (0, 1.5), (2, 2.5, 3.5))[(bar * 3 + bar // 4) % 4]:
            before = int(np.clip(before + r.choice([-2, -1, 1, 2]), 0, 3))
            note(at(bar, b), c[before] + 12, 0.8, 0.13 * r.uniform(0.8, 1.1), vib, 0.003)
    x *= 1 - 0.12 * (1 + hum(n, [(5.5, 1.0)], r))
    brush = [(900, -22), (2500, -2), (5000, 0), (9000, -14)]
    sweep = air(n, brush, r, 0.018) * (0.6 + 0.4 * np.cos(2 * np.pi * np.arange(n) / SR / (2 * beat)))
    for bar in range(8):
        for b, a, d in ((1, 1, .16), (3, 1, .2), (1.5, .3, .06), (3.5, .45, .07)):
            sweep += np.roll(burst(n, 0.1, 0.012, 0.01, d, brush, r, 0.09 * a), int((at(bar, b) - 0.1) * SR))
        for b in (0, 2):
            note(at(bar, b), 31, 0.11, 0.22, ((1, 1, 1),), 0.004)
    x += sweep
    x = np.tanh(x / rms(x) * 0.45) / 0.45
    x = ring(x, curve([(45, -30), (90, -6), (140, 1), (400, 0), (900, 2), (2200, 2), (3500, -3), (5000, -10), (8000, -32)]))
    x = room(x, 0.5, r, 0.18, 3000, wrap=True)
    return x + hum(n, [(60, 0.012), (120, 0.02), (180, 0.007)], r)


# ---------- things handled ----------
def oven_door(r):
    """A heavy steel flap swung down onto its stop, then the wooden peel pushed over the stone floor of the oven."""
    n = int(SR * 1.0)
    x = hit(n, 0.012, [(80, 200, 5, -6, 40), (250, 900, 9, 0, 75), (1100, 3800, 11, -3, 60)], r, 0.9)
    hit(n, 0.012 + r.uniform(0.04, 0.07), [(250, 900, 6, -6, 30), (1100, 3800, 6, -11, 25)], r, 0.5, x)
    t = r.uniform(0.3, 0.4)
    x += scrape(n, t, r.uniform(0.35, 0.45), [(150, -8), (500, 0), (1600, -3), (4000, -12), (9000, -28)], r, 0.10, 130)
    return hit(n, t + r.uniform(0.42, 0.48), [(180, 420, 5, -2, 25), (600, 1500, 7, -8, 14)], r, 0.45, x)


def cutter(r):
    """A pizza wheel rolled through a baked crust: a run of small breaks, the blade hissing on the board."""
    n = int(SR * 0.85)
    d = r.uniform(0.45, 0.65)
    x = scrape(n, 0.05, d, [(100, -10), (300, 0), (900, -7), (3000, -14), (9000, -30)], r, 0.05, 60)
    t = 0.05 + d * np.sort(r.beta(1.6, 1.6, r.integers(160, 260)))
    grains(n, t, spread(r, 900, 7000, len(t)), spread(r, 0.0003, 0.002, len(t)), 0.2 * r.gamma(0.55, 1, len(t)), phase=r.uniform(0, 6, len(t)), out=x)
    return hit(n, 0.05 + d, [(200, 500, 5, 0, 18), (700, 1800, 6, -9, 9)], r, 0.35, x)


def till(r):
    """The latch of a cash drawer, the drawer running out on its rollers to the stop, and loose coins shaken."""
    n = int(SR * 0.95)
    x = hit(n, 0.01, [(1300, 3000, 7, -4, 7), (3500, 7000, 6, -9, 3)], r, 0.6)
    d = r.uniform(0.22, 0.3)
    x += scrape(n, 0.05, d, [(150, -10), (600, 0), (1800, -5), (6000, -18)], r, 0.07, 160)
    hit(n, 0.05 + d, [(120, 300, 6, -5, 22), (400, 1200, 8, -4, 16), (1500, 3500, 6, -8, 10)], r, 0.7, x)
    for t in 0.06 + d + np.sort(r.gamma(1.4, 0.04, r.integers(9, 16))):
        hit(n, t, [(2200, 4500, 3, 0, 9), (4800, 8500, 3, -5, 5)], r, r.uniform(0.3, 0.7), x)
    return x


def page(r):
    """One page turned: fingers lift the edge, the sheet slides and crinkles, and lands flat."""
    n = int(SR * 0.65)
    d = r.uniform(0.22, 0.34)
    paper = [(500, -22), (1500, -4), (3500, 0), (7000, -3), (12000, -16)]
    x = scrape(n, 0.01, 0.12, paper, r, 0.035, 220, 2.0)
    x += scrape(n, 0.10, d, paper, r, 0.09, 110, 1.6)
    t = 0.05 + (d + 0.08) * r.beta(1.5, 1.5, 70)
    grains(n, t, spread(r, 2000, 8500, 70), spread(r, 0.00015, 0.0006, 70), 0.13 * r.gamma(0.5, 1, 70), phase=r.uniform(0, 6, 70), out=x)
    return x + burst(n, 0.08 + d, 0.008, 0.008, r.uniform(0.07, 0.11), [(200, -14), (700, -3), (2500, 0), (8000, -14)], r, 0.09, 150)


def book(r, i=0):
    """A book laid on a wooden top (a dull clap of covers and board), or slid into a shelf until it meets the back."""
    n = int(SR * 0.65)
    x = np.zeros(n)
    t = 0.012
    if i % 2:
        d = r.uniform(0.16, 0.24)
        x = scrape(n, 0.01, d, [(200, -10), (700, 0), (2500, -4), (7000, -18)], r, 0.09, 90)
        t = 0.01 + d
    hit(n, t, [(75, 180, 5, 0, 30), (200, 600, 8, -2, 18), (700, 1800, 8, -12, 8)], r, 1.0, x)
    x += burst(n, t - 0.004, 0.003, 0.006, 0.045, [(200, -8), (800, 0), (3000, -8), (8000, -22)], r, 0.10)
    return hit(n, t + r.uniform(0.02, 0.06), [(120, 450, 5, -4, 14), (600, 1500, 5, -12, 7)], r, 0.3, x)


def bucket_drip(r, i=0):
    """A drop into a part-filled bucket: the smack, the bubble it drags down ringing upwards, the pail answering."""
    n = int(SR * 0.45)
    f = 520 * 1.13 ** i * r.uniform(0.95, 1.05)
    x = grains(n, [0.005, 0.0062], [3100, 5200], 0.0007, [0.45, 0.25])
    t = 0.014 + 0.014 * r.random()
    grains(n, [t], f, 16 / f, 1.0, bend=r.uniform(0.05, 0.1), attack=0.0025, out=x)
    modes(n, [0.006], r.uniform(220, 300), [(1, -2, 70), (1.62, -6, 55), (2.55, -10, 35)], r, 0.16, x)
    return grains(n, [t + r.uniform(0.07, 0.13)], f * r.uniform(1.5, 2.1), 9 / f, 0.18, bend=0.08, attack=0.001, out=x)


def ladder(r):
    """A shelf ladder pushed along its brass rail: little wheels rumbling, clicking over the joints, then a bump."""
    n = int(SR * 1.5)
    d = r.uniform(0.95, 1.1)
    e = bump(n, 0.02, d * 0.35, d * 0.2, d * 0.45)
    x = e * noise(n, curve([(60, -10), (160, 0), (500, -6), (1500, -12), (5000, -28)]), r) * rough(n, 45, r, 1.0) * 0.16
    x += e * noise(n, lambda hz: sum(g / (1 + ((hz - f) / 14) ** 2) for f, g in ((930, 1), (1610, .6), (2740, .35))), r) * 0.04
    pos = np.cumsum(e) / e.sum()
    k = np.searchsorted(pos, np.arange(0.04, 0.99, 1 / r.uniform(15, 20)))
    for t in k / SR:
        hit(n, t, [(150, 500, 4, 0, 12), (900, 2800, 4, -8, 9)], r, 0.20 * e[int(t * SR)] + 0.03, x)
    return hit(n, 0.02 + d + 0.03, [(90, 250, 5, 0, 40), (600, 1800, 6, -8, 30)], r, 0.55, x)


def creak(r, i=0):
    """Old wood giving under weight: the joint sticks and slips, faster then slower, and the board sounds each slip."""
    d = r.uniform(0.3, 0.7)
    n = int(SR * (d + 0.3))
    chair = i % 2
    rate = np.interp(np.linspace(0, 1, 300), np.linspace(0, 1, 5), r.uniform(45, 130, 5) * (2.1 if chair else 1))
    k = np.cumsum(np.exp(r.normal(0, 0.07, 300)) / rate)
    k = k[k < d]
    a = np.sin(np.pi * np.clip(k / d, 0.03, 0.97)) ** 0.8 * r.uniform(0.5, 1, len(k))
    x = np.zeros(n)
    lo, hi = (380, 2600) if chair else (170, 1400)
    for j, f in enumerate(spread(r, lo, hi, 8)):
        grains(n, k + 0.01, f, 0.006 if chair else 0.010, 0.14 * a * db(-r.uniform(0, 8)), attack=0.0005, out=x)
    return hit(n, 0.012, [(70, 200, 4, 0, 35), (250, 700, 4, -8, 18)], r, 0.18, x)


def impact(r):
    """An air impact wrench on a wheel nut: the hammer inside strikes some twenty times a second, air roars out of
    the handle, the nut and socket ring, then the trigger is let go."""
    n = int(SR * 1.3)
    d = r.uniform(0.65, 0.9)
    rate = r.uniform(18, 25)
    x = burst(n, 0.01, 0.03, d, 0.14, [(300, -18), (1200, -4), (3500, 0), (8000, -4), (14000, -18)], r, 0.17, 60)
    ringf = r.uniform(2100, 2700)
    for t in np.arange(0.07, 0.03 + d, 1 / rate):
        t += r.normal(0, 0.0015)
        hit(n, t, [(110, 320, 4, 0, 12), (800, 2400, 6, -2, 9), (2800, 7500, 5, -7, 4)], r, r.uniform(0.6, 0.9), x)
        modes(n, [t], ringf, [(1, 0, 28), (1.47, -5, 20), (2.09, -9, 14)], r, 0.11, x)
    return x + burst(n, d + 0.07, 0.006, 0.02, 0.22, [(1000, -14), (4000, 0), (9000, -6), (15000, -22)], r, 0.09)


def ratchet(r):
    """A ratchet wrench: two or three swings, the pawl clicking over the teeth on each way back."""
    n = int(SR * 0.95)
    x = np.zeros(n)
    t = 0.01
    f = r.uniform(2300, 3100)
    for k in range(r.integers(2, 4)):
        for j in range(r.integers(6, 11)):
            if t < 0.82:
                modes(n, [t], f, [(1, 0, 5), (1.53, -4, 3.5), (2.37, -6, 2.5), (0.31, -8, 9)], r, 0.4 * r.uniform(0.6, 1), x, loose=0.02)
            t += r.uniform(0.022, 0.034)
        hit(n, min(t + 0.04, 0.84), [(300, 900, 4, 0, 14), (1200, 2500, 4, -6, 10)], r, 0.3, x)
        t += r.uniform(0.09, 0.14)
    return x


def clank(r, i=0):
    """A spanner (or a bolt) let fall on concrete: it rings, hops, rings again, each hop lower and sooner."""
    n = int(SR * 1.1)
    bolt = i % 2
    f = r.uniform(2900, 3900) if bolt else r.uniform(850, 1350)
    parts = [(1, 0, 45 if bolt else 130), (1.59, -2, 35 if bolt else 100), (2.41, -4, 28 if bolt else 75), (3.6, -8, 18 if bolt else 45), (0.53, -7, 30 if bolt else 80)]
    x = np.zeros(n)
    t, gap, a = 0.012, r.uniform(0.15, 0.24), 0.8
    while gap > 0.018 and t < 0.8:
        modes(n, [t], f, parts, r, a * r.uniform(0.6, 1), x, loose=0.012, attack=0.0002)
        hit(n, t, [(100, 400, 4, 0, 10), (4000, 9000, 4, -6, 2)], r, a * 0.6, x)
        t += gap
        gap *= r.uniform(0.5, 0.68)
        a *= r.uniform(0.5, 0.7)
    return x


def airline(r):
    """A quick coupling pulled back: the collar clicks, the trapped air cracks out, the hose end knocks."""
    n = int(SR * 0.7)
    x = hit(n, 0.008, [(1500, 3500, 6, -2, 8), (4000, 8000, 5, -8, 4)], r, 0.45)
    d = r.uniform(0.2, 0.32)
    e = np.exp(-np.maximum(0, np.arange(n) / SR - 0.03) / (d / 4)) * bump(n, 0.028, 0.002, d, 0.08)
    x += 0.28 * e * noise(n, curve([(250, -16), (1200, -3), (3500, 0), (9000, -5), (15000, -18)]), r)
    return hit(n, 0.05 + d + r.uniform(0.04, 0.1), [(150, 450, 5, 0, 18), (900, 2500, 6, -6, 12)], r, 0.35, x)


def spatula(r):
    """A steel scraper drawn across the hot plate: a harsh rasp with the blade singing, and a tap to clear it."""
    n = int(SR * 0.75)
    x = np.zeros(n)
    t = 0.01
    f = r.uniform(1700, 2400)
    for k in range(r.integers(1, 4)):
        d = r.uniform(0.11, 0.19)
        x += scrape(n, t, d, [(500, -18), (2000, -3), (4500, 0), (9000, -9), (15000, -24)], r, 0.09, 200)
        e = bump(n, t, d * 0.3, d * 0.3, d * 0.4) * rough(n, 90, r, 1.5)
        x += 0.03 * e * noise(n, lambda hz, f=f: sum(g / (1 + ((hz - f * m) / 25) ** 2) for m, g in ((1, 1), (1.66, .7), (2.8, .5))), r)
        t += d + r.uniform(0.02, 0.07)
    modes(n, [min(t, 0.6)], f, [(1, 0, 50), (1.66, -5, 35), (2.8, -8, 22), (0.4, -6, 25)], r, 0.3, x)
    return x


def plate(r, i=0):
    """Thick china: a plate set on a stack, one or two more touches as it settles."""
    n = int(SR * 0.6)
    x = np.zeros(n)
    f = r.uniform(1050, 1650)
    t, a = 0.008, 1.0
    for k in range(1 + r.integers(1, 4)):
        modes(n, [t], f, [(1, 0, 38), (1.48, -3, 32), (2.19, -4, 26), (2.83, -8, 18), (3.71, -12, 12)], r, a * 0.4, x, loose=0.02)
        hit(n, t, [(180, 500, 5, -3, 9), (4000, 8000, 4, -12, 2)], r, a * 0.45, x)
        t += r.uniform(0.02, 0.11)
        a *= r.uniform(0.3, 0.7)
        f *= r.uniform(0.95, 1.07)
    return x


def pour(r):
    """Coffee or cocoa into a mug: the stream churns bubbles, and the air left above rings higher as it shortens."""
    n = int(SR * 2.1)
    d = r.uniform(1.6, 1.8)
    e = bump(n, 0.02, 0.15, d - 0.3, 0.2)
    x = 0.028 * e * noise(n, curve([(200, -14), (900, -4), (3000, 0), (7000, -10), (14000, -26)]), r) * rough(n, 70, r, 0.8)
    m = int(1100 * d)
    t = np.sort(r.uniform(0.04, d, m))
    f = 390 * 2.9 ** (t / d) * np.exp(r.normal(0, 0.035, m))
    grains(n, t, f, 0.010, 0.05 * r.gamma(1.2, 0.8, m) * e[(t * SR).astype(int)], attack=0.001, phase=r.uniform(0, 6, m), out=x)
    t = np.sort(r.uniform(0.04, d, int(160 * d)))
    f = spread(r, 700, 2800, len(t))
    grains(n, t, f, 8 / f, 0.09 * r.gamma(0.7, 1, len(t)) * e[(t * SR).astype(int)], bend=0.1, attack=1 / f, out=x)
    for k in range(3):
        u = d + 0.06 + 0.09 * k + r.uniform(0, 0.04)
        grains(n, [u], r.uniform(1000, 1600), 0.012, 0.10 / (k + 1), bend=0.1, attack=0.001, out=x)
    return x


def order_bell(r, i=0):
    """A counter bell hit once on its button: a small steel dome, its partials in beating pairs."""
    n = int(SR * 1.9)
    f = (2150, 2420)[i % 2] * r.uniform(0.99, 1.01)
    x = hit(n, 0.006, [(3000, 9000, 6, -6, 4), (300, 800, 3, -10, 8)], r, 0.35)
    for m, g, ms in ((1, 0, 300), (1.004, -4, 280), (2.71, -7, 130), (2.73, -10, 120), (5.12, -14, 50), (0.5, -18, 180)):
        grains(n, [0.007], f * m, ms / 1000, db(g) * 0.6, attack=0.0003, phase=r.uniform(0, 1), out=x)
    return x


def bottles(n, t0, r, x, a, count):
    """Full bottles knocking on a wire shelf."""
    for t in t0 + np.sort(r.gamma(1.3, 0.055, count)):
        modes(n, [t], spread(r, 1500, 3400, 1)[0], [(1, 0, 22), (2.31, -7, 12), (3.9, -13, 7)], r, a * r.uniform(0.2, 1) * np.exp(-(t - t0) * 6), x, loose=0.02)


def cooler_door(r):
    """A glass cooler door: the magnet seal lets go with a suck, the bottles tremble, and it falls shut again."""
    n = int(SR * 1.35)
    x = hit(n, 0.012, [(70, 180, 4, -5, 25), (300, 900, 6, -5, 14), (1500, 3500, 4, -9, 8)], r, 0.6)
    x += burst(n, 0.015, 0.03, 0.03, 0.2, [(80, -4), (300, 0), (1200, -7), (5000, -16), (11000, -30)], r, 0.09)
    bottles(n, 0.06, r, x, 0.34, r.integers(8, 14))
    t = r.uniform(0.72, 0.85)
    x += burst(n, t - 0.25, 0.22, 0.01, 0.03, [(100, -6), (400, 0), (2000, -16)], r, 0.03)
    hit(n, t, [(60, 160, 5, -5, 38), (200, 700, 8, -2, 22), (900, 2800, 8, -6, 14)], r, 0.8, x)
    bottles(n, t + 0.01, r, x, 0.42, r.integers(8, 14))
    return x


def chime(r):
    """An electronic door chime: two soft notes, falling a third."""
    n = int(SR * 1.5)
    x = np.zeros(n)
    for t, f in ((0.01, 784.0), (0.38, 622.3)):
        for m, g, ms in ((1, 1, 280), (2, .16, 160), (3, .05, 90)):
            grains(n, [t], f * m, ms / 1000, g, attack=0.012, out=x)
    return eq(x, curve([(200, -6), (600, 0), (3000, -6), (8000, -30)]))


def scissors(r):
    """Quick snips: the blades hiss past each other and meet with a thin click."""
    k = r.integers(3, 7)
    n = int(SR * (0.16 * k + 0.15))
    x = np.zeros(n)
    t = 0.01
    f = r.uniform(3200, 4300)
    for j in range(k):
        d = r.uniform(0.035, 0.055)
        x += burst(n, t, d * 0.7, 0.004, 0.012, [(1500, -22), (4000, -3), (7000, 0), (13000, -14)], r, 0.08 * r.uniform(0.6, 1), 400)
        modes(n, [t + d], f, [(1, 0, 7), (1.39, -3, 6), (2.21, -6, 4), (0.52, -9, 8)], r, 0.3 * r.uniform(0.6, 1), x, loose=0.015, attack=0.0001)
        t += d + r.uniform(0.06, 0.11)
    return x


def spray(r):
    """A water spray bottle: the trigger clicks, a puff of fine drops, the spring lets back."""
    n = int(SR * 0.55)
    x = hit(n, 0.006, [(1200, 3000, 5, -4, 6)], r, 0.18)
    d = r.uniform(0.1, 0.22)
    x += burst(n, 0.03, 0.02, d, 0.07, [(1000, -20), (3500, -4), (7000, 0), (11000, -4), (17000, -20)], r, 0.14, 300)
    return hit(n, 0.14 + d + r.uniform(0.02, 0.06), [(800, 2400, 5, -2, 8), (3000, 6000, 3, -10, 3)], r, 0.14, x)


def tap(r):
    """A tap run into a china basin and shut off: the jet, the bubbles it beats in, the bowl's own ring."""
    n = int(SR * 2.4)
    d = r.uniform(1.6, 1.85)
    e = bump(n, 0.03, 0.22, d - 0.3, 0.16)
    x = 0.07 * e * noise(n, curve([(120, -14), (500, -4), (2000, 0), (6000, -5), (13000, -20)]), r) * rough(n, 60, r, 0.7)
    x += 0.035 * e * noise(n, lambda hz: sum(g / (1 + ((hz - f) / 30) ** 2) for f, g in ((410, 1), (760, .7), (1280, .5))), r)
    t = np.sort(r.uniform(0.08, d + 0.05, int(380 * d)))
    f = spread(r, 500, 3800, len(t))
    grains(n, t, f, 9 / f, 0.11 * r.gamma(0.7, 1, len(t)) * e[(t * SR).astype(int)], bend=0.08, attack=1 / f, out=x)
    hit(n, 0.008, [(900, 2600, 5, -4, 14)], r, 0.12, x)
    hit(n, d - 0.02, [(900, 2600, 5, -4, 14)], r, 0.14, x)
    for u in d + np.sort(r.uniform(0.1, 0.45, 4)):
        grains(n, [u], r.uniform(900, 2000), 0.008, 0.12, bend=0.1, attack=0.001, out=x)
    return x


def chair_pump(r):
    """A barber's chair pumped up by foot: each stroke the pedal thuds, oil squeezes past the valve, the ram rises."""
    n = int(SR * 1.5)
    x = np.zeros(n)
    t = 0.012
    for k in range(3):
        d = r.uniform(0.2, 0.27)
        hit(n, t, [(80, 220, 4, 0, 30), (400, 1200, 6, -8, 14)], r, 0.55, x)
        x += burst(n, t + 0.02, d * 0.5, d * 0.2, d * 0.35, [(100, -10), (350, 0), (900, -6), (3000, -16), (9000, -32)], r, 0.06, 110)
        u = np.arange(0, d, 1 / 190.0)
        for f, g in ((520, 1), (840, .6)):
            grains(n, t + 0.03 + u, f * (1 + 0.12 * k + 0.25 * u / d), 0.004, 0.018 * g * np.sin(np.pi * u / d), attack=0.001, out=x)
        hit(n, t + d + 0.04, [(200, 600, 4, -2, 18), (1500, 3500, 4, -10, 7)], r, 0.3, x)
        t += d + r.uniform(0.18, 0.24)
    return x


def tray(r, i=0):
    """A plastic tray put on a steel rail or a table: a flat slap, a short slide, the things on it jumping."""
    n = int(SR * 0.8)
    x = hit(n, 0.012, [(130, 320, 5, -2, 22), (400, 1300, 10, 0, 14), (1500, 3800, 8, -9, 6)], r, 0.8)
    if i % 2:
        modes(n, [0.013], r.uniform(600, 800), [(1, 0, 90), (2.3, -8, 45)], r, 0.16, x)
    x += scrape(n, 0.05, r.uniform(0.12, 0.3), [(200, -10), (900, 0), (3000, -7), (8000, -22)], r, 0.04, 120)
    for t in 0.014 + np.sort(r.gamma(1.2, 0.045, r.integers(4, 10))):
        modes(n, [t], r.uniform(1500, 3800), [(1, 0, 16), (1.71, -5, 10), (2.9, -11, 6)], r, r.uniform(0.04, 0.2), x, loose=0.02)
    return x


def cutlery(r):
    """Forks and knives touching each other: tiny steel bars, high and inharmonic."""
    n = int(SR * 0.6)
    x = np.zeros(n)
    t = 0.006
    for k in range(r.integers(3, 8)):
        f = r.uniform(2100, 4200)
        a = r.uniform(0.25, 1)
        modes(n, [t], f, [(1, 0, 28), (1.47, -3, 20), (2.09, -5, 14), (2.86, -8, 9), (0.57, -10, 18)], r, a * 0.3, x, loose=0.02, attack=0.0001)
        hit(n, t, [(5000, 11000, 3, 0, 1.2)], r, a * 0.3, x)
        t += r.exponential(0.045) + 0.008
        if t > 0.42:
            break
    return x


def lift(r):
    """A lift arriving: the motor's hum winds down, the brake knocks, a soft two-note ding, the doors slide apart."""
    n = int(SR * 3.8)
    t = np.arange(n) / SR
    f = 30 + 90 * np.clip((1.35 - t) / 0.9, 0, 1) ** 0.7
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = bump(n, 0.0, 0.25, 0.85, 0.3)
    x = e * sum(a * np.sin(k * ph + k) for k, a in ((1, .10), (2, .09), (3, .04), (5, .02), (8, .012)))
    x += e * air(n, [(40, -8), (120, 0), (500, -10), (2000, -26)], r, 0.025) * (0.4 + f / 200)
    hit(n, 1.38, [(60, 160, 5, 0, 45), (400, 1200, 5, -10, 15)], r, 0.35, x)
    for u, hz in ((1.62, 988.0), (2.02, 784.0)):
        for m, g, ms in ((1, 1, 330), (2.76, .10, 90), (2, .06, 160)):
            grains(n, [u], hz * m, ms / 1000, 0.17 * g, attack=0.004, out=x)
    d = r.uniform(1.0, 1.15)
    x += scrape(n, 2.35, d, [(60, -8), (200, 0), (700, -6), (2000, -14), (7000, -30)], r, 0.05, 35)
    x += bump(n, 2.35, 0.3, d - 0.6, 0.3) * hum(n, [(210, 0.012), (420, 0.007)], r)
    hit(n, 2.34, [(150, 500, 5, 0, 20), (1200, 3000, 4, -10, 8)], r, 0.2, x)
    return hit(n, 2.38 + d, [(70, 200, 5, 0, 40), (500, 1500, 6, -10, 14)], r, 0.3, x)


def keys(r):
    """Somebody typing a few words on a laptop: small plastic keys bottoming out and coming back."""
    n = int(SR * 1.7)
    x = np.zeros(n)
    t = 0.01
    while t < 1.4:
        for k in range(r.integers(2, 7)):
            if t < 1.45:
                a = r.uniform(0.45, 1)
                hit(n, t, [(180, 450, 3, -4, 9), (1400, 3200, 5, 0, 3), (3500, 7500, 4, -6, 1.6)], r, 0.35 * a, x)
                hit(n, t + r.uniform(0.05, 0.09), [(2000, 6000, 5, 0, 2)], r, 0.11 * a, x)
            t += r.gamma(5, 0.022)
        if t < 1.45:
            hit(n, t, [(150, 380, 4, 0, 14), (900, 2200, 5, -3, 5)], r, 0.4, x)
        t += r.uniform(0.14, 0.3)
    return x


def cough(r, i=0):
    """One held-back cough: the throat bursts open, air rushes through the mouth shape into a cupped hand."""
    n = int(SR * 0.75)
    low = i % 2 == 0
    size = 1.0 if low else 1.2
    f0 = r.uniform(105, 130) if low else r.uniform(200, 250)
    x = np.zeros(n)
    t = 0.01
    for k, a in enumerate((1.0, r.uniform(0.3, 0.6))[:1 if i == 0 else 2]):
        d = r.uniform(0.11, 0.17)
        pts = [(100, -26), (280 * size, -9), (600 * size, 0), (850 * size, -9), (1350 * size * r.uniform(0.9, 1.1), -6), (2600 * size, -10), (4500, -22), (9000, -40)]
        e = np.clip((np.arange(n) / SR - t) / 0.008, 0, 1) * np.exp(-np.maximum(0, np.arange(n) / SR - t - 0.02) / (d * 0.35))
        x += a * e * noise(n, curve(pts), r) * rough(n, 120, r, 0.8) * 0.2
        u, pt = 0.0, []
        while u < d * 0.7:
            pt.append(t + 0.015 + u)
            u += np.exp(r.normal(0, 0.09)) / (f0 * (1.15 - 0.5 * u / d))
        pt = np.array(pt)
        for f, g in ((600 * size, 1), (1300 * size, .55), (2500 * size, .2)):
            grains(n, pt, f, 0.0028, a * 0.11 * g * np.sin(np.pi * np.linspace(0.08, 0.95, len(pt))), attack=0.0005, out=x)
        t += d + r.uniform(0.06, 0.1)
    return eq(x, curve([(80, -3), (500, 0), (1800, -3), (5000, -14), (12000, -30)]))


ONCE = {  # name: (function, count, arguments, trim floor dB)
    'room/oven_door': (oven_door, 3, (), -46), 'room/cutter': (cutter, 3, (), -46), 'room/till': (till, 3, (), -46), 'room/page': (page, 8, (), -40),
    'room/book': (book, 4, (), -46), 'room/bucket_drip': (bucket_drip, 6, (), -46), 'room/ladder': (ladder, 2, (), -46), 'room/creak': (creak, 5, (), -44),
    'room/impact': (impact, 3, (), -46), 'room/ratchet': (ratchet, 3, (), -46), 'room/clank': (clank, 5, (), -48), 'room/airline': (airline, 3, (), -46),
    'room/spatula': (spatula, 4, (), -46), 'room/plate': (plate, 6, (), -46), 'room/pour': (pour, 3, (), -44), 'room/order_bell': (order_bell, 2, (), -50),
    'room/cooler_door': (cooler_door, 3, (), -48), 'room/chime': (chime, 1, (), -48), 'room/scissors': (scissors, 6, (), -44), 'room/spray': (spray, 3, (), -44),
    'room/tap': (tap, 2, (), -46), 'room/chair_pump': (chair_pump, 2, (), -46), 'room/tray': (tray, 5, (), -46), 'room/cutlery': (cutlery, 6, (), -46),
    'room/lift': (lift, 1, (), -50), 'room/keys': (keys, 5, (), -42), 'room/cough': (cough, 4, (), -46)}
INDEXED = {book, bucket_drip, creak, clank, plate, order_bell, tray, cough}     # variants that differ by their number


def loop(fn, seconds, *a):
    return (lambda r: fn(int(SR * seconds), r, *a)), ()


LOOPS = {
    **{'bed/' + f.__name__[4:]: loop(f, 7) for f in (bed_restaurant, bed_books, bed_cafe, bed_library, bed_garage, bed_diner, bed_shop, bed_barber, bed_dining, bed_tower)},
    'voices/few': loop(voices, 12, 5, 5, False), 'voices/hall': loop(voices, 12, 60, 24, True),
    **{'room/' + f.__name__: loop(f, s) for f, s in ((oven, 4), (mixer, 4), (fridge, 4), (fire, 8), (tall_clock, 4), (clock, 2), (compressor, 4),
                                                    (griddle, 6), (tube, 2), (clippers, 3), (dishwasher, 6), (jukebox, 16))}}


def seam(x, w=int(0.05 * SR)):
    """Where on the ring to cut: the 50 ms either side equally loud, about as loud as usual, and a small step."""
    c = np.concatenate([[0], np.cumsum(np.concatenate([x[-w:], x, x[:w]]) ** 2)])
    i = np.arange(0, len(x), 48)
    before, after = 10 * np.log10(c[i + w] - c[i] + 1e-12), 10 * np.log10(c[i + 2 * w] - c[i + w] + 1e-12)
    step = np.abs(x[i] - x[i - 1]) / (np.percentile(np.abs(np.diff(x)), 99) + 1e-12)
    return int(i[np.argmin(np.abs(after - before) + 0.15 * np.abs(after + before - 2 * np.median(after)) / 2 + step)])


def one(name):
    if name in LOOPS:
        fn, a = LOOPS[name]
        x = fn(*a, rng(name))
        return x if name == 'room/jukebox' else np.roll(x, -seam(x))
    fn, count, a, floor = ONCE[name]
    return [trim(fn(*a, rng(name, i), **({'i': i} if fn in INDEXED else {})), floor) for i in range(count)]


NAMES = list(LOOPS) + list(ONCE)


def make():
    from multiprocessing import Pool
    with Pool() as p:
        return dict(zip(NAMES, p.map(one, NAMES, 1)))
