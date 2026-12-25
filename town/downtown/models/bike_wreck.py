"""A stripped bicycle frame still locked to a ring in the ground, front wheel gone."""
from _parts import *
import bicycle as B
NAME = 'bike_wreck'; KIND = 'prop'; LIE = True
def lod0(m): B.frame(m, '#7a3f33'); B.wheel(m, -.52, bent=.1); pole(m, .1, .06, 0, .5, .03, GALV, 6)
def lod1(m): B.frame(m, '#7a3f33', 1); B.wheel(m, -.52, 1)
