"""One loose shopping cart, grey wire, handle in the place's colour, nose toward +X."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'cart'; KIND = 'prop'; SKIRT = .03; SOLID = [(-.52, .52, -.3, .3)]
def turned(m, f):
    t = Mesh(); f(t); m.add(t, yaw=-math.pi / 2)
def lod0(m): turned(m, lambda t: cart(t))
def lod1(m): turned(m, lambda t: cart_far(t, 0, 0))
