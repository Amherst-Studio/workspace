"""Long timber planter with autumn mums and grass, used to close a gap or edge a cafe."""
from _parts import *
NAME = 'planter_long'; KIND = 'prop'; SKIRT = .05
def lod0(m):
    m.box(-.9, .9, -.24, .24, -.05, .5, 'wood', '#5f5346', 'du'); m.box(-.93, .93, -.27, -.21, .5, .54, 'wood', '#6d6051'); m.box(-.93, .93, .21, .27, .5, .54, 'wood', '#6d6051'); m.box(-.93, -.87, -.21, .21, .5, .54, 'wood', '#6d6051', 'fb'); m.box(.87, .93, -.21, .21, .5, .54, 'wood', '#6d6051', 'fb')
    m.poly([(-.87, -.21, .47), (.87, -.21, .47), (.87, .21, .47), (-.87, .21, .47)], 'paint', '#4a3d30'); R = random.Random(2)
    for x, c in ((-.65, '#b5562d'), (-.28, '#c9992f'), (.1, '#8a3040'), (.46, '#c9992f')): m.lathe([(.1, .47), (.19, .56), (.17, .68), (.07, .74), (0, .745)], n=7, center=(x, R.uniform(-.03, .03)), slot='paint', color=c)
    G = Mesh(); blades(G, R, .62, .84, -.12, .12, 34, .65, ('#b7a467', '#8f9450', '#a4915a')); m.add(G, (0, 0, .47))

    # Stained timber cleats under each rim, bevelled clear of wet paving.
    for side in (-1, 1):
        inner, outer = side * .24, side * .264
        for x in (-.64, .64):
            left, right = x + side * .045, x - side * .045
            heel0, heel1 = (left, inner, .075), (right, inner, .075)
            toe0, toe1 = (left, outer, .105), (right, outer, .105)
            top0, top1 = (left, outer, .5), (right, outer, .5)
            m.poly([toe0, toe1, top1, top0], 'wood', '#806a52')
            m.poly([heel0, toe0, top0, (left, inner, .5)], 'wood', '#806a52')
            m.poly([toe1, heel1, (right, inner, .5), top1], 'wood', '#806a52')
            m.poly([heel0, heel1, toe1, toe0], 'wood', '#8b755c')

def lod1(m): m.box(-.92, .92, -.26, .26, -.05, .52, 'wood', '#64584a', 'd'); m.box(-.82, -.1, -.17, .17, .52, .72, 'paint', '#b5702d', 'd'); m.box(-.06, .55, -.17, .17, .52, .7, 'paint', '#a0503a', 'd'); m.box(.62, .84, -.1, .1, .52, 1.0, 'paint', '#a19a5c', 'd')
