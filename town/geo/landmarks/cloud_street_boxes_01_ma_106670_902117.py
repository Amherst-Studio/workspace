"""
Hatfield distribution halls.
MEASURED 2024 profiles in two local frames, approximately 1 in 12 pitch.
FOUND https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
Light roofs, trailer groups at the gables and west apron, covered link.
INFERRED distribution use. MADE UP cladding, bay spacing, doors and vents.
"""
import math
import os
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import W, bays, bx, face, q, turned, uv, wall


def section(m, lod, ring, footprint, axis, profile, finish, siding, detail, over=.36):
    """Clip pitched planes to this wing and split the gables at the same ridges."""
    part = orient(Polygon(footprint))
    skin = part.buffer(over, join_style=2)
    edges = list(zip(ring, ring[1:] + ring[:1]))

    def height(x):
        for (a, za), (b, zb) in zip(profile, profile[1:]):
            if x <= b:
                break
        return za + (zb - za) * (x - a) / (b - a)

    for (a, _), (b, _) in zip(profile, profile[1:]):
        strip = box(a, -500, b, 500) if axis == 0 else box(-500, a, 500, b)
        roof = skin.intersection(strip)
        if roof.area < .001:
            continue
        if isinstance(finish, list):
            for lo, hi, paint in finish:
                panel = roof.intersection(box(-500,lo,500,hi))
                if panel.area > .001:
                    for piece in getattr(panel, "geoms", [panel]):
                        m.poly([(x,y,height(x)) for x,y in list(orient(piece).exterior.coords)[:-1]], "roof_seam", paint)
        top = [(x, y, height((x, y)[axis])) for x, y in list(orient(roof).exterior.coords)[:-1]]
        bottom = [(x, y, z - .16) for x, y, z in top]
        if not isinstance(finish, list):
            m.poly(top, *finish)
        m.poly(bottom[::-1], 'wood', TRIM)
        for j in range(len(top)):
            if top[j-1][axis] == top[j][axis] and top[j][axis] in (a,b):
                continue
            m.poly([bottom[j-1], bottom[j], top[j], top[j-1]], 'metal', TRIM)

    coords = list(part.exterior.coords)
    for start, end in zip(coords, coords[1:]):
        length = math.dist(start, end)
        if length < .01:
            continue
        def on_edge(p, a, b):
            return abs(math.dist(p, a) + math.dist(p, b) - math.dist(a, b)) < .0001
        i = next((i for i, (u, v) in enumerate(edges)
                  if on_edge(start, u, v) and on_edge(end, u, v)), None)
        a, b = start[axis], end[axis]
        path = [(0, height(a)), (length, height(b))]
        path += [(length*(x-a)/(b-a), z) for x, z in profile if min(a,b) < x < max(a,b)]
        path.sort()
        base = min(z for x, z in path) - .22
        slot, color = siding
        def facade(f, L):
            ops = detail(i, f, L, base, lod) if i is not None else []
            wall(f, L, -1.2, base, color, ops, lod, slot)
            for (x, h), (y, k) in zip(path, path[1:]):
                f.poly([(x,0,base),(y,0,base),(y,0,k-.06),(x,0,h-.06)], slot, color)
        face(m, start, end, facade)


def entry(f, x, lod, color, canopy=True):
    bx(f, x-.76, x+.76, -.02, .58, -.28, .09, '#938e82', 'concrete')
    if canopy:
        bx(f, x-1.08, x+1.08, -.06, 1.04, 2.64, 2.79, color, 'metal', '')
        bx(f, x-1.1, x+1.1, .99, 1.07, 2.58, 2.74, TRIM, 'metal', '')
    if not lod:
        for dx in (-.52, .52):
            bx(f, x+dx-.05, x+dx+.05, -.19, -.02, .1, 2.165, TRIM, 'wood', '')
        bx(f, x-.56, x+.56, -.2, -.01, 2.17, 2.23, TRIM, 'wood', '')
        bx(f, x-.4, x-.12, -.22, -.14, 2.02, 2.10, '#63635b', 'metal')
        bx(f, x-.37, x+.37, -.195, -.18, .16, .32, '#817c70', 'metal')
        bx(f, x-.14, x+.14, -.2, -.015, 2.26, 2.36, '#efe0b4', 'lit_glass', '')
    return W(x, 1.14, .1, 2.24, door=True, depth=.24, leaf=color, frame=TRIM)


