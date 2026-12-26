"""Amity Place condominium, Amherst, built 1985: the southern row east of the parking court, higher cross gables at both ends (toa-9429).
MEASURED (scan/toa-9429.npz): row turned 3 degrees, running east-west; main ridge 9.2 m, pitch 0.75; bay gables on the north about 6.9 m;
the west block with its ridge 2 m south of the main one (10.5 m) and a north gable (8.2 m); the raised north slope at the east end
(ridge 9.8 m); low pieces on both ends (about 6 m); four chimneys; the deck about 1.55 m. Bays, deck and stair places from the record.
FOUND (see cloud_west_condos_rows_common.py and out/research/toa-9429.md): the design of the rows of this condominium: clapboard, white
trim, red doors, gabled front bays, sliding doors and patios at the back, brick walks. No photograph was surely of this row.
INFERRED: north as the front; which notches hold doors; the sage colour; the windows of the west block.
MADE UP: the windows of the end pieces, the deck's rails and lattice, what differs between the units.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import *

NAME, IDS = 'cloud_west_condos_9429', ['toa-9429']
SEAT = {'toa-9429': -.24}

# Row frame: y runs east, -x is north (the front).
P = dict(col=SAGE, xr=0., zr=9.2, k=.75, Y=(-9.1, 11.8), front=(-5.4, -6.4), back=(5.1, 6.1), eave_z=5.2, gable_z=6.85,
         fbays=[(-9.1, -5.5), (-4.2, -.5), (1.0, 4.7)],
         bbays=[(-7.9, -4.9), (-2.7, .2), (2.3, 5.5), (7.6, 10.6)],
         doors=[-4.85, .25, 5.45], storm=False,
         ground_front=[(-14.5, -.25), (-5, .15), (4, .3), (12, .5)], ground_back=[(-9, -.15), (4, -.1), (12, .35)],
         chimneys=[(3.0, -4.5, 9.6), (2.8, .6, 10.0), (1.8, 7.6, 10.9)], skylights=[], end_wins=(False, False), skirt=.7)

YW, YE = -14.5, -9.1                                             # the west block
ZB = lambda x: 10.5-.75*abs(x-2.0)

def west_block(m, lod):
    C = P['col']
    # north face: a gable over the outer part, a door notch beside it
    F = wall(m, (-4.3, -10.7), (-4.3, YW), -1.1, [(0, 6.35), (1.9, 8.15), (3.8, 6.35)], C, lod,
             groups=[[(.55, 1.25, 1.2, 2.55), (1.45, 2.35, 1.2, 2.55), (2.55, 3.25, 1.2, 2.55)],
                     [(.75, 1.35, 4.0, 5.1), (1.45, 2.35, 4.0, 5.55), (2.45, 3.05, 4.0, 5.1)]], k=21)
    if not lod:
        bar(F, 1.65, 2.15, 6.55, 7.0, 0, .025, C['trim'])
        for j in range(4): quad(F, 1.7, 2.1, 6.6+j*.09, 6.64+j*.09, .032, C['sash'])
    done(m, F)
    F = wall(m, (-3.4, YE), (-3.4, -10.7), -.9, ZB(-3.4)-.05, C, lod, holes=[(.34, 1.26, .25, 2.35)], k=22)
    door(F, .8, .25, C, lod)
    if not lod:
        lamp(F, .8, 2.7)
    done(m, F)
    if not lod:
        stoop(m, -3.4, -9.9, .25, -.1, 1.25, lod, -1, .7)
        m.box(-6.2, -4.45, -10.45, -9.35, -.8, -.07, 'brick', PAVE, 'd')
    done(m, wall(m, (-3.4, -10.7), (-4.3, -10.7), -1.1, [(0, ZB(-3.4)-.05), (.9, ZB(-4.3)-.05)], C, lod, k=23))
    # the gable's cheeks and roof
    xe = -3.47
    for y, flip in ((-10.7, False), (YW, True)):
        t = [(-4.3, y, ZB(-4.3)), (xe, y, 6.35), (-4.3, y, 6.35)]
        m.poly(t if flip else t[::-1], 'clapboard', C['wall'])
    cy = -12.6; h = 2.15; zl = 8.2-.947*h; xl = (zl-9.0)/.75; xt = (8.2-9.0)/.75
    roof4(m, [(-4.58, cy, 8.24), (-4.58, cy-h, zl+.04), (xl, cy-h, zl+.04), (xt, cy, 8.24)], C, lod)
    roof4(m, [(-4.58, cy+h, zl+.04), (-4.58, cy, 8.24), (xt, cy, 8.24), (xl, cy+h, zl+.04)], C, lod)
    if not lod:
        for e in (-h, h):
            beam(m, (-4.57, cy+e, zl-.06), (-4.57, cy, 8.14), .06, .18, C['trim'])
    # south face over the deck
    F = wall(m, (7.2, YW), (7.2, YE), -.85, ZB(7.2)-.05, C, lod,
             groups=[[(1.6, 2.7, 1.62, 3.7), (2.7, 3.8, 1.62, 3.7)], [(1.7, 2.66, 4.7, 6.0), (2.74, 3.7, 4.7, 6.0)]], k=24)
    if not lod:
        bar(F, 2.66, 2.74, 1.62, 3.7, -.07, -.02, C['sash'])
        bar(F, 2.78, 2.81, 2.55, 2.85, -.07, 0, METAL, 'metal')
        lamp(F, 1.2, 3.35)
    done(m, F)
    # west gable
    top = [(0, ZB(-4.3)-.05), (6.3, ZB(2.0)-.05), (11.5, ZB(7.2)-.05)]
    wins = [(x+4.3-.42, x+4.3+.42, z, z+1.2) for x, z in ((5.6, 4.6), (-2.5, 3.7), (-2.5, 1.1), (2.0, 7.3))]
    done(m, wall(m, (-4.3, YW), (7.2, YW), -1.1, top, C, lod, wins=wins, k=25))
    # east side: past the row's back wall, and the gable standing above the main roof
    done(m, wall(m, (7.2, YE), (5.1, YE), -.85, [(0, ZB(7.2)-.05), (1.1, ZB(6.1)-.05), (1.1, 9.2-.75*6.1), (2.1, 9.2-.75*5.1)], C, lod, k=26))
    g = [(0., YE, 9.2), (6.1, YE, 9.2-.75*6.1), (6.1, YE, ZB(6.1)-.05), (2.0, YE, ZB(2.0)-.05)]
    m.poly(g[::-1], 'clapboard', C['wall'])
    # roof
    a, b = YW-.3, YE+.3
    roof4(m, [(-4.27, a, ZB(-4.27)), (2.0, a, 10.5), (2.0, -10.7, 10.5), (-4.27, -10.7, ZB(-4.27))], C, lod)   # behind the gable
    roof4(m, [(-4.6, -10.7, ZB(-4.6)), (2.0, -10.7, 10.5), (2.0, b, 10.5), (-4.6, b, ZB(-4.6))], C, lod)
    roof4(m, [(2.0, a, 10.5), (7.5, a, ZB(7.5)), (7.5, b, ZB(7.5)), (2.0, b, 10.5)], C, lod)
    x, y, t = 4.9, -10.2, 11.5
    m.box(x-.55, x+.55, y-.38, y+.38, ZB(x+.55)-.1, t-.2, 'clapboard', C['wall'], 'du')
    if not lod:
        m.box(x-.64, x+.64, y-.47, y+.47, t-.199, t-.08, 'metal', '#6e716f')
        for dx in (-.25, .25):
            m.tube((x+dx, y, t-.1), (x+dx, y, t+.04), .11, .11, 8, 'metal', DARK)
        beam(m, (2.0, a, 10.52), (2.0, b, 10.52), .26, .07, shade(C['roof'], .88), 'roof_asphalt')
        beam(m, (-4.67, -10.45, ZB(-4.6)-.12), (-4.67, b, ZB(-4.6)-.12), .12, .11, C['trim'], 'metal')
        beam(m, (7.57, a, ZB(7.5)-.12), (7.57, b, ZB(7.5)-.12), .12, .11, C['trim'], 'metal')
        for y_ in (a+.015, b-.015):
            for xx in (-4.3, 7.5):
                beam(m, (xx, y_, ZB(xx)-.07), (2.0, y_, 10.43), .07, .18, C['trim'])
        for xx, yy in ((7.29, YW+.2), (-3.49, -9.25)):
            beam(m, (xx, yy, .1), (xx, yy, ZB(xx)-.25), .08, .08, C['trim'], 'metal')

def east_rise(m, lod):
    """The higher north slope over the eastern unit."""
    C = P['col']; y0, y1 = 6.2, 11.8
    Zr = lambda x: 9.8+.75*(x+.8) if x < -.8 else 9.8-.75*(x+.8)
    Zm = lambda x: 9.2+.75*x
    F = wall(m, (-4.9, y1), (-4.9, y0), Zm(-4.9)-.3, Zr(-4.9)-.05, C, lod)
    done(m, F)
    # the eastern front bay and its gable, under the raised slope
    a, b, xf, ez, peak = 7.4, 11.78, -6.9, 5.7, 7.25
    w = b-a; c = w/2
    tri = lambda z0, z1: [(c-.93, c-.31, z0, z1), (c-.49+.2, c+.29, z0, z1+.3), (c+.31, c+.93, z0, z1)]
    done(m, wall(m, (xf, b), (xf, a), -.4, [(0, ez), (c, peak-.08), (w, ez)], C, lod, groups=[tri(1.15, 2.75), tri(3.8, 4.95)], k=31))
    done(m, wall(m, (xf, a), (-5.4, a), -.4, ez, C, lod, k=32))
    done(m, wall(m, (-5.4, b), (xf, b), -.4, ez, C, lod, k=33))
    h = c+.14; ze = peak-(peak-ez)/c*h; o = xf-.25
    xt = (peak-10.4)/.75
    roof4(m, [(o, a+c, peak+.05), (o, a+c-h, ze+.05), (-4.9, a+c-h, ze+.05), (xt, a+c, peak+.05)], C, lod)
    roof4(m, [(o, a+c+h, ze+.05), (o, a+c, peak+.05), (xt, a+c, peak+.05), (-4.9, a+c+h, ze+.05)], C, lod)
    if not lod:
        for e in (-h, h):
            beam(m, (o+.01, a+c+e, ze-.06), (o+.01, a+c, peak-.06), .06, .18, C['trim'])
        for y in (a+.04, b-.04):
            m.box(xf-.035, xf+.09, y-.06, y+.06, .1, ez-.12, 'paint', C['trim'], 'd')
    for y, flip in ((y0, False), (y1, True)):
        q = [(-4.9, y, Zm(-4.9)), (0, y, 9.2), (-.8, y, Zr(-.8)-.05), (-4.9, y, Zr(-4.9)-.05)]
        m.poly(q[::-1] if flip else q, 'clapboard', C['wall'])
    a, b = y0-.25, y1+.25
    roof4(m, [(-5.2, a, Zr(-5.2)), (-.8, a, 9.8), (-.8, b, 9.8), (-5.2, b, Zr(-5.2))], C, lod)
    roof4(m, [(-.8, a, 9.8), (.15, a, Zr(.15)), (.15, b, Zr(.15)), (-.8, b, 9.8)], C, lod)
    if not lod:
        beam(m, (-.8, a, 9.82), (-.8, b, 9.82), .24, .07, shade(C['roof'], .88), 'roof_asphalt')
        for y in (a+.015, b-.015):
            beam(m, (-5.2, y, Zr(-5.2)-.07), (-.8, y, 9.73), .07, .17, C['trim'])

def deck(m, lod):
    """The raised deck south of the west block, with its stair along the outer edge."""
    C = P['col']; x0, x1, y0, y1, z = 7.2, 11.7, -13.0, -9.0, 1.55
    m.box(x0, x1, y0, y1, z-.22, z, 'wood', '#8b7b68')
    for x in (x0+.25, x1-.1):
        for y in (y0+.1, (y0+y1)/2, y1-.1):
            m.box(x-.07, x+.07, y-.07, y+.07, -.8, z-.221, 'wood', '#6e5f50', 'du')
    lattice(m, (x1-.03, y0+.2), (x1-.03, y1-.2), -.1, z-.2, C['fence'], lod, 1.9)
    lattice(m, (x0+.35, y0+.03), (x1-.2, y0+.03), -.1, z-.2, C['fence'], lod, 1.9)
    s0, s1 = -11.5, -8.5                                         # stair: top and foot
    for p, q in (((x0+.1, y0+.1), (x1-.28, y0+.1)), ((x1-.1, y0+.1), (x1-.1, s0-.1)), ((x0+.1, y1-.1), (x1-.1, y1-.1))):
        lattice(m, p, q, z+.08, .9, C['fence'], lod, 1.7)
    n = 1 if lod else 9
    for j in range(n):
        a = s0+(s1-s0)*j/n; b = s0+(s1-s0)*(j+1)/n
        zz = z-(z+.1)*(j+1)/(n+1)
        m.box(x1+.01, x1+1.05, a, b, zz-.2, zz, 'wood', '#8b7b68')
    if not lod:
        for x in (x1+.04, x1+1.02):
            beam(m, (x, s0, z+.9), (x, s1, .8), .07, .08, C['fence'])
            beam(m, (x, s0, z-.35), (x, s1, -.35), .06, .24, '#6e5f50', 'wood')
            for j in range(5):
                y = s0+.05+j*(s1-s0-.1)/4; t = (y-s0)/(s1-s0)
                zz = z*(1-t)-.1*t
                m.box(x-.04, x+.04, y-.04, y+.04, zz-.45, zz+.95, 'paint', C['fence'], 'd')
        m.tube((9.6, -11.6, z), (9.6, -11.6, z+.72), .04, .04, 7, 'metal', DARK)
        m.lathe([(0, z+.72), (.45, z+.72), (.45, z+.75), (0, z+.75)], 10, (9.6, -11.6), 'metal', '#5d6466', False)
        for dy in (-.75, .75):
            yy = -11.6+dy
            m.box(9.35, 9.85, yy-.25, yy+.25, z+.4, z+.46, 'wood', '#8a8d8f')
            m.box(9.35, 9.85, yy+(.19 if dy > 0 else -.25), yy+(.25 if dy > 0 else -.19), z+.461, z+.92, 'wood', '#8a8d8f')
            for dx in (9.38, 9.82):
                for e in (-.2, .2):
                    m.box(dx-.025, dx+.025, yy+e-.025, yy+e+.025, z, z+.399, 'wood', DARK, 'du')
        pot(m, 7.7, -9.5, z, 2)

def build(b, lod, m, pieces):
    r = Mesh()
    row(r, lod, P)
    patios(r, lod, P)
    front_garden(r, lod, P)
    west_block(r, lod)
    east_rise(r, lod)
    deck(r, lod)
    end_piece(r, lod, P['col'], (-3.9, 3.6), (11.8, 16.4), 0., 6.1, 3.7, .35, (-1.4, 1.2, 1.1))
    end_piece(r, lod, P['col'], (-.9, 4.3), (-14.52, -16.3), 1.0, 6.0, 3.7, -.9)
    turned(m, r, 3.0-90)
