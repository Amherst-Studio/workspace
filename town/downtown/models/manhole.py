"""Cast-iron manhole cover, 0.66 m, ring and raised lugs, sits 8 mm proud."""
from _parts import *
NAME = 'manhole'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .05
def lod0(m):
    m.lathe([(.42, .002), (.4, .012), (.345, .012), (.34, .006)], n=20, slot='metal', color='#54504b'); disc(m, 0, 0, .008, .335, '#4a4642', 20)
    for r, n in ((.1, 6), (.19, 10), (.275, 14)):
        for i in range(n): a = 6.2832 * i / n; c, s = math.cos(a), math.sin(a); m.poly([(r * c + u * c - v * s, r * s + u * s + v * c, .014) for u, v in ((-.022, -.03), (.022, -.03), (.022, .03), (-.022, .03))], 'metal', '#6b655e')
    # Lifting pockets between the lug rings. The existing disc forms their floor.
    for x in (-.14, .14):
        rings = [
            [(x + sx * w, sy * l, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for w, l, z in ((.013, .041, .008), (.011, .038, .014),
                            (.008, .031, .014), (.007, .030, .008))
        ]
        for outer, inner, color in zip(rings, rings[1:], ('#55493e', '#746a5e', '#383330')):
            for i in range(4):
                j = (i + 1) % 4
                m.poly([outer[i], outer[j], inner[j], inner[i]], 'metal', color)

def lod1(m): disc(m, 0, 0, .008, .41, '#524e49', 12)
