"""Tools for making sound with numpy only: shaped noise, damped grains, resonances, loudness, WAV files.

Everything that is a loop is made on a ring: noise is shaped by a circular FFT and grains wrap round the end,
so the last sample runs into the first one like any other pair of neighbours.
"""
import zlib
import numpy as np

SR = 48000


def rng(*key):
    """Same words, same random numbers, on every machine."""
    return np.random.default_rng(zlib.crc32('/'.join(map(str, key)).encode()))


def db(x):
    return 10.0 ** (np.asarray(x, float) / 20)


def curve(points):
    """A magnitude curve from [(Hz, dB), ...], straight lines over log frequency. Ends that fall go on falling."""
    p = [tuple(map(float, q)) for q in points]
    (a, ga), (b, gb) = p[0], p[1]
    if ga < gb:
        k = (gb - ga) / np.log(b / a)
        p.insert(0, (1.0, ga - k * np.log(a)))
    (a, ga), (b, gb) = p[-2], p[-1]
    if gb < ga and b < 24000:
        k = (gb - ga) / np.log(b / a)
        p.append((24000.0, gb + k * np.log(24000.0 / b)))
    f, g = np.array(p, float).T
    lf = np.log(f)
    return lambda hz: db(np.interp(np.log(np.maximum(hz, 1.0)), lf, g))


def noise(n, mag, r):
    """Gaussian noise on a ring with spectrum mag(Hz), rms 1."""
    s = np.fft.rfft(r.standard_normal(n))
    s *= mag(np.fft.rfftfreq(n, 1 / SR))
    s[0] = 0
    x = np.fft.irfft(s, n)
    return x / (np.sqrt(np.mean(x * x)) + 1e-12)


def slow(n, hz, r, low=0.0, high=1.0):
    """A slow random wave on a ring, between low and high; hz is about how fast it turns."""
    k = max(1, int(round(hz * n / SR)))
    s = np.zeros(n // 2 + 1, complex)
    kk = np.arange(1, min(4 * k, len(s) - 1) + 1)
    s[kk] = (r.standard_normal(len(kk)) + 1j * r.standard_normal(len(kk))) * np.exp(-(kk / k) ** 2)
    x = np.fft.irfft(s, n)
    lo, hi = np.percentile(x, [2, 98])
    return low + (high - low) * np.clip((x - lo) / (hi - lo + 1e-12), 0, 1)


def ring(x, mag):
    """Filter a loop without a phase shift; the loop stays a loop."""
    s = np.fft.rfft(x)
    return np.fft.irfft(s * mag(np.fft.rfftfreq(len(x), 1 / SR)), len(x))


def eq(x, mag):
    """Filter a single sound with the shortest (minimum phase) response, so nothing rings before its start."""
    m = 1 << int(np.ceil(np.log2(len(x) + 8192)))
    h = np.maximum(mag(np.fft.rfftfreq(m, 1 / SR)), 1e-6)
    c = np.fft.irfft(np.log(h), m)
    c[1:m // 2] *= 2
    c[m // 2 + 1:] = 0
    return np.fft.irfft(np.fft.rfft(x, m) * np.exp(np.fft.rfft(c, m)), m)[:len(x)]


def grains(n, t, f, tau, a, wrap=False, bend=0.0, attack=0.0002, phase=None, out=None):
    """Sum of damped sines: start t (s), pitch f (Hz), decay tau (s), strength a. bend: share the pitch rises per tau."""
    t, f, tau, a = np.broadcast_arrays(*map(lambda v: np.asarray(v, float), (t, f, tau, a)))
    t, f, tau, a = t.ravel(), f.ravel(), tau.ravel(), a.ravel()
    bend = np.broadcast_to(np.asarray(bend, float), t.shape)
    attack = np.broadcast_to(np.asarray(attack, float), t.shape)
    phase = np.zeros(t.shape) if phase is None else np.broadcast_to(np.asarray(phase, float), t.shape)
    out = np.zeros(n) if out is None else out
    size = np.ceil(np.clip(tau * 7 + attack, 0.0004, n / SR) * SR).astype(int)
    order = np.argsort(size)
    i = 0
    while i < len(order):
        big = size[order[i]]
        j = i
        while j < len(order) and size[order[j]] <= big * 1.4 + 8 and (j - i) * size[order[j]] < 3_000_000:
            j += 1
        k = order[i:j]
        L = size[order[j - 1]]
        u = np.arange(L)[None, :] / SR
        start = np.round(t[k] * SR).astype(np.int64)
        tk = tau[k][:, None]
        w = np.exp(-u / tk) * np.sin(2 * np.pi * f[k][:, None] * u * (1 + 0.5 * bend[k][:, None] * u / tk) + phase[k][:, None])
        w *= a[k][:, None] * np.minimum(1, u / np.maximum(attack[k][:, None], 1e-6))
        # the last tenth goes to nothing, so no grain ends in a step
        fade = max(4, L // 10)
        w[:, -fade:] *= np.linspace(1, 0, fade)
        at = start[:, None] + np.arange(L)[None, :]
        if wrap:
            at %= n
            out += np.bincount(at.ravel(), w.ravel(), n)[:n]
        else:
            ok = (at >= 0) & (at < n)
            out += np.bincount(at[ok], w[ok], n)[:n]
        i = j
    return out


def poisson(rate, seconds, r):
    """Random moments, rate per second on average."""
    return np.sort(r.uniform(0, seconds, r.poisson(rate * seconds)))


def spread(r, lo, hi, n):
    """n values between lo and hi, even over the logarithm."""
    return np.exp(r.uniform(np.log(lo), np.log(hi), n))


def bump(n, t0, rise, hold, fall):
    """An envelope: smooth up, stay, smooth down (seconds)."""
    t = np.arange(n) / SR - t0
    up = np.clip(t / max(rise, 1e-5), 0, 1)
    down = np.clip(1 - (t - rise - hold) / max(fall, 1e-5), 0, 1)
    return (up * up * (3 - 2 * up)) * (down * down * (3 - 2 * down))


def rough(n, hz, r, power=2.0):
    """The unevenness of friction: random strength that changes hz times a second."""
    m = max(2, int(n / SR * hz) + 2)
    v = r.gamma(0.7, 1.0, m) ** (power / 2)
    x = np.interp(np.arange(n) * hz / SR, np.arange(m), v)
    return x / (x.mean() + 1e-9)


def room(x, seconds, r, wet=0.3, dull=4000, wrap=False, pre=0.0):
    """A plain diffuse tail."""
    m = int(seconds * 1.2 * SR)
    t = np.arange(m) / SR
    h = r.standard_normal(m) * np.exp(-6.9 * t / seconds)
    h = eq(h, curve([(80, -6), (200, 0), (dull, -4), (dull * 3, -24)]))
    h /= np.sqrt(np.sum(h * h))
    d = int(pre * SR)
    if wrap:
        n = len(x)
        hh = np.zeros(n)
        np.add.at(hh, (np.arange(m) + d) % n, h)
        y = np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(hh), n)
        return x * (1 - wet) + wet * y
    n = len(x) + m + d
    y = np.zeros(n)
    k = 1 << int(np.ceil(np.log2(n)))
    y[d:] = np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(h, k), k)[:n - d]
    y *= wet
    y[:len(x)] += x * (1 - wet)
    return y


# loudness after ITU-R BS.1770 (48 kHz)
_PRE = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585])
_RLB = ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])


