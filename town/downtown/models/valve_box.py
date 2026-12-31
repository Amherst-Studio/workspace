"""Round water-valve cover, 0.18 m, with its painted ring from the last survey."""
from _parts import *
NAME = 'valve_box'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .05
def lod0(m):
    m.lathe([(.12, .001), (.11, .01), (.085, .01), (.083, .005)], n=14, slot='metal', color='#57534d')
    disc(m, 0, 0, .007, .08, '#454139', 14)
    m.box(-.05, .05, -.008, .008, .008, .011, 'metal', '#6b655e', 'd')
    # Cast grip ribs on each side of the raised centre strip.
    for y in (-.03, .03):
        base = [(-.044, y - .005, .007), (.044, y - .005, .007), (.044, y + .005, .007), (-.044, y + .005, .007)]
        crest = [(-.038, y - .003, .0105), (.038, y - .003, .0105), (.038, y + .003, .0105), (-.038, y + .003, .0105)]
        for i in range(4):
            j = (i + 1) % 4
            m.poly([base[i], base[j], crest[j], crest[i]], 'metal', '#514c45')
        m.poly(crest, 'metal', '#746d62')

def lod1(m): disc(m, 0, 0, .008, .115, '#514d47', 8)
