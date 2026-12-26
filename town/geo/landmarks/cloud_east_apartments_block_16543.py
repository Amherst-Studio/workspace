"""Echo Hill townhouses, one row of eight with a small end annex (toa-16543), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan, ground file raised .61): gable ridge 9.44 m over the scan's zero, pitch .415; main floor 2.0, grade 2.0 at
 the doors (southeast) and about -.15 in the yard; eight houses 4.4 to 5.2 m wide between the deck walls; decks at 2.38; a low
 3.2 m wide annex with a flat gable to 3.65 on the southwest end. brick fire walls .25 to .45 m over the roof between the pairs. FOUND (listing photos of the complex): the family look.
 INFERRED: carports under the decks; the annex as a brick store. MADE UP: yard-side openings, end walls, annex door, roof pipes.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *
from cloud_east_apartments_block_16565 import firewalls

NAME = 'cloud_east_apartments_block_16543'; IDS = ['toa-16543']
SEAT = {'toa-16543': -1.18}
GROUND = {0: [-1.21, -1.25, -1.30, -1.34, -1.37, -1.36, -1.33, -1.26], 1: [-1.26, -0.21], 2: [-0.21, -0.84], 3: [-0.84, -0.18], 4: [-0.18, 0.43], 5: [0.43, 0.48], 6: [0.48, 0.81, 0.94, 0.81, 0.83, 0.91, 0.77, 0.70], 7: [0.70, 0.15, -0.63, -1.21]}
ROW = dict(angle=63.4, cuts=[-18.9, -14.3, -9.3, -4.35, .7, 5.6, 10.5, 15.35, 20.4], floor=2.0, narrow=True,
    step=[(0, 0), (.19, 0), (-.05, 0), (.08, 0), (-.13, 0), (0, 0), (-.22, 0), (-.08, 0)],
    front=-7.75, back=2.15, ridge=(9.44, -2.88), pitch=.415, yard=8.35, deck=2.38, screen=4.2,
    brick=[BRICK2, BRICK2, BRICK, BRICK, '#774235', '#774235', '#804738', '#804738'],
    door=[WHITE, '#d9dcd9', WHITE, '#4c5a48', WHITE, WHITE, '#6b3a35', WHITE], first=0, style=3, pier=.85,
    vents=[(-16.8, -4.6), (-11.8, -.8), (-7.0, -5.0), (-2.0, -1.0), (3.2, -4.4), (8.0, -.9), (12.8, -4.8), (17.8, -1.2)],
    ends=([(-3.0, 5.65, .9, 1.3), (1.0, 3.0, .8, 1.1)], [(-5.2, 5.65, .9, 1.3), (-.6, 3.0, 1.0, 1.2), (.4, .7, 1.0, .9)]),
    seat=SEAT['toa-16543'], ground=GROUND)

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
    firewalls(m, ROW, lod, {1: .42, 3: .42, 5: .42, 7: .3})
    annex(m, b, lod)

def annex(m, b, lod):
    """The low store on the southwest end: brick walls, a flat gable to 3.65 with its ridge along the row, one door."""
    f = Mesh(); g = slope(uv(b['ring'], ROW['angle']), GROUND, SEAT['toa-16543'])
    u0, u1, v0, v1, vm = -22.25, -18.9, -6.95, .12, -3.4
    ze, zr = 3.15, 3.68
    low = round(min(g(u, v) for u in (u0, u1) for v in (v0, v1)) - .25, 2)
    zd = round(g(u0, -2.0) + .05, 2)
    face(f, (u0, v1), (u0, v0), lambda w, L: bwall(w, L, low, ze, BRICK2, [W(v1 + 2.0, .95, zd, zd + 2.05, door=True, frame=SASH, leaf=TRIM, depth=.12)], lod))
    face(f, (u0, v0), (u1, v0), lambda w, L: bwall(w, L, low, ze, BRICK, [], lod))
    face(f, (u1, v1), (u0, v1), lambda w, L: bwall(w, L, low, ze, BRICK, [], lod))
    quadx(f, u0, [(v0, ze), (v1, ze), (vm, zr)], -1, 'brick', BRICK2)
    a, c = u0 - .15, u1
    f.poly([(a, v0 - .15, ze - .03), (c, v0 - .15, ze - .03), (c, vm, zr + .02), (a, vm, zr + .02)], 'roof_asphalt', ROOF)
    f.poly([(a, vm, zr + .02), (c, vm, zr + .02), (c, v1 + .15, ze - .03), (a, v1 + .15, ze - .03)], 'roof_asphalt', ROOF)
    for v_, sg in ((v0 - .15, -1), (v1 + .15, 1)):
        P = [(a, v_, ze - .17), (c, v_, ze - .17), (c, v_, ze - .03), (a, v_, ze - .03)]
        f.poly(P if sg < 0 else P[::-1], 'wood', TRIM)
    if not lod:
        bx_ = g(u0, -2.0)
        f.box(u0 - .5, u0, -2.65, -1.35, bx_ - .1, zd - .005, 'concrete', CONC, 'd')
    m.add(f, yaw=math.radians(ROW['angle']))
