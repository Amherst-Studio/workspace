"""
South Street barn.
MEASURED 2024 long offset ridge in the field-side frame.
FOUND https://www.openstreetmap.org/way/213423430 barn, light metal roof
in Esri World Imagery. INFERRED ventilated crop storage.
MADE UP board rhythm, doors, loft vents, siding and hardware.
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
        top = [(x, y, height((x, y)[axis])) for x, y in list(orient(roof).exterior.coords)[:-1]]
        bottom = [(x, y, z - .16) for x, y, z in top]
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


def wing(m, lod, r, bounds, axis, profile, finish, siding, details):
    footprint = Polygon(r).intersection(box(*bounds))
    section(m, lod, r, list(footprint.exterior.coords)[:-1], axis,
            profile, finish, siding, details)
NAME = 'cloud_street_boxes_01_ma_109662_901791'
IDS = ['ma-109662_901791']


def sliding(f, x, w, height, lod, paint):
    q(f, x-w/2, x+w/2, .04, height, .008, paint, 'board_batten')
    if not lod:
        for a in (x-w/2+.08, x, x+w/2-.08):
            q(f, a-.062, a+.062, .05, height, .025, TRIM, 'wood')
        for z in (.1, height-.14):
            q(f, x-w/2, x+w/2, z, z+.12, .04, TRIM, 'wood')
        for side in (-1, 1):
            a = x + side*.21
            b = x + side*(w/2-.19)
            f.poly([(a,-.03,.28),(b,-.03,height-.36),(b,-.03,height-.21),
                    (a,-.03,.43)][::side], 'wood', TRIM)
            q(f, a-.045, a+.045, 1, 1.32, .045, '#242728', 'metal')
        q(f, x-w*.57, x+w*.57, height+.02, height+.13, .02, '#353633', 'metal')
TRIM = '#a59173'


def barn(i, f, L, h, lod):
    if i in (1,3):
        sliding(f, L/2, 4.48, 4.12, lod, '#614331')
        grille(f, L/2, 5.5, 1.22, .88, lod)
        if i==1:
            if not lod:
                q(f,.78,1.66,.34,1.32,-.19,"#385048","wood")
                for z in (1.55,1.82):
                    q(f,.88,1.56,z,z+.038,-.18,TRIM,"wood")
                q(f,1.19,1.24,1.32,2.03,-.17,TRIM,"wood")
                for z in (.53,3.41):
                    for dx in (-2.18,1.6):
                        q(f,L/2+dx,L/2+dx+.58,z,z+.084,.055,"#313132","metal")
            return [entry(f, 1.22, lod, '#384f49',False)]
        return [window(1.35,1.1,1.78,.88), window(L-1.35,1.1,1.78,.88)]
    # Tobacco shed vent boards alternate with fixed bays.
    for j,x in enumerate(bays(L,22,.45)):
        if i==2 and j in (9,10,11):
            continue
        q(f,x-.57,x+.57,.18,h-.22,.008,'#684a38' if j%3 else '#795a42','board_batten')
        if lod:
            continue
        for dx in (-.54,.54):
            q(f,x+dx-.024,x+dx+.024,.22,h-.26,.022,'#352f27','wood')
        for z in (.48,2.31,h-.58):
            q(f,x-.52,x+.52,z,z+.095,.032,'#967559','wood')
            q(f,x-.48,x-.23,z+.015,z+.065,.048,'#302e26','metal')
    if i==2:
        sliding(f, L*.478, 4.2, 3.95, lod, '#533b30')
    return []


def draw(m, b, lod, pieces):
    r = uv(b['ring'],draw.angle)
    section(m,lod,r,r,1,[(-6,4.96),(-.51,8.07),(6,4.01)],
            ('roof_seam','#c9ccc5'),('board_batten','#825d44'),barn,.43)
    m.box(-21.2,21.2,-.64,-.38,8.01,8.14,'metal','#acafa9')


draw.angle = -5.35
build = turned(draw)
