"""Draws the sound: review/scenes.png, steps.png, engines.png, bank.png, reverbs.png. Needs matplotlib and the files src/check.py leaves in wav/."""
import json
import os
from multiprocessing import Pool
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import snd
from check import BANK, HOME, WAV, WANT
OUT = os.path.join(HOME, 'review')
MAP = 'magma'


def spec(ax, x, t0=0.0, top=16000, low=30, n=2048, span=75, bands=150, columns=900, ref=None):
    """Loudness over time and pitch, pitch on a log scale; 0 dB = the loudest cell."""
    hop = max(32, len(x) // columns)
    x = np.r_[np.zeros(n // 2), x, np.zeros(n // 2)]
    w = np.hanning(n)
    s = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * w, axis=1)) ** 2
    f = np.fft.rfftfreq(n, 1 / 48000)
    edges = np.geomspace(low, top, bands + 1)
    c = np.cumsum(np.c_[np.zeros(len(s)), s], 1)
    at = np.interp(edges, f, np.arange(len(f)))
    v = np.stack([np.interp(at, np.arange(c.shape[1]), row) for row in c])
    v = 10 * np.log10(np.diff(v, axis=1) / np.diff(edges)[None] * np.sqrt(edges[:-1])[None] + 1e-14)
    ref = v.max() if ref is None else ref
    ax.imshow(v.T - ref, origin='lower', aspect='auto', cmap=MAP, vmin=-span, vmax=0, extent=(t0, t0 + (len(x) - n) / 48000, 0, bands))
    ticks = [100, 1000, 10000]
    ax.set_yticks([bands * np.log(q / low) / np.log(top / low) for q in ticks], ['100', '1k', '10k'])
    return ref


def style(ax, title, small=8):
    ax.set_title(title, fontsize=small, loc='left', pad=3)
    ax.tick_params(labelsize=small - 1, length=2)


def keep(fig, name, dpi):
    """Saved with 256 colours: a third of the size, and nobody can see it."""
    from PIL import Image
    path = os.path.join(OUT, name + '.png')
    fig.savefig(path, dpi=dpi)
    Image.open(path).convert('RGB').quantize(256).save(path, optimize=True)


def scenes(_):
    fig, ax = plt.subplots(10, 1, figsize=(15, 26), layout='constrained')
    for a, name in zip(ax, sorted(WANT)):
        b = np.frombuffer(open(os.path.join(WAV, name + '.wav'), 'rb').read()[44:], '<i2').reshape(-1, 2) / 32768
        spec(a, b.sum(1), span=70, columns=1400)
        m = 10 * np.log10(sum(10 ** (snd.blocks(b[:, c]) / 10) for c in (0, 1)) + 1e-9)
        q = a.twinx()
        q.plot(0.2 + 0.1 * np.arange(len(m)), m, color='#7fe3ff', lw=1.0)
        q.set_ylim(-70, 0)
        q.tick_params(labelsize=7, length=2)
        q.set_ylabel('LUFS, 0.4 s', fontsize=7)
        style(a, f'{name}   ({json.load(open(os.path.join(WAV, name + ".json")))["most_voices"]} voices at most)', 10)
        done, last = set(), -9
        for line in open(os.path.join(WAV, name + '.log')):
            t, s, _, _ = line.split('\t')
            if s[0] == '(' or s.split('/')[0] in ('step', 'engine', 'pass', 'wind') or float(t) < 0.05 or s in done or float(t) - last < 1.6:
                continue
            done.add(s)
            last = float(t)
            a.text(float(t), 143, s.split('/')[1].replace('_', ' '), color='w', fontsize=6.5, rotation=0, va='top')
    keep(fig, 'scenes', 75)


def variants(m, name):
    x = snd.read_wav(os.path.join(BANK, m['file']))
    return [x[a:a + n] for a, n in zip(m['at'][::2], m['at'][1::2])]


def steps(bank):
    grounds = ['asphalt', 'concrete', 'brick', 'tile', 'stairs', 'wood', 'stairs_wood', 'gravel', 'grass', 'leaves_dry', 'leaves_wet']
    fig, ax = plt.subplots(len(grounds), 4, figsize=(17, 20), layout='constrained')
    for row, g in zip(ax, grounds):
        for a, gait in zip(row, ('walk', 'run', 'jump', 'land')):
            m = bank[f'step/{g}/{gait}']
            v = variants(m, g)
            gap = np.zeros(2400)
            spec(a, np.concatenate([np.r_[q, gap] for q in v]), n=512, low=60, span=60)
            style(a, f'{g}, {gait}: {len(v)} variants')
    keep(fig, 'steps', 70)


def engines(_):
    fig, ax = plt.subplots(6, 2, figsize=(16, 18), layout='constrained', width_ratios=(3, 1))
    for row, (k, title) in zip(ax, (('four', 'small four'), ('six', 'big six'), ('eight', 'V8, crossplane'), ('diesel', 'bus diesel'), ('twin', 'parallel twin, 270 degrees'), ('single', 'scooter'))):
        x = np.fromfile(os.path.join(WAV, f'sweep_{k}.f32'), np.float32).reshape(-1, 2)[:, 0].astype(float)
        spec(row[0], x, n=8192, low=25, top=9000, span=65, columns=700)
        style(row[0], title + ': idle, full throttle up to the red line, foot off, idle', 10)
        t = np.arange(4800) / 48
        for at, c, l in ((1.0, '#4a7fb5', 'idle'), (6.0, '#d2691e', 'pulling')):
            s = x[int(at * 48000):int(at * 48000) + 4800]
            row[1].plot(t, s / np.abs(s).max() + (1.1 if l == 'idle' else -1.1), color=c, lw=0.7, label=l)
        row[1].legend(fontsize=7, loc='upper right')
        style(row[1], 'a tenth of a second (ms)')
        row[1].set_yticks([])
    keep(fig, 'engines', 70)


def everything(bank):
    names = [n for n in sorted(bank) if not n.startswith(('step/', 'engine/'))]
    cols = 7
    fig, ax = plt.subplots(-(-len(names) // cols), cols, figsize=(22, 25), layout='constrained')
    for a in ax.flat[len(names):]:
        a.axis('off')
    for a, n in zip(ax.flat, names):
        m = bank[n]
        v = variants(m, n)
        spec(a, v[0] if m['loop'] else np.concatenate([np.r_[q, np.zeros(1200)] for q in v[:5]]), n=1024, columns=360, bands=90, span=65)
        style(a, n + (' (loop)' if m['loop'] else f' x{len(v)}'))
    keep(fig, 'bank', 62)


def reverbs(_):
    R = json.load(open(os.path.join(HOME, 'reverb.json')))['spaces']
    fig, ax = plt.subplots(2, 4, figsize=(17, 6), layout='constrained')
    for a, (k, r) in zip(ax.flat, R.items()):
        x = np.fromfile(os.path.join(WAV, f'ir_{k}.f32'), np.float32).reshape(-1, 2).astype(float)[:96000]
        spec(a, x.sum(1), n=512, low=80, span=70)
        style(a, f"{k}: {r['rt60']} s, tail {r['tail_db']} dB", 10)
    keep(fig, 'reverbs', 70)


def run(job):
    f, a = job
    globals()[f](a)
    return f


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    bank = json.load(open(os.path.join(BANK, 'bank.json')))['sounds']
    with Pool(5) as p:
        print(*p.imap_unordered(run, [('scenes', 0), ('everything', bank), ('steps', bank), ('engines', 0), ('reverbs', 0)]))
