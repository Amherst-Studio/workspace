"""Water surface in map metres, for a downstream Fort River centreline.

The coarse terrain can already represent water. Estimate its low strip, with
only a small clearance, leaving actual channel depth to the bed builder.
Photo levels follow Neighborhood.FortLevel / FortWater (game 88309d4b).
"""

from bisect import bisect_left, bisect_right
from math import fsum, hypot, isfinite
from statistics import median


def _fort_level(i):
    return -48.27 + (630 + 9*i - 828) * .003 - max(0, 5 - i) * .48


def _photo(x, south):
    if 630 <= x <= 864 and 3390 <= south <= 3578:
        k = (x - 630) / 9
        i = min(int(k), 25)
        a = _fort_level(i)
        return a + (_fort_level(i + 1) - a) * (k - i)
    return None


def _sample(path, i, height, roads):
    x, y, width = path[i]

    def excluded(a, b):
        return any((a - u)**2 + (b - v)**2 <= rr for u, v, rr in roads)

    if excluded(x, y):
        return None
    a, b, _ = path[max(0, i - 1)]
    c, d, _ = path[min(len(path) - 1, i + 1)]
    length = hypot(c - a, d - b)
    # Allow some lateral registration error on the six-metre survey grid.
    step = min(12., max(6., 1.5 * width)) / 4
    scale = step / length if length else 0.
    dx, dy = (b - d) * scale, (c - a) * scale
    samples = []
    offsets = range(-4, 5) if length else (0,)
    for j in offsets:
        u, v = x + j * dx, y + j * dy
        if j and excluded(u, v):
            continue
        z = height(u, v)
        if z is not None and isfinite(z):
            samples.append(float(z))
    if not samples:
        return None
    # Ignore a lone deep cell and avoid following the higher bank.
    samples.sort()
    low = samples[1] if len(samples) >= 3 else samples[0]
    return low + .06


def _downhill(values):
    """Huber isotonic regression via reweighted pool adjacent violators."""
    fit = values
    for _ in range(6):
        blocks = []
        for i, (z, prev) in enumerate(zip(values, fit)):
            w = .18 / max(.18, abs(z - prev))
            total = w * z
            start = i
            while blocks and blocks[-1][1] / blocks[-1][2] < total / w:
                start, mass, weight = blocks.pop()
                total += mass
                w += weight
            blocks.append((start, total, w))
        fit = []
        for j, (start, total, w) in enumerate(blocks):
            end = blocks[j+1][0] if j+1 < len(blocks) else len(values)
            fit.extend([total / w] * (end - start))
    return fit


def _at(s, z, p):
    """Linear interpolation in cumulative metres, constant beyond data."""
    i = bisect_left(s, p)
    if i == 0:
        return z[0]
    if i == len(s):
        return z[-1]
    t = (p - s[i-1]) / (s[i] - s[i-1])
    return z[i-1] + t * (z[i] - z[i-1])


def _reach(s, observations, upper, lower):
    """Fit the free reach upstream or downstream of the photo site."""
    # Remove a gentle fall before pooling, restore it even across gaps.
    grade = .00015
    pos, raw = [], []
    for p, z in zip(s, observations):
        if z is not None:
            pos.append(p)
            raw.append(z + grade * p)
    if pos:
        # Remove short spikes and pits even at endpoints where an isotonic
        # fit alone would accept them. Never insert road heights as zeros.
        clean = []
        for p, z in zip(pos, raw):
            lo, hi = bisect_left(pos, p-39), bisect_right(pos, p+39)
            mid = median(raw[lo:hi])
            clean.append(min(mid + .16, max(mid - .16, z)))
        fit = _downhill(clean)
        levels = [_at(pos, fit, p) - grade * p for p in s]
    else:
        # A completely masked reach has only its anchor or the Fort datum.
        ref = lower if lower is not None else upper
        if ref is None:
            ref = -48.27
        origin = s[-1] if lower is not None else s[0]
        levels = [ref - grade * (p - origin) for p in s]

    # Bound free slopes on both sides of the fixed reach. Clip before
    # smoothing so even a deck right beside a lock cannot make a step.
    limit = .014
    for i, p in enumerate(s):
        if upper is not None:
            d = p - s[0]
            levels[i] = max(upper - limit*d, min(upper - grade*d, levels[i]))
        if lower is not None:
            d = s[-1] - p
            levels[i] = min(lower + limit*d, max(lower + grade*d, levels[i]))
    high, low = levels.copy(), levels.copy()
    for i in range(1, len(s)):
        high[i] = max(high[i], high[i-1] - limit * (s[i] - s[i-1]))
    for i in range(len(s)-2, -1, -1):
        low[i] = min(low[i], low[i+1] + limit * (s[i+1] - s[i]))
    z = [(a + b) * .5 for a, b in zip(high, low)]

    # Triangular average over distance. Odd reflection at each end keeps
    # its level and linear grades exact without smoothing across a lock.
    def extended(p):
        if p < s[0]:
            return 2*z[0] - _at(s, z, 2*s[0] - p)
        if p > s[-1]:
            return 2*z[-1] - _at(s, z, 2*s[-1] - p)
        return _at(s, z, p)

    step = min(3., (s[-1] - s[0]) / 15)
    return [fsum((16 - abs(j)) * extended(p + j*step)
                 for j in range(-15, 16)) / 256 for p in s]


def profile(path, height, crossings):
    """Return one stage (float metres) per (east, south, halfwidth).

    height(east, south) supplies terrain. Crossing discs (east, south,
    radius) exclude both stations and individual probes. The photo reach
    must run westward for its exact levels to be downhill.
    """
    if not path:
        return []
    roads = [(x, y, r*r) for x, y, r in crossings]
    # Coincident seam vertices share one fit and one level.
    stations, s, indices = [path[0]], [0.], [0]
    for point in path[1:]:
        x, y, _ = stations[-1]
        distance = hypot(point[0] - x, point[1] - y)
        if distance:
            stations.append(point)
            s.append(s[-1] + distance)
        indices.append(len(stations) - 1)

    levels = [_photo(x, y) for x, y, _ in stations]
    pins = [i for i, z in enumerate(levels) if z is not None]

    def fit(start, stop):
        samples = [None if levels[i] is not None else _sample(stations, i, height, roads)
                   for i in range(start, stop)]
        values = _reach(s[start:stop], samples, levels[start], levels[stop-1])
        for i, z in enumerate(values, start):
            if levels[i] is None:
                levels[i] = z

    if not pins:
        fit(0, len(stations))
    else:
        if pins[0] > 0:
            fit(0, pins[0] + 1)
        if pins[-1] < len(stations) - 1:
            fit(pins[-1], len(stations))
        # If the course leaves and re-enters the box, join its fixed ends.
        for a, b in zip(pins, pins[1:]):
            for i in range(a + 1, b):
                t = (s[i] - s[a]) / (s[b] - s[a])
                levels[i] = levels[a] + t * (levels[b] - levels[a])
    return [levels[i] for i in indices]
