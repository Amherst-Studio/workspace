"""
South Silver Lane, Sunderland.
MEASURED 2024 parallel ridges with a height change near the middle.
FOUND https://www.openstreetmap.org/way/216296977 and Esri World Imagery
confirm the orientation and yard. INFERRED small home and low addition.
MADE UP siding, trim, entrances and sash layout.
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
        for patch in getattr(roof, "geoms", [roof]):
            top = [(x, y, height((x, y)[axis])) for x, y in list(orient(patch).exterior.coords)[:-1]]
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
NAME = 'cloud_street_boxes_01_ma_112133_909959'
IDS = ['ma-112133_909959']
TRIM = '#e8ddc1'


def cottage(i,f,L,h,lod):
    if i==1:
        if not lod:
            for dx in (2.48,3.96):
                f.tube((dx,0,2.27),(dx,-.86,2.67),.046,n=6,slot="wood",color=TRIM)
            q(f,2.83,3.61,.33,.79,-.16,"#455f6f","wood")
            for z in (1.31,1.71):
                q(f,2.88,3.56,z,z+.038,-.18,TRIM,"wood")
            q(f,3.2,3.24,.95,2.02,-.17,TRIM,"wood")
        grille(f,2.02,4.34,.78,.46,lod)
        return [window(1.39,1.16),entry(f,3.22,lod,'#314853'),window(5.22,1.16)]
    if i==2:
        if L<2:
            return [window(L/2,.82,.92,1.14)]
        return [window(x,1.24,.89,1.33,(1,2)) for x in bays(L,3)]
    if i==4:
        return [entry(f,1.72,lod,'#47615d',False)]
    if L<2:
        return []
    if h<2.42:
        return [window(x,1.37,.72,1.13,(1,0)) for x in bays(L,3)]
    if i==7:
        return [window(1.62),window(4.45)]
    if i==6:
        grille(f,1.04,1.2,.63,.56,lod)
        return [window(3.42,1.15,.94,1.11)]
    return [window(x,1.05,.91,1.32,(1,2)) for x in bays(L,max(1,round(L/3)))]


def draw(m,b,lod,pieces):
    r=uv(b['ring'],draw.angle)
    # Compact cluster of high returns on the lower roof.
    m.box(3.04,3.58,-1.04,-.17,3.46,5.11,"brick","#865340")
    m.box(2.98,3.64,-1.10,-.11,5.11,5.22,"stone","#9e9887")
    shingles='roof_asphalt','#58554b'
    wing(m,lod,r,(-12,-7,-.12,5),1,
         [(-5,3.91),(-1.67,6.06),(4,2.43)],shingles,
         ('clapboard','#a74f3b'),cottage)
    wing(m,lod,r,(-.12,-7,12,5),1,
         [(-7,2.18),(-1.73,4.35),(4,2.08)],('roof_asphalt','#605f54'),
         ('wall_shingle','#95775b'),cottage)


draw.angle = -38.5
build = turned(draw)
