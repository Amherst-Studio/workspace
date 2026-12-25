"""Where a vehicle gets dirty and where it rusts: two numbers from 0 to 255 per corner (dirt, rust), stored as age0, age1, age2. The game multiplies them by the age of the car it draws, so one model gives a clean car and a neglected one."""
import numpy as np
AGES = [dict(name='clean', dirt=.10, rust=0., fade=0.), dict(name='daily', dirt=.45, rust=0., fade=.06), dict(name='tired', dirt=.75, rust=.45, fade=.22), dict(name='neglected', dirt=1., rust=1., fade=.42)]
DIRT, RUST = '#7a6c56', '#5b3219'
def noise(p, seed=0):
    """Smooth value noise, 0 to 1."""
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); out = 0
    for k in range(8):
        d = np.array([k & 1, k >> 1 & 1, k >> 2 & 1]); q = i + d; h = (q[:, 0] * 73856093 ^ q[:, 1] * 19349663 ^ q[:, 2] * 83492791 ^ seed * 2654435761) & 0xffffffff; h = (h ^ h >> 13) * 1274126177 & 0xffffffff; out = out + (h ^ h >> 16 & 0xffff) % 65521 / 65521 * np.prod(np.where(d, f, 1 - f), 1)
    return out
def wear(pos, nrm, slot, part, names, slots, meta):
    p, n = np.asarray(pos, float), np.asarray(nrm, float); W = meta['wheels']; r = np.mean([w['radius'] for w in W]); two = meta['kind'] in ('bicycle', 'motorcycle', 'scooter'); idx = {s: k for k, s in enumerate(slots)}; is_ = lambda *q: np.isin(slot, [idx[s] for s in q if s in idx])
    z = np.maximum(p[:, 2], 0); d = .62 * np.exp(-z / (.75 * r + .18))                                                    # splash from the road
    side = np.clip(np.abs(n[:, 0]), 0, 1)
    for w in W:
        c = np.array(w['centre']); near = np.exp(-(np.maximum(0, np.abs(p[:, 0] - c[0]) - .25) / .3) ** 2); b = c[1] - p[:, 1]; d = d + .55 * near * np.where((b > r * .7) & (b < 5 * r), np.exp(-(b - r) / (1.3 * r)), 0) * np.exp(-np.maximum(0, z - r * .9) / (.7 * r)) * (.35 + .65 * side)      # fan behind the wheel
    d = d + np.where(n[:, 1] < -.5, .30 * np.exp(-z / 1.1), 0) + np.where(n[:, 2] > .7, .13, 0)                              # tail, and dust on what lies flat
    if not two:                                                                                                          # what looks inwards is the cabin or the inside of a panel
        c = np.array([0, 1, 0]) * p + [0, 0, 1.0]; inward = ((p - c) * n * [1, 0, .4]).sum(1) < -.02; d = np.where(inward & (z > r), d * .18, d)
    d *= .45 + 1.0 * noise(p * [7, 7, 2.2]) * .6 + .5 * noise(p * [19, 19, 9], 3)
    wheel = np.isin(part, [names.index(w['part']) for w in W]); d = np.where(wheel, .30 + .35 * noise(p * 9, 5), d); d = np.where(is_('glass'), d * .45, np.where(is_('lamp', 'chrome'), d * .6, d))
    paint = is_('carpaint'); u = np.zeros(len(p))
    if paint.any():
        low = p[paint, 2].min(); u = .9 * np.exp(-(z - low) / .07)
        for w in W: c = np.array(w['centre']); q = np.hypot(p[:, 1] - c[1], z - c[2]); u = np.maximum(u, .95 * np.exp(-np.abs(q - w['radius'] * 1.16) / .035) * (np.sign(c[0]) * p[:, 0] >= -.3))
        u = np.where(paint, u * np.clip((noise(p * 13, 7) * .6 + noise(p * 31, 9) * .55 - .30) * 2.2, 0, 1), 0)
    u = np.maximum(u, np.where(is_('metal') & (z < r * 1.5), .35 * noise(p * 17, 11), 0)); return np.clip(np.c_[d, u] * 255, 0, 255).astype(np.uint8)