def window(x, w=1.1, z=.84, h=1.38, bars=(1,1)):
    return W(x, w, z, z+h, bars=bars, depth=.17, frame=TRIM, head=None)


def grille(f, x, z, w, h, lod):
    q(f, x-w/2, x+w/2, z, z+h, .007, '#353b39', 'metal')
    if not lod:
        for j in range(1, 8):
            t = z+j*h/8
            q(f, x-w/2, x+w/2, t, t+.036, .018, TRIM, 'metal')
NAME = 'cloud_street_boxes_01_ma_106670_902117'
IDS = ['ma-106670_902117']
TRIM = '#deddd1'
PANEL = 'metal_panel', '#b3b1a1'


def yards(i, f, L, h, lod):
    ops = []
    docks = {6:8, 7:4, 9:4, 20:13, 28:6, 29:3}.get(i, 0)
    if docks:
        for x in bays(L if i != 7 else 23, docks, 2):
            ops.append(W(x, 3.25, .12, 3.61, glass='#888b85', bars=(0,0),
                         depth=.3, head=None, sill=False))
            if lod:
                continue
            for dx in (-1.47, 1.47):
                bx(f, x+dx-.14, x+dx+.14, -.25, -.01, .14, 3.28, '#343637','metal','')
                bx(f, x+dx-.17, x+dx+.17, -.17, -.005, .15, .58, '#222423','metal')
            bx(f, x-1.61, x+1.61, -.23, -.01, 3.29, 3.59, '#313538','metal','')
            for j in range(1, 8):
                q(f, x-1.31, x+1.31, .2+j*.39, .23+j*.39, -.24, '#4b5051','metal')
            for dx in (-.68, 0, .68):
                q(f, x+dx-.23, x+dx+.23, 1.84, 2.06, -.22, '#293a40','glass')
    if i in (0, 7, 9, 20, 21, 23, 28, 33, 34):
        x = L-1.22 if i != 21 else 16
        ops.append(entry(f, x, lod, '#345560'))
        if i in (23, 33, 0):
            ops.extend(window(x-3-j*3, 2.3, 1, 1.42, (2,0)) for j in range(3))
    if L > 25 and h > 5 and not lod:
        for x in bays(L, round(L/7.5)):
            grille(f, x, h-1.14, 1.5, .68, lod)
    return ops


def draw(m, b, lod, pieces):
    from mesh import Mesh
    west = uv(b['ring'], -20)
    east = uv(b['ring'], 15)
    for angle, r, indices, profile, color in [
        (-20, west, [5,6,7,8,9,10,11,12,13,14,15,16,19,20,21,22,25,26,27],
         [(-103,5.81), (-49.8,10.25), (-10,6.93)], '#e1dfd1'),
        (-20, west, [16,17,18,19], [(-97,4.9),(-86,5.25)], '#babbb0'),
        (-20, west, [22,23,24,25], [(-14,5.55),(-6,5.18)], '#e7e6da'),
        (15, east, [28,29,30,31,32,33,34,0,1,2,3],
         [(49,3.91),(115,9.42),(153,6.25)], '#eeefec')]:
        unit = Mesh()
        finish = ("roof_seam",color)
        if indices[0] == 5:
            finish = [(-200,-62,"#deded7"),(-62,80,"#f2f1ed")]
        elif angle == 15:
            finish = [(-10,44,color),(44,91,"#e3e5e3"),(91,150,color)]
        section(unit, lod, r, [r[i] for i in indices], 0, profile,
                finish, PANEL, yards)
        m.add(unit, yaw=math.radians(angle))
    r = b['ring']
    section(m, lod, r, [r[i] for i in [3,4,5,27,28]], 0,
            [(-4,5.9),(38,4.52)], ('roof_membrane','#cccabe'), PANEL, yards, .18)


draw.angle = 0
build = turned(draw)
