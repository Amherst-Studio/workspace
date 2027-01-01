"""Dumpster enclosure of upright boards on posts, 3.5 x 2.7 m, one gate leaf swung open; front = the gates."""
from _parts import *
NAME = 'corral_board'; KIND = 'large'; SKIRT = .3
SOLID = [(-1.8, -1.62, -1.4, 1.4), (1.62, 1.8, -1.4, 1.4), (-1.8, 1.8, 1.24, 1.42)]
def boards(m, R, a, b, h=1.85, gap=.012, w=.15, z0=-.05):
    L = math.dist(a, b); n = round(L / w); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); k = L / n
    for i in range(n):
        c = R.choice(('#8a7a64', '#7f7361', '#95856c', '#776d5e')); H = h + R.uniform(-.012, .012); p = (a[0] + d[0] * (i * k + gap / 2), a[1] + d[1] * (i * k + gap / 2)); q = (p[0] + d[0] * (k - gap), p[1] + d[1] * (k - gap)); o = (d[1] * .02, -d[0] * .02)
        P = [(p[0] + o[0], p[1] + o[1]), (q[0] + o[0], q[1] + o[1]), (q[0], q[1]), (p[0], p[1])]
        m.poly([(*P[0], z0), (*P[1], z0), (*P[1], H), (*P[0], H)], 'wood', c); m.poly([(*P[2], z0), (*P[3], z0), (*P[3], H), (*P[2], H)], 'wood', c); m.poly([(*r, H) for r in P], 'wood', c)
def lod0(m):
    R = random.Random(3)
    for a, b in (((-1.72, 1.35), (-1.72, -1.35)), ((1.72, 1.35), (-1.72, 1.35)), ((1.72, -1.35), (1.72, 1.35))): boards(m, R, a, b)
    for x in (-1.66, 1.66):
        for y in (-1.33, 0, 1.28): m.box(x - .05, x + .05, y - .05, y + .05, -.3, 1.95, 'wood', '#6f675a', 'd')
    for z in (.35, 1.45): m.box(-1.6, 1.6, 1.29, 1.33, z, z + .09, 'wood', '#7c705d'); [m.box(x, x + .04, -1.28, 1.23, z, z + .09, 'wood', '#7c705d') for x in (-1.7, 1.66)]
    boards(m, R, (-1.6, -1.38), (-.03, -1.38), 1.8, z0=.07); m.box(-1.6, -.05, -1.37, -1.33, .4, .48, 'metal', DARK); m.box(-1.6, -.05, -1.37, -1.33, 1.4, 1.48, 'metal', DARK)
    boards(m, R, (1.66, -1.42), (2.3, -2.86), 1.8, z0=.07)
    for z in (.4, 1.4): beam(m, (1.64, -1.44, z), (2.26, -2.86, z), .04, .08, 'metal', DARK)
    m.box(-1.0, -.62, -1.415, -1.405, 1.0, 1.28, 'paint', '#e6e3d8'); text(m, 'STAFF', -.81, -1.416, 1.16, .075, '#a02c22'); text(m, 'ONLY', -.81, -1.416, 1.05, .075, '#a02c22')

    # Fit a compression brace between the closed gate's two horizontal rails.
    brace = ((-1.52, .48), (-.24, 1.4), (-.13, 1.4), (-1.41, .48))
    front = [(x, -1.37, z) for x, z in brace]
    back = [(x, -1.33, z) for x, z in brace]
    m.poly(front[::-1], 'metal', STEEL)
    m.poly(back, 'metal', STEEL)
    for i, j in ((0, 1), (2, 3)):
        m.poly([front[i], front[j], back[j], back[i]], 'metal', STEEL)
    # The two feet of the handle land on the last board, clear of the sign.
    pull = [(-1.397, .95), (-1.397, .98), (-1.445, .98), (-1.445, 1.12),
            (-1.397, 1.12), (-1.397, 1.15), (-1.47, 1.15), (-1.47, .95)]
    m.extrude(pull, -.129, -.091, 'metal', DARK)

def lod1(m):
    c = '#877a66'; m.box(-1.76, -1.64, -1.4, 1.4, -.3, 1.88, 'wood', c, 'd'); m.box(1.64, 1.76, -1.4, 1.4, -.3, 1.88, 'wood', c, 'd'); m.box(-1.63, 1.63, 1.3, 1.38, -.3, 1.86, 'wood', c, 'd'); m.box(-1.6, -.03, -1.4, -1.34, .07, 1.8, 'wood', c); beam(m, (1.66, -1.43, .93), (2.28, -2.86, .93), .06, 1.75, 'wood', c)
