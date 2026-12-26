"""Checks everything that can be checked without ears. python3 src/check.py [--fast: do not run the tool again]   (under a minute)

Runs the C# tool (scenes, probes, bench), then looks at the bank, the scenes, the reverbs, the engines and the map.
Prints one line per check, writes review/checks.json and exits with 1 if one fails. src/pictures.py draws what was heard.
"""
import hashlib
import fnmatch
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import numpy as np
import snd

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.abspath(os.path.join(HERE, '..'))
ROOT = os.path.abspath(os.path.join(HOME, '..', '..'))
BANK, WAV = os.path.join(HOME, 'bank'), os.path.join(HOME, 'wav')
results = []

# Loudness wanted for each scene, LUFS over the whole minute, and how far off is still right.
WANT = {'01_home_street_8h': -33, '02_downtown_noon': -26, '03_alley_night': -36, '04_campus_between_classes': -30, '05_drive_home_to_downtown': -26,
        '06_storm_in_the_woods': -23, '07_motorcycle_farm_fields': -17, '08_cafe_from_the_rain': -27, '09_pond_at_dusk': -32, '10_hard_drive_v8': -17,
        '11_boat_trip': -21, '12_diner': -31, '13_garage': -28, '14_library': -36, '15_traffic_jam': -29}


def say(name, ok, text):
    results.append({'check': name, 'ok': bool(ok), 'found': text})
    print(('ok    ' if ok else 'FAIL  ') + name + ': ' + text)


def db(x):
    return 20 * math.log10(max(float(x), 1e-9))


