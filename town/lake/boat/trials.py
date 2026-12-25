"""Test rides of the skiff. Used by test_boat.py and by the C# comparison."""
import math, copy
import skiff
from skiff import *
MPH = 2.23694
def boat(people=('motor',), kg=80., **k):
    b = Skiff(**k); kg = kg if isinstance(kg, (list, tuple)) else [kg] * len(people)
    for w, m in zip(people, kg): b.add(m, w)
    return b
def run(b, c, t, dt=.02, each=None):
    for i in range(round(t / dt)):
        b.step(dt, c)
        if each: each(b)
    return b
def top(b, t=40.): c = Input(); c.gear = 1; c.throttle = 1.; run(b, c, t); return b.speed() * MPH
def hull(kg, gear_kg):
    """Another hull of the same shape: for owners' figures measured with a lighter boat."""
    old = skiff.T['mass']; skiff.T['mass'] = [[kg, *old[0][1:]], old[1], [gear_kg, *old[2][1:]]]; return old
