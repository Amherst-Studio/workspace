"""1k tiling bark sets (albedo, OpenGL normal). One tile = 1 m round by 1 m up.
usage: geo/run.sh py flora/src/bark.py OUTDIR"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = sys.argv[1]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../geo/lib'))
import places
PH = places.MODELS + '/PolyHaven'
N = 1024
rng = np.random.default_rng(3)


def noise(fx, fy, octaves=4, gain=.55):
    """periodic value noise with fx cells across and fy down."""
    out = np.zeros((N, N)); amp = 1; tot = 0
    for o in range(octaves):
        cx, cy = fx * 2 ** o, fy * 2 ** o
        g = rng.random((cy, cx))
        y = np.arange(N) * cy / N; x = np.arange(N) * cx / N
        X, Y = np.meshgrid(x, y)
        v = ndimage.map_coordinates(g, [Y, X], order=3, mode='grid-wrap')
        out += amp * v; tot += amp; amp *= gain
    out /= tot
    return (out - out.mean()) / (out.std() + 1e-9)


def ridges(fx, fy, warp=.04):
    """furrowed plates: distance to cell borders of a periodic stretched Voronoi."""
    pts = (np.stack(np.meshgrid(np.arange(fx), np.arange(fy)), -1).reshape(-1, 2) + rng.random((fx * fy, 2)) * .9) / [fx, fy]
    x = np.arange(N) / N
    X, Y = np.meshgrid(x, x)
    X = X + noise(8, 8) * warp * .5; Y = Y + noise(8, 8) * warp
    d1 = np.full((N, N), 1e9); d2 = d1.copy()
    for p in pts:
        dx = (X - p[0] + .5) % 1 - .5; dy = (Y - p[1] + .5) % 1 - .5
        d = np.hypot(dx * fx, dy * fy)
        m = d < d1
        d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
    return np.clip((d2 - d1) * 1.8, 0, 1)


def lerp(a, b, t):
    return np.array(a) * (1 - t[..., None]) + np.array(b) * t[..., None]


def save(name, rgb, h, strength):
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    n = np.dstack([-gx * strength, gy * strength, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2)[..., None]
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(f'{OUT}/bark_{name}_albedo.png')
    Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)).save(f'{OUT}/bark_{name}_normal.png')


def furrowed(name, fx, fy, groove, plate, strength, warp=.05, moss=0):
    r = ridges(fx, fy, warp)
    fine = noise(64, 24); med = noise(12, 6)
    h = r ** .6 * 14 + fine * 1.3 + med * 1.5
    t = np.clip(r * 1.5 + fine * .12, 0, 1)
    rgb = lerp(groove, plate, t) * (1 + .06 * noise(5, 3) + .04 * noise(90, 50))[..., None]
    if moss:
        m = np.clip(noise(4, 4) - .7, 0, 1) * moss
        rgb = lerp([0, 0, 0], [1, 1, 1], np.zeros_like(m)) + rgb * (1 - m[..., None]) + np.array([96, 104, 70]) * m[..., None]
    lich = .5 * np.clip(noise(7, 7) - 1.4, 0, 1) * np.clip(noise(40, 40), 0, 1)
    rgb = rgb * (1 - lich[..., None]) + np.array([158, 162, 146]) * lich[..., None]
    save(name, rgb, h, strength)


furrowed('maple', 16, 4, (98, 88, 78), (134, 124, 112), .5, .045, .3)
furrowed('oak', 14, 2, (74, 64, 55), (126, 114, 100), .8, .035, .3)
furrowed('elm', 20, 5, (84, 76, 68), (122, 112, 98), .5, .06)
furrowed('crab', 14, 12, (90, 72, 62), (126, 108, 94), .4, .05)

# paper birch: chalky bark, thin dark lenticels running round the stem, black patches
base = lerp([198, 190, 176], [232, 228, 216], np.clip(.5 + .3 * noise(4, 10), 0, 1))
base *= (1 + .035 * noise(30, 90))[..., None]
peel = np.clip(noise(3, 14) - .9, 0, 1)
base = base * (1 - peel[..., None] * .7) + np.array([190, 150, 118]) * peel[..., None] * .7
lent = np.clip((noise(12, 110, 2) - 1.55) * 2.5, 0, 1)
base = base * (1 - lent[..., None]) + np.array([92, 80, 70]) * lent[..., None]
patch = np.clip((noise(6, 9) + .35 * noise(30, 30) - 1.85) * 3, 0, 1)
base = base * (1 - patch[..., None]) + np.array([44, 40, 36]) * patch[..., None]
save('birch', base, -lent * 2 - patch * 4 + noise(50, 80) * .35 + peel * 2, .6)

for name, src, gain in (('pine', 'pine_tree_01', (1.45, 1.35, 1.3)), ('hemlock', 'fir_tree_01', (1.3, 1.2, 1.12))):
    d = f'{PH}/{src}/textures/{src}_bark_'
    a = np.array(Image.open(d + 'diff_2k.png').convert('RGB').resize((N, N), Image.LANCZOS), float)
    # scanned bark is flat and dim: add a little furrow relief so it reads in the game light
    r = ridges(12, 5, .05)
    a = a * np.array(gain) * (.72 + .4 * r ** .5)[..., None]
    nm = np.array(Image.open(d + 'nor_gl_2k.png').convert('RGB').resize((N, N), Image.LANCZOS), float) / 255 * 2 - 1
    h = r ** .6 * 12
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    nm[..., 0] += -gx * .6; nm[..., 1] += gy * .6
    nm /= np.linalg.norm(nm, axis=2)[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{OUT}/bark_{name}_albedo.png')
    Image.fromarray(((nm * .5 + .5) * 255).astype(np.uint8)).save(f'{OUT}/bark_{name}_normal.png')
