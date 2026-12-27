"""Solar barn, Sunderland.
MEASURED USGS 18TXN699701: long asymmetric gable, short east barn, north lean-to.
FOUND Red metal and south array, https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
INFERRED Equipment entry from the yard. MADE UP boards, service doors, hardware and vents.
"""
import math
import numpy as np
from mesh import Mesh

NAME = 'cloud_na312_065'
IDS = ['na312-065']
IVORY = '#d6d1bc'


def frame(b, angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array(b['ring']) @ [[c, -s], [s, c]]


def face(m, a, b, low, high, slot, tint):
    m.poly([(*a, low), (*b, low), (*b, high), (*a, high)], slot, tint)


def gable(m, points, distance, height, pitch, roof, walls, lod, slot='roof_asphalt'):
    """Cut an authored wing at its ridge. Edge callbacks draw below the rake."""
    def z(p):
        return height - pitch * abs(distance(p))

    sides = [[], []]
    for i, (a, b) in enumerate(zip(points, points[1:] + points[:1])):
        da, db = distance(a), distance(b)
        edge = [a, b]
        if da * db < 0:
            edge.insert(1, a + (b-a) * da / (da-db))
        for j, sign in enumerate((1, -1)):
            if sign * da >= 0:
                sides[j].append(a)
            if len(edge) == 3:
                sides[j].append(edge[1])
        base = min(z(a), z(b)) - .19
        wall = walls.get(i)
        if wall:
            wall(a, b, base)
        else:
            face(m, a, b, -1.2, base, 'clapboard', '#8b8980')
        for p, q in zip(edge, edge[1:]):
            top = [(*q, z(q)-.12), (*p, z(p)-.12)]
            m.poly([(*p, base), (*q, base), *top], 'clapboard', walls['trim'])
            m.poly([*top[::-1], (*q, z(q)), (*p, z(p))], 'metal', walls['fascia'])
    for side in sides:
        if len(side) >= 3:
            m.poly([(*p, z(p)) for p in side], slot, roof)


def pierce(w, length, height, slot, colour, holes, lod):
    """Leave masonry out of the openings. Return the jambs to the sash plane."""
    ends = sorted({0, length, *(x for h in holes for x in h[:2])})
    for l, r in zip(ends, ends[1:]):
        z = -1.2
        for a, b, low, high, paint in sorted(holes, key=lambda h: h[2]):
            if a <= l and b >= r:
                face(w, (l, 0), (r, 0), z, low, slot, colour)
                z = high
        face(w, (l, 0), (r, 0), z, height, slot, colour)
    for l, r, low, high, paint in holes:
        y = .14 if not lod else 0
        face(w, (l, y), (r, y), low, high, 'glass' if paint.startswith('#4') else 'wood', paint)
        if lod:
            continue
        for x in (l, r):
            w.box(x-.04, x+.04, -.055, .15, low+.035, high-.035, 'paint', IVORY)
        for z in (low, high):
            w.box(l-.045, r+.045, -.09, .16, z-.035, z+.035, 'metal', IVORY)
        if paint.startswith('#4'):
            w.box((l+r)/2-.022, (l+r)/2+.022, .05, .145, low, high, 'paint', IVORY)
        elif r-l < 1.5:
            w.box(r-.18, r-.06, .025, .145, low+.97, low+1.01, 'metal', '#baa472')
            w.box(l-.075, r+.075, -.52, .01, -.24, low-.04, 'concrete', '#a39e92')
        else:
            for z in np.arange(low+.38, high, .38):
                face(w, (l+.05, .123), (r-.05, .123), z, z+.023, 'metal', '#615954')


def farm_wall(m, lod, colour, holes=(), pipe=False):
    def draw(a, b, top):
        w = Mesh()
        length = math.dist(a, b)
        pierce(w, length, top, 'board_batten', colour, holes, lod)
        if not lod:
            w.box(.06, .16, -.072, .01, -.1, top-.11, 'wood', IVORY)
            w.box(0, length, -.08, .025, top-.11, top, 'metal', '#857e71')
            if pipe:
                w.box(length-.25, length-.15, -.11, .01, .12, top-.11, 'metal', '#736e66')
                w.box(length-.75, length-.39, -.16, 0, 1.1, 1.58, 'metal', '#807f77')
        m.add(w, (*a, 0), math.atan2(*(b-a)[::-1]))
    return draw


def build(b, lod, m, pieces):
    r = frame(b, -14.4)
    barn = Mesh()
    red, shade, steel = '#943e32', '#843b32', '#bd5742'
    trim = dict(trim=red, fascia=IVORY)
    def wall(*holes, pipe=False):
        return farm_wall(barn, lod, red, holes, pipe)

    # The north plane runs three metres farther on the west half.
    gable(barn, [r[i] for i in (0, 1, 6, 7, 8, 13)],
          lambda p: p[1]+4.46-.01*p[0], 7.46, .33, steel,
          {**trim, 0: wall((3, 4, .12, 2.22, '#77544a'), (9, 11, 1.7, 2.55, '#40535a'),
                           (19, 21, 1.7, 2.55, '#40535a'), pipe=True),
           2: wall((2, 6.2, .32, 4.1, '#b4aa94'), (8, 9, .32, 2.42, '#735247'),
                   (11, 15, .32, 4.1, '#b4aa94'), pipe=True),
           3: wall(), 4: wall((2, 6, .26, 3.55, '#a79f92')),
           5: farm_wall(barn, lod, shade, [(5, 10, .22, 4.45, '#aa9983')], True)},
          lod, 'roof_seam')
    gable(barn, [r[i] for i in (2, 3, 4, 5)], lambda p: p[1]+2.55, 5.78, .33,
          '#be6049', {**trim, 0: wall(), 1: wall((3, 7, .39, 3.64, '#aeaa99'), pipe=True),
                      2: wall((2, 3, .3, 2.4, '#684339'))}, lod, 'roof_seam')
    gable(barn, [r[i] for i in (9, 10, 11, 12)], lambda p: p[1]-5, 4.01, .095,
          '#9b6252', {**trim, 0: wall(), 1: wall((1, 2, .13, 2.23, '#65453a')), 2: wall()},
          lod, 'roof_seam')
    barn.box(5.65, 5.92, 2.64, 2.89, 2.14, 2.47, "metal", "#474039")
    barn.box(5.69, 5.88, 2.88, 2.91, 2.18, 2.39, "paint", "#e9ddb9")
    # Aerial shows a broad panel field along the southern pitch.
    def panel(x, y):
        return (x, y, 7.53+.33*(y+4.46-.01*x))
    # Three dark banks, with two clear transverse gaps in the intensity image.
    for left, right in [(-13, -5.2), (-4.6, 4.05), (4.7, 12.4)]:
        count = 1 if lod else 6
        span = (right-left)/count
        for i in range(count):
            a = left + i*span
            c = a + span - .035
            barn.poly([panel(a,-10.53), panel(c,-10.53), panel(c,-4.96), panel(a,-4.96)],
                      'metal_panel', '#404953')
    m.add(barn, yaw=math.radians(-14.4))
