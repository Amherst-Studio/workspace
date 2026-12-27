"""
Hatfield connected farmstead.
MEASURED 2024 stepped ridge sequence and transverse broad barn.
FOUND https://www.openstreetmap.org/way/213423659 and Esri World Imagery
confirm a long street ell leading to a broad roof with a pale western addition.
INFERRED farmhouse, connector, barn. MADE UP elevations and finishes.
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
NAME = 'cloud_street_boxes_01_ma_109443_906882'
IDS = ['ma-109443_906882']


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
TRIM = '#e2d7bd'


def farm(i, f, L, h, lod):
    if i in (7, 8, 10, 11) and L > 7:
        sliding(f, L*.48, min(4.5,L*.45), 3.18, lod, '#683b31')
        if L > 13:
            return [entry(f, 1.7, lod, '#435548'), window(L-2,1.36,1.34,1.02)]
    if i == 6:
        return [window(x,1.3,1.42,.95) for x in bays(L,3)]
    if L>3:
        grille(f,L/2,1.9,1,.7,lod)
    return []


def house(i, f, L, h, lod):
    if i == 0:
        return [entry(f, 4.9, lod, '#6f3933'), window(1.8), window(7.4),window(9.7)]
    if L<2:
        return []
    if i==3:
        return [window(2),entry(f,L/2,lod,'#465848',False),window(L-2)]
    ops = [window(x,1.04,.81,1.35,(1,3)) for x in bays(L,max(1,round(L/3)))]
    if h>5.4:
        ops += [window(x,1.04,3.95,1.32) for x in bays(L,max(1,round(L/3)))]
    if h>7.8:
        grille(f,L/2,6.4,.82,.57,lod)
    return ops


def draw(m, b, lod, pieces):
    r = uv(b['ring'], draw.angle)
    red = 'board_batten', '#87483b'
    cream = 'clapboard', '#d7c6a2'
    tin = 'roof_seam', '#b6b7ad'
    slate = 'roof_asphalt', '#56554e'
    wing(m,lod,r,(-30,-35,-5,-9.3),1,
         [(-32,3.63),(-20,5.12),(-8,3.62)],tin,red,farm)
    wing(m,lod,r,(-5,-35,25,-9.3),1,
         [(-32,3.2),(-27,4.65),(-18.95,10.37),(-10.6,4.82),(-8,4.22)],
         ('roof_seam','#827f72'),red,farm)
    wing(m,lod,r,(0,-9.3,25,7.65),0,
         [(3,2.2),(11.43,7.53),(20,1.92)],tin,cream,house)
    wing(m,lod,r,(0,7.65,25,15.75),0,
         [(3,1.6),(12,9.78),(20,2.55)],slate,cream,house)
    wing(m,lod,r,(0,15.75,19,26.15),0,
         [(9,6.57),(14,11.62),(20,5.62)],slate,cream,house)
    wing(m,lod,r,(19,15.75,24,26.15),0,
         [(18,5.1),(23,3.23)],slate,cream,house)
    # Attic lights above the lower entry roof, on the street gable.
    for x in (12.5,15.7):
        m.box(x-.57,x+.57,26.14,26.19,5.36,6.89,"wood",TRIM)
        for dx in (-.23,.23):
            for z in (5.46,6.14):
                m.box(x+dx-.20,x+dx+.20,26.18,26.21,z,z+.62,"glass","#344448")
    m.box(13.28,13.96,18.3,19.04,10.52,12.29,"brick","#804e39")
    m.box(13.19,14.05,18.21,19.13,12.29,12.44,"stone","#aaa18e")
    wing(m,lod,r,(0,26.15,25,32),1,
         [(25,5.16),(31,3.46)],tin,cream,house)


draw.angle = 1.5
build = turned(draw)
