"""Compare the colours of a render with a photo of the real building.

  ./run.sh py cloud/colours.py photo.jpg render.png name=x0,y0,x1,y1/x0,y0,x1,y1 ...

Each patch is a box in the photo, a slash, then the same material in the render (pixels). The first must be called white: white trim or
another plainly white part. Light and camera differ between the pictures, so everything is measured against that white. Take patches with
the same light as the white one: both in the sun or both in the shade, no windows, no shadows, no branches. For a roof use a white roof or
white part that faces the sky as well. Check each box by eye first: a box that catches trim gives a wrong answer. Two walls of one real
building differ by about 6 in lightness and 3 in hue. ok: lightness within 10 and hue within 5.
"""
import sys, numpy as np
from PIL import Image

def linear(path):
    a = np.asarray(Image.open(path).convert('RGB'), float) / 255
    return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)

def patch(img, box):
    x0, y0, x1, y1 = (int(v) for v in box.split(','))
    p = img[y0:y1, x0:x1].reshape(-1, 3)
    if len(p) < 20: sys.exit(f'patch {box} is outside the picture or too small')
    return np.median(p, 0)

def lab(c):
    m = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]])
    t = m @ c / (m @ np.ones(3)); f = np.where(t > .008856, np.cbrt(t), 7.787 * t + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])

def srgb(c):
    c = np.clip(c, 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    return '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in c)

if __name__ == '__main__':
    if len(sys.argv) < 5: sys.exit(__doc__)
    P, R = linear(sys.argv[1]), linear(sys.argv[2]); bad = 0
    items = [a.split('=') for a in sys.argv[3:]]
    if items[0][0] != 'white': sys.exit('the first patch must be white=...')
    wp, wr = (patch(i, b) for i, b in zip((P, R), items[0][1].split('/')))
    for name, boxes in items[1:]:
        a, b = boxes.split('/'); p = patch(P, a) / wp * .8; r = patch(R, b) / wr * .8
        lp, lr = lab(p), lab(r); dl = float(lr[0] - lp[0]); dh = float(np.linalg.norm(lp[1:] - lr[1:])); ok = abs(dl) <= 10 and dh <= 5; bad += not ok
        g = p / np.maximum(r, 1e-4)
        print(f"{name:12} photo {srgb(p)} render {srgb(r)} lightness {dl:+5.1f} hue off {dh:4.1f} {'ok' if ok else 'WRONG'};"
              f" multiply linear R,G,B by {g[0]:.2f},{g[1]:.2f},{g[2]:.2f}")
    sys.exit(1 if bad else 0)
