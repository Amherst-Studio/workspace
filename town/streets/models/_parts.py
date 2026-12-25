"""The helpers of town/downtown/models/_parts.py (poles, plates, beams, bags, blades), taken as they are, and three of its kind."""
import os, runpy
globals().update({k: v for k, v in runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../downtown/models/_parts.py')).items() if k[:2] != '__'})
def stone(m, R, x, y, z, a, b, c, n=6, col='#8d8a82', skip_low=True):
    """A field stone about a x b x c, flat faces, its middle at z."""
    top = []; mid = []; t = R.uniform(0, 6.28)
    for i in range(n): w = t + 6.2832 * i / n; k = R.uniform(.85, 1.12); mid.append((x + a / 2 * k * math.cos(w), y + b / 2 * k * math.sin(w), z + R.uniform(-.1, .1) * c)); k *= R.uniform(.6, .8); top.append((x + a / 2 * k * math.cos(w), y + b / 2 * k * math.sin(w), z + c / 2 * R.uniform(.85, 1.05)))
    low = [(x + (p[0] - x) * .85, y + (p[1] - y) * .85, z - c / 2) for p in mid]
    for i in range(n):
        j = (i + 1) % n
        for p, q in ((low, mid), (mid, top)): m.poly([p[i], p[j], q[j]], 'stone', col); m.poly([p[i], q[j], q[i]], 'stone', col)
    q = (x, y, sum(p[2] for p in top) / n + .02 * c); [m.poly([top[i], top[(i + 1) % n], q], 'stone', col) for i in range(n)]
def leafbed(m, R, n, place, pal=('#b5562d', '#c98a2f', '#9a4426', '#a8742f', '#7a5230', '#c46a2a'), r=(.05, .08)):
    for i in range(n):
        x, y, z = place(R); a = R.uniform(0, 6.28); s = R.uniform(*r); t = R.uniform(-.03, .03); c, k = math.cos(a) * s, math.sin(a) * s; m.poly([(x + c, y + k, z + t), (x - k, y + c, z), (x - c, y - k, z - t), (x + k, y - c, z)], 'paint', R.choice(pal))
def pumpkin(m, x, y, r, h, n=10, col='#c96a1e', stem='#6b6a3a'):
    P = [(.45, .0), (.92, .22), (1., .5), (.8, .84), (.3, .97)]; ring = [[(x + r * q * (1 - .07 * (i % 2)) * math.cos(6.2832 * i / n), y + r * q * (1 - .07 * (i % 2)) * math.sin(6.2832 * i / n), h * e) for i in range(n)] for q, e in P]
    for a, b in zip(ring, ring[1:]):
        for i in range(n): j = (i + 1) % n; m.poly([a[i], a[j], b[j]], 'paint', col, True); m.poly([a[i], b[j], b[i]], 'paint', col, True)
    m.poly(ring[-1], 'paint', '#b45c1a'); m.box(x - .015, x + .015, y - .015, y + .015, h * .93, h * 1.18, 'wood', stem, 'd')
