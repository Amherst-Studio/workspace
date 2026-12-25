"""Empty aluminium boat lift with winch wheel and a faded tan canopy."""
from _parts import *
NAME = 'lift_boat'; KIND = 'large'; SKIRT = 1.4
ALU, ALU2, TAN, TAN2, BUNK = '#b0b4b5', '#94999b', '#bda983', '#ad9973', '#4d5356'
XP, YP = 1.38, (-1.1, -4.9)
SOLID = [(s * XP - .09, s * XP + .09, y - .09, y + .09) for s in (-1, 1) for y in YP]

def cloth(m, p, color):
    if len(p) == 4: sheet(m, p[:3], color); sheet(m, [p[0], p[2], p[3]], color)
    else: sheet(m, p, color)

def sheet(m, p, color):
    """Both sides of a sheet, the under one 8 mm lower so that neither shades the other."""
    m.poly(p, 'paint', color); x = [q[0] for q in p]; y = [q[1] for q in p]
    d = (-.008 if x[0] > 0 else .008, 0, 0) if max(x) - min(x) < 1e-6 else (0, -.008 if y[0] < -3 else .008, 0) if max(y) - min(y) < 1e-6 else (0, 0, -.008)
    if d[2] == 0:
        u = [p[1][i] - p[0][i] for i in range(3)]; v = [p[2][i] - p[0][i] for i in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        k = 0 if d[0] else 1; a = .008 if n[k] < 0 else -.008; d = (a, 0, 0) if k == 0 else (0, a, 0)
    m.poly([(a + d[0], b + d[1], c + d[2]) for a, b, c in p[::-1]], 'paint', color)

def canopy(m):
    """Low gable along Y with a short valance, seen from both sides."""
    Y = [0, -.35, -3.0, -5.65, -6.0]; E = [2.42, 2.52, 2.53, 2.52, 2.42]; R = [2.68, 2.88, 2.90, 2.88, 2.68]
    for i in range(4):
        a, b = Y[i], Y[i + 1]
        for s in (-1, 1):
            cloth(m, [(s * 1.5, a, E[i]), (s * 1.5, b, E[i + 1]), (0, b, R[i + 1]), (0, a, R[i])][::-s], TAN)
            cloth(m, [(s * 1.5, a, E[i] - .17), (s * 1.5, b, E[i + 1] - .17), (s * 1.5, b, E[i + 1]), (s * 1.5, a, E[i])][::s], TAN2)
    for y, i in ((0, 0), (-6.0, 4)):
        cloth(m, [(-1.5, y, E[i] - .17), (1.5, y, E[i] - .17), (1.5, y, E[i]), (0, y, R[i]), (-1.5, y, E[i])], TAN2)

def wheel(m, x, y, z, r, n):
    P = [(x, y + r * math.cos(6.2832 * i / n), z + r * math.sin(6.2832 * i / n)) for i in range(n)]
    for i in range(n): rod(m, P[i], P[(i + 1) % n], .022, DARK, n=5)
    for i in range(0, n, n // 4): rod(m, (x, y, z), P[i], .014, ALU2)
    rod(m, (x - .03, y, z), (x + .14, y, z), .045, STEEL, n=6, caps=True)

def lod0(m):
    for s in (-1, 1):
        x = s * XP
        for y in YP:
            m.box(x - .045, x + .045, y - .045, y + .045, -1.4, 1.35, 'metal', ALU, 'd')
            m.box(x - .12, x + .12, y - .12, y + .12, -1.4, -1.36, 'metal', ALU2)
            m.box(x - .065, x + .065, y - .065, y + .065, 1.35, 1.39, 'metal', ALU2)
        beam(m, (x, YP[0] - .045, 1.29), (x, YP[1] + .045, 1.29), .06, .09, 'metal', ALU)
        beam(m, (x, -.55, -.95), (x, -5.45, -.95), .07, .1, 'metal', ALU2)
        beam(m, (s * 1.27, -.55, .12), (s * 1.27, -5.45, .12), .08, .12, 'metal', ALU)
        for y in YP:
            rod(m, (s * 1.33, y, 1.27), (s * 1.27, y + .08 * (1 if y > -3 else -1), .17), .008, DARK, n=4)
            beam(m, (x, y, -.95), (x, -3.0, 1.26), .035, .035, 'metal', ALU2, False)
        for y in (-.35, -3.0, -5.65):
            ya = YP[0] if y > -3 else (YP[1] if y < -3 else None)
            z = 2.50
            if ya is None: continue
            rod(m, (x, ya, 1.39), (s * 1.47, y, z), .024, ALU, n=6)
            rod(m, (x, ya, 1.39), (s * 1.47, -3.0, z), .02, ALU, n=5)
        rod(m, (s * 1.47, -.02, 2.42), (s * 1.47, -.35, 2.50), .024, ALU); rod(m, (s * 1.47, -.35, 2.50), (s * 1.47, -5.65, 2.50), .024, ALU, n=6); rod(m, (s * 1.47, -5.65, 2.50), (s * 1.47, -5.98, 2.42), .024, ALU)
    for y in (-.35, -3.0, -5.65):
        for s in (-1, 1): rod(m, (s * 1.47, y, 2.50), (0, y, 2.86), .02, ALU)
    for y in YP:
        beam(m, (-1.27, y, .03), (1.27, y, .03), .09, .1, 'metal', ALU2, False)
        beam(m, (-1.33, y, -1.05), (1.33, y, -1.05), .07, .08, 'metal', ALU2, False)
    for x in (-.55, .55):
        beam(m, (x, -.7, .25), (x, -5.3, .25), .14, .06, 'wood', BUNK)
        for y in YP: m.box(x - .04, x + .04, y - .04, y + .04, .08, .22, 'metal', ALU2, 'ud')
    wheel(m, -1.52, YP[0], 1.0, .33, 16)
    m.box(-1.47, -1.42, YP[0] - .07, YP[0] + .07, .9, 1.1, 'metal', STEEL)
    canopy(m)

def lod1(m):
    for s in (-1, 1):
        x = s * XP
        for y in YP:
            m.box(x - .045, x + .045, y - .045, y + .045, -1.4, 1.35, 'metal', ALU, 'ud')
            rod(m, (x, y, 1.35), (s * 1.47, -.35 if y > -3 else -5.65, 2.45), .03, ALU, n=3)
        beam(m, (x, YP[0], 1.29), (x, YP[1], 1.29), .06, .09, 'metal', ALU, False)
        beam(m, (s * 1.27, -.55, .12), (s * 1.27, -5.45, .12), .08, .12, 'metal', ALU, False)
    for x in (-.55, .55): m.box(x - .07, x + .07, -5.3, -.7, .22, .28, 'wood', BUNK, 'd')
    for y in YP: beam(m, (-1.27, y, .03), (1.27, y, .03), .09, .1, 'metal', ALU2, False)
    for i in range(4):
        a, b = [(-.33, 0), (0, .33), (.33, 0), (0, -.33)][i], [(0, .33), (.33, 0), (0, -.33), (-.33, 0)][i]
        rod(m, (-1.52, YP[0] + a[0], 1.0 + a[1]), (-1.52, YP[0] + b[0], 1.0 + b[1]), .03, DARK, n=3)
    Y = [0, -3.0, -6.0]; E = [2.42, 2.53, 2.42]; R = [2.68, 2.90, 2.68]
    for i in range(2):
        for s in (-1, 1):
            a, b = Y[i], Y[i + 1]
            cloth(m, [(s * 1.5, a, E[i]), (s * 1.5, b, E[i + 1]), (0, b, R[i + 1]), (0, a, R[i])][::-s], TAN)
            cloth(m, [(s * 1.5, a, E[i] - .17), (s * 1.5, b, E[i + 1] - .17), (s * 1.5, b, E[i + 1]), (s * 1.5, a, E[i])][::s], TAN2)
