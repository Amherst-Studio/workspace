"""Echo Hill townhouses, one row of six (toa-16565), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 7.77 m over the door grade, pitch .41; six houses about 6.2 m wide; the middle two set .36 m
 toward the yard side; brick fire walls about .45 m over the roof between the pairs of houses; deck walls to 2.45 m; something flat
 at 3 m over one deck (taken as an awning); grade .2 m in front, 2 m lower behind. FOUND (listing photos of the complex): see the
 family file. INFERRED: the decks stand over two-car carports. MADE UP: yard-side openings, end walls, roof pipes, awning cloth,
 door colours, brick tone of each house.

firewalls() is also used by the other rows whose scan shows such walls.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *

NAME = 'cloud_east_apartments_block_16565'; IDS = ['toa-16565']
SEAT = {'toa-16565': .7}
GROUND = {0: [-.78, -1.15, -1.27, -1.31, -1.32, -1.32, -1.34, -1.35], 1: [-1.35, -.09, .62, .85], 2: [.85, 1.00, .91],
          3: [.91, .90], 4: [.90, .87, .87, .88, .89], 5: [.89, .67, -.08, -.78]}
ROW = dict(angle=51.4, cuts=[-18.5, -12.38, -6.26, -.13, 6.05, 12.18, 18.5],
    step=[(-.08, 0), (-.08, 0), (.36, 0), (.36, 0), (0, 0), (0, 0)],
    front=-8.45, back=2.62, ridge=(7.77, -2.95), pitch=.41, yard=8.4, deck=.5, screen=2.4,
    seat=SEAT['toa-16565'], ground=GROUND,
    brick=['#80483a', '#80483a', '#753f31', '#753f31', BRICK, BRICK],
    door=['#d8d2c0', WHITE, WHITE, '#4a5563', WHITE, WHITE], first=0, pier=1.02, style=1,
    vents=[(-14.9, -.6), (-10.4, -4.4), (-3.9, -.7), (1.6, -4.5), (8.3, -.5), (16.9, -4.2)], stack=[],
    ends=([(-5.0, 3.6, 1.1, 1.3), (-1.0, -1.5, 1.1, .9)], [(-6.2, 3.7, .9, 1.2), (-6.2, 1.0, .9, 1.2), (.0, 3.7, .9, 1.2)]))

def firewalls(m, p, lod, walls):
    """walls: {boundary number: height above the roof}. A coped brick wall running over both roof slopes."""
    f = Mesh()
    for k, h in walls.items():
        vm, zr, vf, vb = profile(p, k); H = height(p, k); u = p['cuts'][k]; a, c_ = u - .15, u + .15
        for va, vc in ((vf - OV - .012, vm), (vm, vb + OV + .012)):
            za, zc = H(va), H(vc)
            for x, sg in ((a, -1), (c_, 1)):
                quadx(f, x, [(va, za - .03), (vc, zc - .03), (vc, zc + h), (va, za + h)], sg, 'brick', BRICK2)
            f.poly([(a - .02, va, za + h), (c_ + .02, va, za + h), (c_ + .02, vc, zc + h), (a - .02, vc, zc + h)], 'metal', CAP)
        for v_, sg in ((vf - OV - .012, -1), (vb + OV + .012, 1)):
            P = [(a, v_, H(v_) - .17), (c_, v_, H(v_) - .17), (c_, v_, H(v_) + h), (a, v_, H(v_) + h)]
            f.poly(P if sg < 0 else P[::-1], 'brick', BRICK2)
    m.add(f, yaw=math.radians(p['angle']))

def awning(m, p, i, u0, u1, v1, color):
    """A plain cloth awning on the yard wall of house i, out to v1."""
    f = Mesh(); vb = profile(p, i)[3]
    top = [(u0, vb, 3.3), (u1, vb, 3.3), (u1, v1, 2.9), (u0, v1, 2.9)]
    f.poly(top[::-1], 'wood', color); f.poly([(x, v, z - .03) for x, v, z in top], 'wood', shade(color, .7))
    f.poly([(u1, v1, 2.72), (u0, v1, 2.72), (u0, v1, 2.9), (u1, v1, 2.9)], 'wood', shade(color, .85))
    m.add(f, yaw=math.radians(p['angle']))

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
    firewalls(m, ROW, lod, {1: .45, 3: .45, 5: .42})
    awning(m, ROW, 4, 7.1, 11.8, 4.15, '#6f7a66')
