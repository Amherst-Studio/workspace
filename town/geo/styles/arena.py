"""Campus arena: a glazed concourse base on the surveyed footprint, a tall chamfered bowl of light metal and
precast with vertical joints, a deep raised roof edge, exposed roof trusses, big doors and plant."""
import math, os, importlib.util
import numpy as np
from shapely.geometry import Polygon
from mesh import Mesh
import largedress as Ld

_s = importlib.util.spec_from_file_location('_school_helpers', os.path.join(os.path.dirname(__file__), 'school.py'))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)


def bar(m, a, c, t, z0, z1, slot, col):
    """Box from point a to point c (plan), t thick."""
    d = c - a
    L = float(np.linalg.norm(d))
    o = Mesh()
    o.box(0, L, -t / 2, t / 2, z0, z1, slot, col)
    m.add(o, at=(float(a[0]), float(a[1]), 0), yaw=math.atan2(d[1], d[0]))


def design(b, rng):
    H = b.height or 18.0
    b.found = .4
    base_top = min(8.6, H * .45)
    eave = base_top - .6
    concrete = '#bdb9ae'
    metal = '#b4bbc0'
    P = Polygon(b.ring).buffer(0)
    longest = max(zip(b.ring, b.ring[1:] + b.ring[:1]), key=lambda e: math.dist(*e))
    ang = math.atan2(longest[1][1] - longest[0][1], longest[1][0] - longest[0][0])
    floors = [dict(h=4.6, sill=.2, use='living'), dict(h=eave - b.found - 4.6, sill=1.2, use='living')]
    side = dict(window='punched_window', win_size=(1.4, 1.7), rhythm='even', bay=6.0, margin=1.5,
                belt=('concrete', '#8e8a82', .45), cornice=(.2, .5, 0, '#d2cfc6', 0.), base=('concrete', '#77736c', .7),
                pilasters=1)
    glass = dict(window='curtain_panel', win_size=(1.5, 4.0), rhythm='ribbon', bay=1.55, margin=1.0, pilasters=4)
    masses = [S.mass(b.ring, b.found, floors, side, front=glass, parapet=.6)]

    lobby = S.entrance(b, base_top + 1.4, 26.0, 3.5)
    if lobby:
        lobby['walls'].update(color='#e0ded7', win_size=(1.5, 4.3), margin=.5,
                              cornice=(.5, 1.1, 0, '#e0ded7', 0.))
        lobby['floors'] = [dict(h=4.8, sill=.12, use='living'), dict(h=base_top + 1.4 - b.found - 4.8, sill=.25, use='living')]
    r = None
    for inset in (3.0, 1.5):
        r = S.rect_in(P.buffer(-inset, join_style=2), ang, 84, 70, 1.0)
        if r:
            break
    bowl = None
    if r:
        ring = [np.array(p) for p in r[0]]
        cut = min(11.0, .18 * min(np.linalg.norm(ring[1] - ring[0]), np.linalg.norm(ring[2] - ring[1])))
        bowl = []
        for i, p in enumerate(ring):
            for q in (ring[i - 1], ring[(i + 1) % 4]):
                v = p + (q - p) / np.linalg.norm(q - p) * cut
                bowl.append((round(float(v[0]), 3), round(float(v[1]), 3)))
        top = H - 2.4                                   # roof deck; the trusses reach the surveyed height
        up = top - eave
        fl = [dict(h=eave - b.found, use='blank'), dict(h=up, sill=max(.5, up - 2.2), use='living')]
        bw = dict(slot='metal_panel', color=metal, window='clerestory', win_size=(3.0, .9), rhythm='ribbon', bay=3.1,
                  margin=4.0, belt=None, base=None, cornice=None, pilasters=None)
        masses.append(S.mass(bowl, b.found, fl, bw, parapet=.5))

    if lobby:
        masses.append(lobby)

    def shell(m, lod):
        if not bowl:
            return
        top = H - 2.4
        pts = [np.array(p) for p in bowl]
        for e, (a, c) in enumerate(zip(pts, pts[1:] + pts[:1])):
            L = float(np.linalg.norm(c - a))
            d = (c - a) / L
            n = np.array([d[1], -d[0]])
            # deep raised roof edge and a darker band where the bowl leaves the concourse
            bar(m, a + n * .38, c + n * .38, .7, top - .9 - e * .007, top + .8 + e * .007, 'metal_panel', '#e0ded7')
            bar(m, a + n * .1, c + n * .1, .2, base_top - e * .007, base_top + 1.1 + e * .007, 'metal_panel', '#6f7a84')
            if lod:
                continue
            k = max(1, round(L / 4.5))
            for j in range(k):
                p = a + d * (L * j / k)
                wide = j % 3 == 0
                bar(m, p, p + n * (.28 if wide else .08), .45 if wide else .09, base_top + 1.1, top - .9,
                    'concrete' if wide else 'metal', concrete if wide else '#80878d')
        # exposed trusses across the short span
        u = np.array([math.cos(ang), math.sin(ang)])
        v = np.array([-u[1], u[0]])
        U, V = [p @ u for p in pts], [p @ v for p in pts]
        along, across, (a0, a1), (c0, c1) = u, v, (min(U), max(U)), (min(V), max(V))
        if a1 - a0 < c1 - c0:
            along, across, (a0, a1), (c0, c1) = v, u, (c0, c1), (a0, a1)
        k = max(3, int((a1 - a0) / 13))
        for j in range(k):
            s = a0 + (a1 - a0) * (j + .5) / k
            p, q = along * s + across * (c0 + 1), along * s + across * (c1 - 1)
            bar(m, p, q, .45, H - .45, H, 'metal', '#5d646b')
            bays = 1 if lod else 10
            for i in range(bays + 1):
                x = p + (q - p) * (i / bays)
                bar(m, x - across * .15, x + across * .15, .3, top, H - .45, 'metal', '#5d646b')

    pieces = []
    if bowl:
        c = np.mean(bowl, axis=0)
    # plant on the concourse roof, clear of the bowl
    free = P.buffer(-4, join_style=2)
    if bowl:
        free = free.difference(Polygon(bowl).buffer(3))
    for g in range(3):
        rr = S.rect_in(free, ang, 8, 4, 1.0)
        if not rr or rr[1].area < 15:
            break
        x, y = rr[1].centroid.coords[0]
        pieces.append(['rtu_large', round(x, 2), round(y, 2), round(eave + .05, 2), ang, 1.0, 1.0])
        free = free.difference(rr[1].buffer(10))

    D = dict(scheme=8, masses=masses, wall=('concrete', concrete), roof=('roof_membrane', '#6d7277'),
                foundation=('concrete', '#77736c'), door='entry_glass', door_at=.5, back_door='dock_door',
                canopy='entry_canopy', stoop='steps_wide_4', porch={}, pieces=pieces, shell=shell, downspouts=False,
                extras=[dict(kit='dock_door', edge='back', near=.2), dict(kit='dock_door', edge='back', near=.35),
                        dict(kit='service_door', edge='side', near=.3), dict(kit='service_door', edge='side', near=.7),
                        dict(kit='ladder_cage', edge='back', near=.8)])
    return Ld.finish(b, D, 'modern')