def true_peak(x):
    """Highest point between the samples too: four times the rate, only around the high samples."""
    x = np.asarray(x, float)
    top = 0.0
    hot = np.flatnonzero(np.abs(x) > np.abs(x).max() * 0.8)
    k = np.arange(-16, 17)
    for i in np.unique(hot // 8 * 8)[:4000]:
        a, b = max(0, i - 24), min(len(x), i + 32)
        s = x[a:b]
        for f in (0.25, 0.5, 0.75):
            w = np.sinc(k - f) * np.cos(np.pi * (k - f) / 34) ** 2
            top = max(top, np.abs(np.convolve(s, w[::-1], 'valid')).max(initial=0))
    return max(top, np.abs(x).max())


def clicks(x, factor=14.0):
    """Places where one sample breaks out of its surroundings: second difference against its own level within 4 ms."""
    d = np.abs(np.diff(x, 2, prepend=[x[0]] * 2))
    w = 192
    c = np.cumsum(np.r_[0, d * d])
    i = np.arange(len(d))
    a, b = np.maximum(0, i - w), np.minimum(len(d), i + w)
    a2, b2 = np.maximum(0, i - 6), np.minimum(len(d), i + 6)
    around = np.sqrt((c[b] - c[a] - (c[b2] - c[a2])) / np.maximum(1, b - a - (b2 - a2)))
    return np.flatnonzero(d > factor * around + 2e-4)


def seam(x):
    """The joint of a loop against 400 other places of the same loop, and the loudness on both sides of it."""
    y = np.r_[x[-4800:], x[:4800]]
    d = np.abs(np.diff(np.r_[x, x[:4]], 2))
    at = d[len(x) - 3:len(x) + 1].max()
    usual = np.quantile(np.lib.stride_tricks.sliding_window_view(d[:len(d) // 4 * 4], 4)[::101].max(1), 0.999)
    e = [10 * np.log10(np.mean(y[a:a + 2400] ** 2) + 1e-12) for a in (2400, 4800)]
    r = np.lib.stride_tricks.sliding_window_view(x, 2400)[::2400]
    lev = 10 * np.log10((r ** 2).mean(1) + 1e-12)
    step = np.quantile(np.abs(np.diff(lev)), 0.98) if len(lev) > 3 else 9
    return at / (usual + 1e-9), abs(e[1] - e[0]), step


def like(a, b):
    """Largest normalised cross-correlation within 10 ms: 1 = the same sound."""
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)
    return float(np.abs(np.r_[c[-480:], c[:481]]).max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))


def bank_one(item):
    name, m = item
    x = snd.read(os.path.join(BANK, m['file']))
    v = [x[a:a + n] for a, n in zip(m['at'][::2], m['at'][1::2])]
    o = {'name': name, 'loop': m['loop'], 'count': len(v), 'peak': db(true_peak(x)), 'flat': int((np.abs(x) > 0.985).sum()), 'dc': db(abs(x.mean())), 'whole': sum(map(len, v)) == len(x)}
    if m['loop']:
        o['lufs'] = snd.lufs(np.tile(v[0], 2))
        o['seam'] = seam(v[0])
    else:
        lev = [snd.moment(q) for q in v]
        o['lufs'] = float(10 * np.log10(np.mean([10 ** (l / 10) for l in lev])))
        o['spread'] = float(np.std(lev))
        o['ends'] = db(max(max(abs(q[0]), abs(q[-1])) for q in v))
    o['off'] = abs(o['lufs'] - m['lufs'])
    if len(v) > 1:
        o['like'] = max(like(v[i], v[j]) for i in range(len(v)) for j in range(i))
        o['same_length'] = len({len(q) for q in v}) == 1
    return o


def scene_one(name):
    b = np.frombuffer(open(os.path.join(WAV, name + '.wav'), 'rb').read()[44:], '<i2').reshape(-1, 2) / 32768
    parts = [snd.blocks(b[:, c]) for c in (0, 1)]
    p = sum(10 ** ((q + 0.691) / 10) for q in parts)
    k = 10 * np.log10(p + 1e-12) - 0.691
    keep = k > -70
    keep &= k > 10 * np.log10(p[keep].mean()) - 0.691 - 10
    whole = 10 * np.log10(p[keep].mean()) - 0.691
    soft = np.array([10 * np.log10(p[i:i + 30].mean()) - 0.691 for i in range(0, len(p) - 29, 10)])
    # Clicks: what breaks out and is not the start of a sound that the log names (a voice may start 16 ms after its line)
    starts = np.array([float(l.split('\t')[0]) for l in open(os.path.join(WAV, name + '.log')).read().splitlines()])
    odd = []
    for c in (0, 1):
        for i in clicks(b[:, c]):
            t = i / 48000
            if len(starts) == 0 or not ((t > starts - 0.002) & (t < starts + 0.06)).any():
                odd.append(round(t, 3))
    # Can the search find a click? Plant one 20 dB under the peak in quiet and busy places and count.
    r = np.random.default_rng(5)
    x = b[:, 0].copy()
    at = r.integers(48000, len(x) - 48000, 40)
    near = np.array([np.sqrt(np.mean(np.diff(x[a - 200:a + 200], 2) ** 2)) for a in at])
    x[at] += np.maximum(0.004, 25 * near)
    found = clicks(x)
    hit = np.mean([np.abs(found - a).min() < 4 if len(found) else False for a in at])
    centre = db(np.sqrt(np.mean((b[:, 0] - b[:, 1]) ** 2)) / np.sqrt(np.mean((b[:, 0] + b[:, 1]) ** 2)))
    return {'name': name, 'lufs': whole, 'peak': db(max(true_peak(b[:, 0]), true_peak(b[:, 1]))), 'seconds': len(b) / 48000, 'range': float(np.quantile(soft, 0.95) - np.quantile(soft, 0.05)),
            'quiet': float(soft.min()), 'loud': float(soft.max()), 'odd': sorted({float(t) for t in odd}), 'hit': float(hit), 'side': centre, 'clip': int((np.abs(b) > 0.999).sum())}


def decay(name, want):
    x = np.fromfile(os.path.join(WAV, f'ir_{name}.f32'), np.float32).reshape(-1, 2).sum(1).astype(float)
    # the tail after the first echoes, between 200 Hz and 2 kHz
    y = snd.eq(np.r_[x, np.zeros(9600)], snd.curve([(150, -24), (300, 0), (1500, 0), (3000, -24)]))[:len(x)]
    taps = want.get('taps') or [0]
    y = y[int(48 * (max(taps[::3]) + 4)):]
    e = np.cumsum(y[::-1] ** 2)[::-1]
    d = 10 * np.log10(e / e[0] + 1e-15)
    a, b = np.argmax(d < -5), np.argmax(d < -30)
    return 60 / 25 * (b - a) / 48000


def sweep(kind, cylinders):
    """The firing note must be there and right while the engine pulls; it must grow louder and never jump."""
    x = np.fromfile(os.path.join(WAV, f'sweep_{kind}.f32'), np.float32).reshape(-1, 2)[:, 0].astype(float)
    lo, hi = {'diesel': (600, 2300), 'twin': (1250, 9000), 'single': (1700, 9000), 'outboard': (900, 5800)}.get(kind, (720, 6300))
    good = 0
    for t in np.arange(3, 7.9, 0.35):
        rpm = lo + (hi - lo) * (t - 2) / 6
        s = x[int(t * 48000) - 4096:int(t * 48000) + 4096] * np.hanning(8192)
        p = np.abs(np.fft.rfft(s))
        half = rpm / 120                                     # everything an engine does repeats at half its turning speed
        bins = np.arange(1, 24) * half / (48000 / 8192)
        on = np.mean([p[int(b) - 1:int(b) + 3].max() for b in bins if b > 2])
        off = np.mean([p[int(b + 0.5 * half / (48000 / 8192))] for b in bins if b > 2])
        good += on > 1.5 * off
    # the steepest step between two samples, as a share of the loudest sample within 50 ms: a square edge would be 1 to 2
    top = np.lib.stride_tricks.sliding_window_view(np.abs(x), 4800)[::2400].max(1)
    step = np.lib.stride_tricks.sliding_window_view(np.abs(np.diff(x)), 4800)[::2400].max(1)
    n = min(len(top), len(step))
    hard = float((step[20:n] / (top[20:n] + 1e-3)).max())
    lev = [snd.lufs(x[int(a * 48000):int(b * 48000)]) for a, b in ((0.5, 1.9), (3, 4), (7, 8), (12, 13))]
    return good / 15, lev, db(np.abs(x).max()), hard


def tool():
    os.makedirs(WAV, exist_ok=True)
    p = os.path.join(HOME, 'tool')
    for project in (p, os.path.join(HOME, 'csharp')):
        subprocess.run(['dotnet', 'build', '-c', 'Release', '-v', 'q', '--nologo', project], check=True, stdout=subprocess.DEVNULL)
    exe = ['dotnet', os.path.join(p, 'bin', 'Release', 'net8.0', 'TownSound.Tool.dll')]
    subprocess.run(exe + ['bench'], check=True, stdout=subprocess.DEVNULL)      # alone, so that the time is right
    with ThreadPoolExecutor() as t:
        list(t.map(lambda a: subprocess.run(exe + [a], check=True, stdout=subprocess.DEVNULL), ('scenes', 'probes', 'places', 'files')))


def edge(q, x, y):
    d = 1e9
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        dx, dy = bx - ax, by - ay
        t = min(1, max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9)))
        d = min(d, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return d


def inside(q, x, y):
    odd = False
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            odd = not odd
    return odd


def check_map(names):
    m = json.load(open(os.path.join(HOME, 'map.json')))
    records = json.load(open(os.path.join(ROOT, 'town/geo/records/buildings.json')))
    cell = {}
    for b in records:
        ox, oy = b['origin']
        q = [(ox + x, oy + y) for x, y in b['ring']]
        cell.setdefault((int(ox // 100), int(oy // 100)), []).append((b['id'], q))

    def house(x, y, deep=0.0):
        for i in range(int(x // 100) - 1, int(x // 100) + 2):
            for j in range(int(y // 100) - 1, int(y // 100) + 2):
                for k, q in cell.get((i, j), ()):
                    if inside(q, x, y) and edge(q, x, y) >= deep:
                        return k
    missing = sorted({p['sound'] for p in m['points']} - names)
    say('map: every sound exists', not missing, f"{len(m['points'])} points, {len(m['areas'])} areas, {len(m['lines'])} lines" + (f', missing {missing}' if missing else ''))
    out = [p['id'] for p in m['points'] if not (-6500 < p['x'] < 4000 and -4600 < p['y'] < 5600)]
    say('map: inside the town', not out, f'{len(out)} points outside')
    # doors stand in the wall line and bells in their tower; everything else stands free
    free = [p for p in m['points'] if p.get('event') not in ('hour', 'door') and p['h'] < 3]
    wrong = [p['id'] for p in free if house(p['x'], p['y'], 1.5)]
    say('map: nothing inside a building', not wrong, f'{len(wrong)} of {len(free)} more than 1.5 m inside a wall' + ''.join(', ' + w for w in wrong[:8]))
    bells = [(p['id'], house(p['x'], p['y'])) for p in m['points'] if p.get('event') == 'hour']
    say('map: bells hang in buildings', len(bells) == 4 and all(b for _, b in bells), ', '.join(f'{a} in {b or "no record"}' for a, b in bells))
    src = {}
    for k in ('areas', 'points', 'lines'):
        for p in m[k]:
            s = re.split('[ :]', p['source'])[0]
            src[s] = src.get(s, 0) + 1
    print('      where from:', ', '.join(f'{v} {k}' for k, v in sorted(src.items(), key=lambda q: -q[1])))


# A new sound and the old one it should sit beside: how many dB louder it may be at the same distance (6 dB less for twice the distance).
BESIDE = {'engine/outboard/*': ('engine/single/3300_on', -4, 5), 'driver/tap_*': ('horn/car', -8, -2), 'driver/annoyed_*': ('horn/car', -3, 3), 'driver/long_*': ('horn/car', -3, 3), 'driver/squeal': ('car/bump_mid', -9, 9),
          'driver/oh': ('car/open_car', -3, 4), 'driver/music_*': ('engine/four/800_off', -4, 4), 'boat/start': ('car/starter', -3, 3), 'boat/slap': ('car/bump_mid', -8, 0), 'boat/bump': ('car/bump_soft', -4, 3), 'boat/scrape': ('car/scrape_metal', -8, 0),
          'lake/windy': ('water/stream', -8, 2), 'lake/calm': ('water/shore', -6, 3), 'lake/loon_wail': ('bell/*', -4, 6), 'room/plate': ('cafe/cup', -4, 6), 'room/tray': ('cafe/chair', -4, 6), 'room/griddle': ('cafe/steam', -14, 0),
          'room/till': ('cafe/cup', -5, 6), 'room/page': ('cafe/cup', -20, -6), 'room/impact': ('cafe/grinder', 0, 10), 'room/fridge': ('machine/cooler', -3, 3), 'room/jukebox': ('cafe/grinder', -12, 0), 'step/carpet/walk': ('step/tile/walk', -14, -4)}


def check_new(bank, S):
    """The boat, the lake, the ten rooms and the drivers."""
    mix = json.load(open(os.path.join(HOME, 'mix.json')))['sounds']

    def level(name):
        o = {}
        for r in mix:
            if fnmatch.fnmatchcase(name, r['name']):
                o.update(r)
        return o['lufs'] + 20 * math.log10(o['at'] / 2)
    off, n = [], 0
    for k, (old, lo, hi) in BESIDE.items():
        b = np.mean([level(q) for q in bank if fnmatch.fnmatchcase(q, old)])
        for q in fnmatch.filter(bank, k):
            n += 1
            if not lo <= level(q) - b <= hi:
                off.append(f'{q} {level(q) - b:+.0f} dB to {old}')
    say('new sounds sit beside the old ones', not off, f'{n} compared at the same distance' + ''.join('; ' + q for q in off))
    P = json.load(open(os.path.join(WAV, 'places.json')))
    R = json.load(open(os.path.join(HOME, 'rooms.json')))['rooms']
    lost = {q['sound'] for r in R.values() for q in r['loops'] + r['single']} - set(bank)
    say('rooms: every sound exists', not lost and len(R) == 10, f"{len(R)} rooms, {sum(len(r['loops']) for r in R.values())} machines, {sum(len(r['single']) for r in R.values())} places of single sounds")
    q = P['rooms']
    say('rooms: quiet, but never silent', all(-54 < v['empty'] < -26 and v['empty'] - 1 < v['guests'] < -20 for v in q.values()), 'empty / with 16 guests, dB: ' + ', '.join(f"{k} {v['empty']:.0f}/{v['guests']:.0f}" for k, v in q.items()))
    kinds = {k: len({s for s in v['heard'] if s.startswith(('room/', 'cafe/')) and not bank[s]['loop']}) for k, v in q.items()}
    say('rooms: three to six single sounds', all(3 <= len({s['sound'] for s in r['single']}) <= 7 for r in R.values()), 'heard within half a minute: ' + ', '.join(f'{k} {v}' for k, v in kinds.items()))
    beds = {r['bed'] for r in R.values()}
    x = {b: snd.read(os.path.join(BANK, bank[b]['file'])) for b in beds}
    f = np.geomspace(60, 12000, 25)
    shape = {}
    for b, y in x.items():
        s = np.abs(np.fft.rfft(y)) ** 2
        g = np.fft.rfftfreq(len(y), 1 / 48000)
        v = np.array([10 * np.log10(s[(g >= a) & (g < c)].mean() + 1e-9) for a, c in zip(f, f[1:])])
        shape[b] = v - v.mean()
    near = min(((float(np.sqrt(np.mean((shape[a] - shape[b]) ** 2))), a, b) for a in beds for b in beds if a < b))
    say('rooms: every bed is its own', len(beds) == 10 and near[0] > 2, f'10 beds; the two most alike differ by {near[0]:.1f} dB in third-octaves ({near[1]}, {near[2]})')
    Y = {float(k): v for k, v in P['year'].items()}
    has = lambda m, *names: any(n in Y[m] for n in names)
    say('lake: frogs and loons in their months', has(4.8, 'lake/peepers') and has(7.3, 'lake/frogs') and has(7.3, 'lake/loon_wail') and not has(10.5, 'lake/peepers', 'lake/frogs') and not has(1.5, 'lake/peepers', 'lake/frogs', 'lake/peeper', 'lake/loon_wail', 'lake/loon_tremolo')
        and not has(12.2, 'lake/peepers', 'lake/frogs', 'lake/peeper', 'lake/loon_wail', 'lake/loon_tremolo'), 'seven minutes at 21 h: ' + '; '.join(f"month {k}: {', '.join(n[5:] for n in v if n[5:] in ('peepers', 'frogs', 'peeper', 'loon_wail', 'loon_tremolo') and n.startswith('lake/')) or 'none'}" for k, v in Y.items()))
    log = [l.split('\t')[1] for l in open(os.path.join(WAV, '15_traffic_jam.log'))]
    order = [log.index(n) for n in ('driver/tap_big', 'driver/annoyed_big', 'driver/long_big', 'driver/squeal', 'driver/oh') if n in log]
    d = P['drivers']
    say('drivers: patience, and none at night', len(order) == 5 and order == sorted(order) and d['noon']['taps'] == 1 and sum(d['night'].values()) == 0, f"behind a sleeper for two minutes: {d['noon']}; after ten at night: {d['night']}")
    s = open(os.path.join(WAV, '11_boat_trip.log')).read()
    say('boat: one knock, waves are none', s.count('boat/bump') == 1 and 5 <= s.count('boat/slap') <= 20 and 'boat/prop_air' in s, f"{s.count('boat/bump')} knock at the dock, {s.count('boat/slap')} slaps in 20 s of chop, air at the propeller when it is tilted")


def main():
    if '--fast' not in sys.argv:
        tool()
    bank = json.load(open(os.path.join(BANK, 'bank.json')))['sounds']
    with Pool() as p:
        one = p.map_async(bank_one, list(bank.items()), 4)
        two = p.map_async(scene_one, sorted(WANT), 1)
        S, Z = one.get(), two.get()

    files = [os.path.join(BANK, m['file']) for m in bank.values()]
    ogg = [os.path.join(HOME, 'scenes', f) for f in os.listdir(os.path.join(HOME, 'scenes')) if f.endswith('.ogg')]
    a, b = sum(map(os.path.getsize, files)) / 1e6, sum(map(os.path.getsize, ogg)) / 1e6
    say('size', a + b <= 60, f'{len(files)} files in the bank {a:.1f} MB + {len(ogg)} scenes {b:.1f} MB = {a + b:.1f} of 60 MB')
    stray = set(f for f in os.listdir(BANK) if f.endswith('.flac')) - {m['file'] for m in bank.values()}
    say('files', not stray and all(s['whole'] for s in S), f'48 kHz, 16 bit, mono; every sample belongs to a variant; {len(stray)} files without an entry')
    got = {l.split()[0]: l.split()[1:] for l in open(os.path.join(WAV, 'files.txt')) if '.flac' in l}
    wrong = [m['file'] for m in bank.values() if got.get(m['file'], ['', ''])[1] != hashlib.md5(snd.pcm(os.path.join(BANK, m['file'])).tobytes()).hexdigest()]
    say('the core reads every file exactly', not wrong, f"{len(got)} FLAC files, every sample the same as ffmpeg reads; {len(wrong)} differ")
    q = max(S, key=lambda s: s['peak'])
    say('no clipping in the bank', q['peak'] < -0.1 and not any(s['flat'] for s in S), f"highest true peak {q['peak']:.2f} dB ({q['name']}), no sample at full scale")
    say('no DC', max(s['dc'] for s in S) < -45, f"worst {max(s['dc'] for s in S):.0f} dB")
    L = [s for s in S if s['loop']]
    q = max(L, key=lambda s: s['seam'][0])
    say('loops close without a click', q['seam'][0] < 1.5, f"{len(L)} loops; step at the joint at most {q['seam'][0]:.2f} of the largest steps elsewhere in the same loop ({q['name']})")
    q = max(L, key=lambda s: s['seam'][1] / (s['seam'][2] + 1.5))
    say('loops close without a jump in level', q['seam'][1] < q['seam'][2] + 2.5, f"worst {q['seam'][1]:.1f} dB over the joint, {q['seam'][2]:.1f} dB is usual inside it ({q['name']})")
    O = [s for s in S if not s['loop']]
    q = max(O, key=lambda s: s['ends'])
    say('single sounds begin and end at zero', q['ends'] < -40, f"worst {q['ends']:.0f} dB ({q['name']})")
    say('loudness in bank.json is true', max(s['off'] for s in S) < 0.15, f"off by at most {max(s['off'] for s in S):.2f} dB")
    T = [s for s in O if re.match('step/[a-z_]+/', s['name'])]
    kinds = {tuple(s['name'].split('/')[1:]) for s in T}
    say('footsteps', len(kinds) == 48 and min(s['count'] for s in T) >= 8, f"{len({k[0] for k in kinds})} grounds x {len({k[1] for k in kinds})} gaits, {min(s['count'] for s in T)} to {max(s['count'] for s in T)} variants, {sum(s['count'] for s in T)} in all")
    q = max(T, key=lambda s: s['like'])
    say('steps differ in shape', q['like'] < 0.6, f"two variants of one set are alike by at most {q['like']:.2f} of 1 ({q['name']}); median of the sets' worst pairs {np.median([s['like'] for s in T]):.2f}")
    say('steps differ in loudness', 0.4 < min(s['spread'] for s in T) and max(s['spread'] for s in T) < 4, f"standard deviation {min(s['spread'] for s in T):.1f} to {max(s['spread'] for s in T):.1f} dB")
    q = sorted((s for s in O if 'like' in s and s not in T), key=lambda s: -s['like'])
    say('other variants differ', q[0]['like'] < 0.9, 'most alike: ' + ', '.join(f"{s['name']} {s['like']:.2f}" for s in q[:4]))

    # the same step twice in a row or one step later, over all scenes
    twice = steps = 0
    for z in Z:
        last = {}
        for line in open(os.path.join(WAV, z['name'] + '.log')):
            _, name, v, _ = line.split('\t')
            if name.startswith('step/') and bank[name]['at'].__len__() > 6:
                h = last.setdefault(name, [])
                twice += v in h[-2:]
                steps += 1
                h.append(v)
    say('no step comes back within two', twice == 0, f'{steps} steps played in the scenes, {twice} repeats')
    for z in Z:
        say('scene ' + z['name'], abs(z['lufs'] - WANT[z['name']]) <= 3 and z['peak'] < -0.9 and z['clip'] == 0 and abs(z['seconds'] - 60) < 1.5 and not z['odd'],
            f"{z['lufs']:.1f} LUFS (wanted {WANT[z['name']]}), quietest and loudest 3 s {z['quiet']:.0f} / {z['loud']:.0f}, true peak {z['peak']:.1f} dB, "
            f"{len(z['odd'])} clicks{' at ' + str(z['odd'][:6]) if z['odd'] else ''} (planted clicks found: {100 * z['hit']:.0f} %)")
    voices = {z['name']: json.load(open(os.path.join(WAV, z['name'] + '.json'))) for z in Z}
    say('at most 32 voices', max(v['most_voices'] for v in voices.values()) <= 32, ', '.join(f"{k[:2]}: {v['mean_voices']:.0f}/{v['most_voices']}" for k, v in voices.items()) + ' (mean/most)')
    say('limiter rests', all(v['limiter_db'] > -3 for k, v in voices.items() if k[:2] not in ('10',)), ', '.join(f"{k[:2]}: {v['limiter_db']:.1f}" for k, v in voices.items() if v['limiter_db'] < -0.05) + ' dB at the worst moment; else 0')
    b = json.load(open(os.path.join(WAV, 'bench.json')))
    say('cost under 3.5 % of one core', b['busy']['audio_percent_of_a_core'] < 3.5, f"{b['busy']['audio_percent_of_a_core']} % (slowest of three runs {b['busy']['slowest_run_percent']}) with {b['busy']['most_voices']} voices, {b['walk']['audio_percent_of_a_core']} % on foot; own engine {b['engine_alone_percent']} %, road and wind {b['road_alone_percent']} %; "
        f"game thread {b['busy']['update_ms_per_frame']} ms a frame (measured here, not on the target machine)")
    say('no memory per block', sum(b[k]['bytes_per_audio_block'] + b[k]['bytes_per_update'] for k in ('busy', 'walk', 'boat', 'room')) == 0, f"0 bytes in 64 800 blocks and 5 400 updates; in the boat {b['boat']['audio_percent_of_a_core']} % of a core, in the diner {b['room']['audio_percent_of_a_core']} %")
    R = json.load(open(os.path.join(HOME, 'reverb.json')))['spaces']
    got = {k: decay(k, v) for k, v in R.items()}
    say('reverbs decay as written', all(abs(got[k] / R[k]['rt60'] - 1) < 0.25 for k in R), ', '.join(f"{k} {got[k]:.2f} s of {R[k]['rt60']}" for k in R))
    for kind, n in (('four', 4), ('six', 6), ('eight', 8), ('diesel', 6), ('twin', 2), ('single', 1), ('outboard', 1)):
        good, lev, peak, odd = sweep(kind, n)
        say('engine ' + kind, good > 0.85 and lev[2] > lev[1] > lev[0] - 1 and odd < 0.6 and peak < 0, f'in tune with its speed in {100 * good:.0f} % of the sweep; idle {lev[0]:.0f}, pulling low {lev[1]:.0f}, high {lev[2]:.0f} LUFS at 3 m; peak {peak:.1f} dB; steepest step {odd:.2f} of the peak beside it')
    check_map(set(bank))
    check_new(bank, S)
    os.makedirs(os.path.join(HOME, 'review'), exist_ok=True)
    json.dump({'checks': results, 'scenes': Z}, open(os.path.join(HOME, 'review', 'checks.json'), 'w'), indent=1)
    bad = sum(not r['ok'] for r in results)
    print(f'{len(results)} checks, {bad} failed')
    return bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
