"""
Tri State Truck N Trailer.
MEASURED 2024 asymmetric main roof and higher cross gable.
FOUND https://www.openstreetmap.org/way/213426502 and
https://www.tristatetruckntrailer.com/ identify the business.
INFERRED customer side from forecourt. MADE UP storefront and signs.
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
NAME = 'cloud_street_boxes_01_ma_106763_905431'
IDS = ['ma-106763_905431']
from letters import signband

TRIM = '#e5e1d5'
BLUE = '#264457'


def showroom(i, f, L, h, lod):
    if i==5 and L>10:
        ops = [entry(f,6.22,lod,BLUE,False)]
        for x in (2.83,9.57,13.89):
            ops.append(window(x,3.88,.52,1.68,(2,1)))
        ops.append(W(6.25,10,2.33,2.99,depth=.26,sill=False,head=None,bars=(0,0)))
        signband(f,'TRI STATE TRUCK N TRAILER',1.35,11.15,.21,2.36,2.96,
                 color='#fff3da',band=BLUE,lod=lod)
        if not lod:
            for a in (1.0,7.74,12.05):
                q(f,a,a+3.61,1.95,2.06,-.095,"#9d462c","paint")
            q(f,5.92,6.49,1.47,1.74,-.18,"#b6aa8a","metal")
            q(f,5.97,6.44,1.51,1.70,-.16,BLUE,"paint")
        return ops
    if i in (4,5):
        x = L/2
        w = 4 if i==4 else 3.3
        if not lod:
            for j in range(1,7):
                q(f,x-w/2+.09,x+w/2-.09,j*.435,j*.435+.03,-.16,BLUE,'metal')
            for dx in (-.82,0,.82):
                q(f,x+dx-.31,x+dx+.31,1.48,1.68,-.14,'#283a40','glass')
        ops = [W(x,w,.08,2.96,glass='#a19d90',depth=.24,head=None,sill=False,bars=(0,0))]
        if i==4:
            ops += [entry(f,1.62,lod,'#93482f'),window(L-1.68)]
        return ops
    if i==1:
        grille(f,3,1.3,1.18,.79,lod)
        return [entry(f,7,lod,BLUE), window(11,1.7,1.34,.82)]
    if i==0:
        return [window(x,1.64,1.25,1.16) for x in bays(L,4,1)]
    if L>3:
        grille(f,L/2,1.78,1.24,.71,lod)
    return []


def draw(m,b,lod,pieces):
    r = uv(b['ring'],draw.angle)
    wing(m,lod,r,(-11,-6.15,8,14),0,
         [(-11,2.84),(2.03,4.54),(7,2.96)],('roof_asphalt','#494740'),
         ('block','#bbae93'),showroom)
    wing(m,lod,r,(-11,-15,8,-6.15),1,
         [(-15,3.04),(-9.86,5.44),(-5,3.13)],('roof_seam','#848980'),
         ('metal_panel','#a8a99e'),showroom)


draw.angle = -20
build = turned(draw)
