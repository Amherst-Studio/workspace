"""
Depot Road cross wing.
MEASURED 2024 broken pitches on main roof and perpendicular return.
FOUND Esri World Imagery and https://www.openstreetmap.org/way/213424196
locate the road bend, long main block and short northern projection.
INFERRED house with enclosed porch. MADE UP elevations and details.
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
NAME = 'cloud_street_boxes_01_ma_108831_906972'
IDS = ['ma-108831_906972']
TRIM = '#f1e2c6'
SIDING = 'clapboard', '#627d75'


def sash(i, f, L, h, lod):
    if i==0:
        return [entry(f,2.13,lod,'#903e2f',False),window(4.34,1.46),window(6.54,1.46)]
    if i==2:
        return [entry(f,L/2,lod,'#573226')] + [
            window(x,1.15,.81,1.56,(1,3)) for x in (1.72,4.57,L-4.57,L-1.72)]
    if i==4:
        return [entry(f,L/2,lod,'#6d4734'),window(.78,.83),window(L-.78,.83)]
    if L<2:
        return []
    n=max(1,round(L/3))
    ops=[window(x,1.08,.87,1.42,(1,2)) for x in bays(L,n)]
    if h>5.5:
        ops += [window(x,1.06,3.78,1.31) for x in bays(L,n)]
    if i in (1,3) and L>8:
        # Upper pair in the main gable.
        for x in ((3.5,6.25) if i==3 else (4.5,7.25)):
            q(f,x-.6,x+.6,4.26,5.79,.01,TRIM,'wood')
            for dx in (-.46,.035):
                for z in (4.38,5.06):
                    q(f,x+dx,x+dx+.43,z,z+.61,.024,'#293b43','glass')
        grille(f,4.89,6.77,.74,.43,lod)
    return ops


def draw(m,b,lod,pieces):
    r=uv(b['ring'],draw.angle)
    # Two valleys converge below the return ridge.
    plan=Polygon(r)
    fork=Polygon([(-8,2.13),(-6.23,.46),(-2.82,-2.79),(.42,.39),(2.15,2.19),(2.95,2.31),r[5],(3.24,5.6),(-8,5.6)])
    main=plan.intersection(box(-10,-10,10,5.6)).difference(fork)
    section(m,lod,r,list(main.exterior.coords)[:-1],1,
            [(-10,2.08),(-7.22,6.94),(-3.67,9.04),(.29,6.74),(2.27,3.48),(4,3.18)],
            ('roof_asphalt','#454846'),SIDING,sash)
    section(m,lod,r,list(plan.intersection(fork).exterior.coords)[:-1],0,
            [(-9,2.18),(-6.23,6.45),(-2.82,8.53),(.42,6.57),(2.15,3.61),(4,3.27)],
            ('roof_seam','#878981'),SIDING,sash)
    for x in (-4.64,-1.86):
        m.box(x-.54,x+.54,5.58,5.64,4.79,6.23,"wood",TRIM)
        for dx in (-.22,.22):
            for z in (4.9,5.55):
                m.box(x+dx-.19,x+dx+.19,5.63,5.66,z,z+.56,"glass","#32434a")
    wing(m,lod,r,(-9,5.6,4,11),0,[(-9,3.31),(-3.25,4.38),(4,2.79)],
         ('roof_seam','#c5bfae'),('clapboard','#718981'),sash)


draw.angle = 10.7
build = turned(draw)
