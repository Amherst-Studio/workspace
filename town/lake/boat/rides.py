"""Fourteen rides for the C# twin -> csharp/test/expected.csv. The same rides stand in csharp/test/Test.cs.    python3 rides.py"""
import os
from trials import *
BX, BY = 7300., 12000.; T = skiff.T; NAMES = ('one at rest', 'full throttle', 'bend', 'two in wind and waves', 'rowing', 'turning with the oars', 'paddle', 'walks to the bow', 'four go over', 'up the beach', 'against the dock', 'tied up in wind', 'full of water', 'astern')
WHO = (('motor',), ('motor',), ('motor',), ('motor', 'rower'), ('rower',), ('rower',), ('paddler',), ('motor',), (), ('motor',), (), (), ('motor', 'rower'), ('motor',))
def start(i):
    b = boat(WHO[i], x=BX, y=BY, heading=30. if i in (3, 4, 5) else 0.); c = Input(); c.running = i in (1, 2, 3, 9, 13); c.tilt = 0. if c.running else 65.
    if i in (1, 2): c.gear = 1; c.throttle = 1.
    if i == 3: c.gear = 1; c.throttle = .5; b.waves = Waves(7., 200., 900.); c.wind = (-2.4, -6.6)
    if i == 4: c.oar_l = c.oar_r = .8
    if i == 5: c.oar_l = -.9; c.oar_r = .9
    if i == 6: c.paddle = .9
    if i == 8: b.people = [Person(80, (0, y, .36)) for y in (-1.4, -.6, .2, .8)]
    if i == 9: b.ground = lambda x, y: -1.2 + .12 * max(0., y - BY); c.gear = 1; c.throttle = .35
    if i == 10: b.docks = [Dock(BX + 1.6, BY - 8, BX + 1.6, BY + 8, 1.52, .3025)]; c.push = (60., 0, 0)
    if i == 11: b.p[0] += .1; b.docks = [Dock(BX + 1.6, BY - 8, BX + 1.6, BY + 8, 1.52, .3025)]; b.waves = Waves(8., 290., 500.); c.wind = (-8., 3.); b.lines = [Line(T['bow_eye'], (BX + .9, BY + 3.2, .35), 1.6), Line(T['cleats'][0], (BX + .9, BY - 3., .35), 1.3)]
    if i == 12: b.water = .7
    if i == 13: c.gear = -1; c.throttle = 1.
    return b, c
def change(i, t, b, c):
    """What happens on the way; t in hundredths of a second."""
    if i == 2 and t == 1000: c.steer = 15.
    if i == 7 and t == 300: b.people[0].to = (0., 1.12, .427)
    if i == 8 and t == 300:
        for p in b.people: p.to = (.6, p.at[1], .5)
    if i == 9 and t == 420: c.throttle = 0.; c.gear = 0; c.tilt = 60.
if __name__ == '__main__':
    with open(os.path.dirname(os.path.abspath(__file__)) + '/csharp/test/expected.csv', 'w') as f:
        for i in range(len(NAMES)):
            b, c = start(i)
            for k in range(1000):
                change(i, k * 2, b, c); b.step(.02, c)
                if k % 10 == 9: f.write(','.join([str(i), str(k * 2 + 2)] + [f'{v:.5f}' for v in (b.p[0] - BX, b.p[1] - BY, b.p[2], b.heading(), b.trim(), b.heel(), b.speed(), b.water, b.rpm)]) + '\n')
