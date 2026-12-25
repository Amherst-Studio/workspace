"""Makes every sound file and bank/bank.json. python3 build.py [only names starting with ...]   (about half a minute)

bank.json: for each sound its file, whether it loops, start and length of every variant in samples, and its loudness
in the file: loops integrated LUFS, single sounds the mean of the loudest 0.4 s. The game plays a sound at
gain = wanted loudness - this figure, so no level is hidden in a file.
"""
import json
import os
import subprocess
import sys
from multiprocessing import Pool
import numpy as np
import snd
import steps
import vehicles
import places
import boat
import rooms
import drivers

HERE = os.path.dirname(os.path.abspath(__file__))
BANK = os.path.join(HERE, '..', 'bank')


# Engine loops for other people's cars come out of the same C# synth as the player's engine (csharp/Engine.cs),
# so near and far agree. rpm: chosen so that no loop is bent by more than about a third.
SPEEDS = {'four': (800, 1500, 2600, 4400), 'six': (750, 1400, 2500, 4200), 'eight': (650, 1250, 2300, 4000), 'diesel': (600, 1000, 1500, 2100),
          'twin': (1200, 2400, 4300, 7200), 'single': (1700, 3300, 5400, 7800), 'outboard': (900, 2000, 3500, 5200)}
ENGINES = [f'engine/{k}/{v}_{l}' for k, vs in SPEEDS.items() for v in vs for l in ('off', 'on')]
TOOL = os.path.join(HERE, '..', 'tool')
RAW = os.path.join(TOOL, 'obj', 'engines')


def engines():
    os.makedirs(RAW, exist_ok=True)
    subprocess.run(['dotnet', 'run', '-c', 'Release', '--project', TOOL, '--', 'engines', RAW] + ENGINES, check=True)


def jobs():
    return [('step', f'step/{s}/{g}') for s in steps.SURFACES for g in steps.GAITS] + [('extra', 'step/wet'), ('extra', 'step/cloth')] \
        + [('car', n) for n in vehicles.NAMES] + [('place', n) for n in places.NAMES] \
        + [('boat', n) for n in boat.NAMES] + [('room', n) for n in rooms.NAMES] + [('driver', n) for n in drivers.NAMES] + [('engine', n) for n in ENGINES]


def work(job):
    kind, name = job
    if kind == 'step':
        _, s, g = name.split('/')
        x = [steps.one(s, g, i) for i in range(steps.GAITS[g])]
    elif kind == 'extra':
        x = steps.extra(name)
    elif kind == 'engine':
        x = np.fromfile(os.path.join(RAW, name.replace('/', '_') + '.f32'), np.float32).astype(float)
    else:
        x = {'car': vehicles, 'place': places, 'boat': boat, 'room': rooms, 'driver': drivers}[kind].one(name)
    return save(name, x)


def round_off(q):
    q[:96] *= np.linspace(0, 1, 96)
    q[-960:] *= np.linspace(1, 0, 960) ** 2
    return q


def save(name, x):
    loop = not isinstance(x, list)
    v = [x] if loop else x
    if name.startswith('bird/') or name == 'cafe/chair':     # these lean to one side; nothing below 150 Hz belongs to them
        v = [round_off(snd.eq(np.r_[q, np.zeros(960)], snd.curve([(60, -48), (150, 0), (20000, 0)]))) for q in v]
    v = [q - q.mean() * (1 if loop else np.hanning(len(q)) * 2) for q in v]      # no offset, and still zero at both ends
    # -1.5 dB, the same factor for all variants; beds play 30 dB down, so they are stored soft and pack smaller
    k = (0.12 if name.startswith('bed/') else 0.84) / max(np.abs(q).max() for q in v)
    v = [q * k for q in v]
    # the loudness is measured on what is in the file: soft steps stay softer than hard ones within a set
    level = snd.lufs(np.tile(v[0], 2)) if loop else 10 * np.log10(np.mean([10 ** (snd.moment(q) / 10) for q in v]))
    file = name.replace('/', '_') + '.flac'
    snd.write(os.path.join(BANK, file), np.concatenate(v))
    at = np.cumsum([0] + [len(q) for q in v])
    return name, {'file': file, 'loop': loop, 'lufs': round(float(level), 2), 'at': [int(q) for a, b in zip(at, map(len, v)) for q in (a, b)]}


def main(only):
    os.makedirs(BANK, exist_ok=True)
    path = os.path.join(BANK, 'bank.json')
    old = json.load(open(path))['sounds'] if os.path.exists(path) else {}
    todo = [j for j in jobs() if j[1].startswith(only)]
    if any(j[0] == 'engine' for j in todo):
        engines()
    with Pool() as p:
        new = dict(p.imap_unordered(work, sorted(todo, key=lambda j: j[0] != 'place'), 1))
    names = {j[1] for j in jobs()}
    keep = {k: v for k, v in old.items() if k in names and k not in new}
    write({**keep, **new})
    size = sum(os.path.getsize(os.path.join(BANK, v['file'])) for v in {**keep, **new}.values())
    print(f'{len(new)} sounds made, {len(keep) + len(new)} in the bank, {size / 1e6:.1f} MB')


def write(sounds):
    with open(os.path.join(BANK, 'bank.json'), 'w') as f:
        f.write('{"rate": 48000, "sounds": {\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(sounds[k])}' for k in sorted(sounds)) + '\n}}\n')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '')