def weighted(x):
    """K-weighted signal."""
    m = 1 << int(np.ceil(np.log2(len(x) + 16384)))
    z = np.exp(-2j * np.pi * np.arange(m // 2 + 1) / m)
    h = 1.0
    for b, a in (_PRE, _RLB):
        h = h * (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
    return np.fft.irfft(np.fft.rfft(x, m) * h, m)[:len(x)]


def _lk(p):
    return -0.691 + 10 * np.log10(np.maximum(p, 1e-12))


def blocks(x, size=0.4, hop=0.1):
    """Loudness of each window; x is [samples] or [samples, channels]."""
    x = x[:, None] if x.ndim == 1 else x
    p = sum(np.square(weighted(x[:, c])) for c in range(x.shape[1]))
    c = np.concatenate([[0], np.cumsum(p)])
    w, h = int(size * SR), int(hop * SR)
    if len(p) < w:
        return _lk(np.array([c[-1] / w]))
    i = np.arange(0, len(p) - w + 1, h)
    return _lk((c[i + w] - c[i]) / w)


def lufs(x):
    """Integrated loudness with both gates."""
    b = blocks(x)
    p = 10 ** ((b + 0.691) / 10)
    keep = b > -70
    if not keep.any():
        return -99.0
    rel = _lk(p[keep].mean()) - 10
    return float(_lk(p[keep & (b > rel)].mean()))


def moment(x):
    """Loudest 0.4 s: the figure used for single sounds."""
    return float(blocks(np.concatenate([np.zeros(9600), x, np.zeros(9600)]), 0.4, 0.01).max())


def centroid(x):
    s = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return float((s * f).sum() / (s.sum() + 1e-20))


def trim(x, floor=-62, lead=0.001):
    """Cut the silence off a single sound and round both ends off."""
    x = x - np.linspace(x[:32].mean(), x[-32:].mean(), len(x)) * 0
    e = np.abs(x)
    top = e.max()
    k = np.nonzero(e > top * db(floor))[0]
    a, b = max(0, k[0] - int(lead * SR)), min(len(x), k[-1] + 1)
    x = x[a:b].copy()
    i = min(int(lead * SR) or 1, len(x) // 4)
    o = min(int(0.03 * SR), len(x) // 4)
    x[:i] *= np.linspace(0, 1, i)
    x[-o:] *= np.cos(np.linspace(0, np.pi / 2, o)) ** 2
    return x


def write_wav(path, x):
    """16 bit, 48 kHz; x is [samples] or [samples, channels] within -1 .. 1. A little triangular dither."""
    r = np.random.default_rng(len(x))
    x = np.asarray(x)
    d = (r.random(x.shape) - r.random(x.shape)) / 32768
    y = np.clip(np.round((x + d) * 32767), -32768, 32767).astype('<i2')
    y[np.asarray(x) == 0] = 0
    ch = 1 if y.ndim == 1 else y.shape[1]
    b = y.tobytes()
    h = b'RIFF' + (36 + len(b)).to_bytes(4, 'little') + b'WAVEfmt ' + (16).to_bytes(4, 'little') + (1).to_bytes(2, 'little') \
        + ch.to_bytes(2, 'little') + SR.to_bytes(4, 'little') + (SR * ch * 2).to_bytes(4, 'little') + (ch * 2).to_bytes(2, 'little') \
        + (16).to_bytes(2, 'little') + b'data' + len(b).to_bytes(4, 'little')
    with open(path, 'wb') as f:
        f.write(h + b)


def read_wav(path):
    """Only the plain files written here and by the C# tool."""
    b = open(path, 'rb').read()
    assert b[:4] == b'RIFF' and b[36:40] == b'data', path
    ch = int.from_bytes(b[22:24], 'little')
    assert int.from_bytes(b[24:28], 'little') == SR and int.from_bytes(b[34:36], 'little') == 16, path
    x = np.frombuffer(b[44:44 + int.from_bytes(b[40:44], 'little')], '<i2') / 32767.0
    return x if ch == 1 else x.reshape(-1, ch)
