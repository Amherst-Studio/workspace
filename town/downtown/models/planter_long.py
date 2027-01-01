"""Long timber planter with autumn mums and grass, used to close a gap or edge a cafe."""
from _parts import *
NAME = 'planter_long'; KIND = 'prop'; SKIRT = .05

# Autumn bronze, gold, burgundy and apricot.
MUMS = (
    (-.685, .765, .30, ('#963415', '#cd5022', '#fa914d')),
    (-.330, .708, .99, ('#b7791c', '#e9a025', '#ffcb53')),
    (.039, .798, .55, ('#76243b', '#ad354e', '#cd5368')),
    (.421, .695, 1.51, ('#953621', '#d47b27', '#ffbb55')),
)
FOLIAGE = ('#33452a', '#456037', '#797c37', '#636e31')

def bloom(m, rng, x, y, z, bearing, tilt, radius, colors):
    # A fluted rosette tilted out from the foliage.
    c, s = math.cos(bearing), math.sin(bearing)
    pitch, rise = math.cos(tilt), math.sin(tilt)
    def point(angle, width, height):
        u, v = math.cos(angle) * width, math.sin(angle) * width
        out = u * pitch + height * rise
        return x + c * out - s * v, y + s * out + c * v, z - u * rise + height * pitch
    phase = rng.random()
    centre = (x, y, z)
    petals = 5 if radius > .064 else 4
    edge = []
    for i in range(2 * petals):
        width = rng.uniform(.93, 1.11) if i % 2 else rng.uniform(.61, .77)
        lift = rng.uniform(.009, .02) if i % 2 else .003
        edge.append(point(phase + i * math.pi / petals, radius * width, lift))
    for i in range(2 * petals):
        tint = colors[rng.choice((0, 1, 1)) if i % 2 else rng.choice((1, 2, 2))]
        m.poly([centre, edge[i - 1], edge[i]], 'paint', tint)

    # The yellow centre spans three raised petal ridges.
    top = [tuple(.69 * u + .31 * v for u, v in zip(centre, edge[i]))
           for i in (1, 5 if petals == 5 else 3, 7)]
    m.poly(top, 'paint', '#efb02d')

def mum(m, rng, x, y, height, phase, colors):
    def radial(angle, width, z):
        return x + width * math.cos(angle), y + width * math.sin(angle), z
    width, drop = .168, .104
    shoulder = height - drop
    for i in range(6):
        a = phase + i * math.pi / 3
        next_a = a + math.pi / 3
        root = radial(a, .144, .47)
        leaf = radial(a, width, shoulder)
        m.poly([root, radial(next_a, .144, .47), radial(next_a, width, shoulder), leaf], 'paint', FOLIAGE[0])
        m.poly([leaf, radial(next_a, width, shoulder), (x, y, height)], 'paint', FOLIAGE[i % 2])
        for side in (-1, 1):
            base = radial(a + side * .38, .145, shoulder + .011)
            tip = radial(a + side * .31, rng.uniform(.188, .245), shoulder - rng.uniform(.038, .161))
            m.poly([leaf, tip, base] if side == 1 else [base, tip, leaf], 'paint', FOLIAGE[rng.choice((1, 2, 3))])
    bloom(m, rng, x, y, height, phase, .28, .078, colors)
    for i in range(6):
        # Root each head on a leaf ridge. Alternate large and small flowers.
        a = phase + i * math.pi / 3
        spread = rng.uniform(.106, .162)
        centre = radial(a, spread, height - drop * spread / width)
        size = rng.uniform(.052, .064) if i % 2 else rng.uniform(.068, .083)
        bloom(m, rng, *centre, a, rng.uniform(.54, 1.04), size, colors)

def lod0(m):
    m.box(-.9, .9, -.24, .24, -.05, .5, 'wood', '#5f5346', 'du'); m.box(-.93, .93, -.27, -.21, .5, .54, 'wood', '#6d6051'); m.box(-.93, .93, .21, .27, .5, .54, 'wood', '#6d6051'); m.box(-.93, -.87, -.21, .21, .5, .54, 'wood', '#6d6051', 'fb'); m.box(.87, .93, -.21, .21, .5, .54, 'wood', '#6d6051', 'fb')
    m.poly([(-.87, -.21, .47), (.87, -.21, .47), (.87, .21, .47), (-.87, .21, .47)], 'paint', '#4a3d30')
    # Shadowed inner faces close the space between soil and timber cap.
    edges = [(-.87, -.21), (.87, -.21), (.87, .21), (-.87, .21)]
    for i, (x, y) in enumerate(edges):
        u, v = edges[i - 1]
        m.poly([(u, v, .47), (u, v, .5), (x, y, .5), (x, y, .47)], 'wood', '#4a3d30')
    grass = random.Random(2)
    flowers = random.Random(12)
    for x, height, angle, palette in MUMS:
        mum(m, flowers, x, grass.uniform(-.03, .03), height, angle, palette)
    tuft = Mesh()
    blades(tuft, grass, .62, .84, -.12, .12, 25, .65, ('#b7a467', '#8f9450', '#a4915a'))
    m.add(tuft, (0, 0, .47))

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
