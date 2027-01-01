"""Six empty steel beer kegs waiting for the distributor, two of them stacked."""
from _parts import *
NAME = 'kegs'; KIND = 'prop'; LIE = True
P = ((-.44, .2, 0), (0, .22, 0), (.44, .18, 0), (-.23, -.2, 0), (.24, -.18, 0), (-.22, .2, .6))
def keg(m, x, y, z, n):
    m.lathe([(.17, z), (.2, z + .1), (.2, z + .5), (.17, z + .58)], n=n, center=(x, y), slot='metal', color='#b4b7b6'); 
    if n > 6: disc(m, x, y, z + .54, .175, '#8b8e8d', n)
def lod0(m):
    [keg(m, *p, 11) for p in P[:5]]
    keg(m, -.22, .21, .585, 11)
    # Recessed coupler sockets stay below the top chimes of the returned kegs.
    for x, y, z in (*P[:5], (-.22, .21, .585)):
        m.lathe([(.047, z + .54), (.033, z + .568)], n=6, center=(x, y), slot='metal', color=GALV)
        disc(m, x, y, z + .568, .033, DARK, 6)

def lod1(m): [pole(m, x, y, z, z + .58, .19, '#b4b7b6', 4) for x, y, z in ((-.44, .2, 0), (0, .22, 0), (.44, .18, 0), (-.23, -.2, 0), (.24, -.18, 0))]
