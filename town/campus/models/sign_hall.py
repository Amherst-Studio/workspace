"""Low building sign: a dark panel between two granite posts, one plain word."""
from _parts import *
NAME = 'sign_hall'; KIND = 'prop'; SKIRT = .25; SOLID = [(-1.0, 1.0, -.13, .13)]
def lod0(m, lod=0):
    for x in (-.86, .86): m.box(x - .13, x + .13, -.13, .13, -.25, 1.05, 'stone', '#9d9993', 'd')
    m.box(-.73, .73, -.04, .04, .28, .9, 'metal', '#3b2a2a'); 
    if not lod: text(m, 'HALL', 0, -.041, .5, .2, '#e6e1d2'); m.box(-.6, .6, -.044, -.04, .4, .412, 'paint', '#b9ae93', 'b')
def lod1(m): lod0(m, 1)
