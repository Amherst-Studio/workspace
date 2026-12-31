"""Drift of fallen maple leaves 1.6 m long, blown against an edge."""
from _parts import *
NAME = 'leaves'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .02
def lod0(m, n=210):
    R = random.Random(23)
    for i in range(n):
        x = R.uniform(-.8, .8); y = -abs(R.gauss(0, .16)); a = R.uniform(0, 6.28); r = R.uniform(.035, .065); z = .004 + max(0, .035 * (1 + y * 5)) * R.random(); t = R.uniform(-.015, .03); c, s = math.cos(a), math.sin(a)
        m.poly([(x + r * c, y + r * s, z + .002 + max(t, 0)), (x - r * s, y + r * c, z), (x - r * c, y - r * s, z + max(-t, 0)), (x + r * s, y - r * c, z)], 'paint', R.choice(('#b5562d', '#c98a2f', '#9a4426', '#a8742f', '#7a5230', '#c46a2a')))
    # Two folded maple leaves break up the exposed edge of the drift.
    if n == 210:
        outline = (
            (.06, -.55, .006), (.47, -.48, .004), (.93, -.12, .010),
            (.51, -.05, .006), (.68, .53, .013), (.26, .39, .008),
            (0, 1, .019), (-.25, .35, .009), (-.63, .55, .012),
            (-.49, .01, .006), (-.91, -.13, .008), (-.51, -.46, .004),
            (-.06, -.55, .006), (0, -.22, .014), (-.14, -.93, .004),
        )
        for x, y, yaw, scale, lit, shade in (
            (-.28, -.33, .75, .048, '#c27439', '#ad5430'),
            (.43, -.26, .15, .044, '#ce9646', '#b77b32'),
        ):
            c, s = math.cos(yaw), math.sin(yaw)
            points = [(x + scale * (u * c - v * s), y + scale * (u * s + v * c), z)
                      for u, v, z in outline]
            blade, ridge, stem = points[:13], points[13], points[14]
            for i, (a, b) in enumerate(zip(blade, blade[1:] + blade[:1])):
                m.poly([ridge, a, b], 'paint', lit if i < 6 else shade)
            m.poly([blade[0], blade[-1], stem], 'paint', '#845532')

def lod1(m): lod0(m, 28)
