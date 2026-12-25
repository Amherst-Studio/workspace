"""Makes every sound file and bank/bank.json. python3 build.py [only names starting with ...]   (about half a minute)

bank.json: for each sound its file, whether it loops, start and length of every variant in samples, and its loudness
in the file: loops integrated LUFS, single sounds the mean of the loudest 0.4 s. The game plays a sound at
gain = wanted loudness - this figure, so no level is hidden in a file.
"""
import json
import os
import sys
from multiprocessing import Pool
import numpy as np
import snd
import steps
import vehicles
import places

HERE = os.path.dirname(os.path.abspath(__file__))
BANK = os.path.join(HERE, '..', 'bank')


def jobs():
    return [('step', f'step/{s}/{g}') for s in steps.SURFACES for g in steps.GAITS] + [('extra', 'step/wet'), ('extra', 'step/cloth')] \
        + [('car', n) for n in vehicles.NAMES] + [('place', n) for n in places.NAMES]


def work(job):
    kind, name = job
    if kind == 'step':
        _, s, g = name.split('/')
        x = [steps.one(s, g, i) for i in range(steps.GAITS[g])]
    elif kind == 'extra':
        x = steps.extra(name)
    else:
        x = (vehicles if kind == 'car' else places).one(name)
    return save(name, x)


def save(name, x):
    loop = not isinstance(x, list)
    v = [x] if loop else x
    v = [q - q.mean() if loop else q for q in v]
    k = 0.89 / max(np.abs(q).max() for q in v)             # -1 dB, the same factor for all variants
    v = [q * k for q in v]
    # the loudness is measured on what is in the file: soft steps stay softer than hard ones within a set
    level = snd.lufs(np.tile(v[0], 2)) if loop else 10 * np.log10(np.mean([10 ** (snd.moment(q) / 10) for q in v]))
    file = name.replace('/', '_') + '.wav'
    snd.write_wav(os.path.join(BANK, file), np.concatenate(v))
    at = np.cumsum([0] + [len(q) for q in v])
    return name, {'file': file, 'loop': loop, 'lufs': round(float(level), 2), 'at': [int(q) for a, b in zip(at, map(len, v)) for q in (a, b)]}


def main(only):
    os.makedirs(BANK, exist_ok=True)
    path = os.path.join(BANK, 'bank.json')
    old = json.load(open(path))['sounds'] if os.path.exists(path) else {}
    todo = [j for j in jobs() if j[1].startswith(only)]
    with Pool() as p:
        new = dict(p.imap_unordered(work, sorted(todo, key=lambda j: j[0] != 'place'), 1))
    names = {j[1] for j in jobs()}
    # engine loops are written by the C# tool (csharp voices, one synth for near and far) and stay as they are
    keep = {k: v for k, v in old.items() if (k in names or k.startswith('engine/')) and k not in new}
    write({**keep, **new})
    size = sum(os.path.getsize(os.path.join(BANK, v['file'])) for v in {**keep, **new}.values())
    print(f'{len(new)} sounds made, {len(keep) + len(new)} in the bank, {size / 1e6:.1f} MB')


def write(sounds):
    with open(os.path.join(BANK, 'bank.json'), 'w') as f:
        f.write('{"rate": 48000, "sounds": {\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(sounds[k])}' for k in sorted(sounds)) + '\n}}\n')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '')
