"""
Kenwood Terrace, Hatfield.
MEASURED 2024 five ridge sections about two axes.
FOUND https://www.openstreetmap.org/way/213426446 apartments, Esri aerial
shows parking court and contrasting roof materials.
INFERRED single-storey walk-up units. MADE UP doors, lights, vents and windows.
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


NAME = 'cloud_street_boxes_01_ma_106784_905545'
IDS = ['ma-106784_905545']
from mesh import Mesh

TRIM = '#ede4cd'


def units(i, f, L, h, lod):
    ops = []
    if i in (8,9,11):
        count = max(1,round(L/5.8))
        for j,x in enumerate(bays(L,count)):
            side = 1 if j%2 else -1
            door = x+side*1.28
            ops.append(entry(f,door,lod,('#753928','#224e50','#435444')[j%3],False))
            if not lod:
                bx(f,door-.59,door+.59,-.16,.81,-.16,.07,"#a29d90","concrete")
                for dx in (-.42,.42):
                    q(f,door+dx-.028,door+dx+.028,.36,.79,-.155,"#907556","metal")
            ops.append(window(x-side*.87,1.86,.73,1.31,(2,1)))
            if not lod:
                grille(f,x-side*.87,.3,1.56,.2,lod)
                for dx in (-1.07,1.07):
                    q(f,x-side*.87+dx-.105,x-side*.87+dx+.105,.74,2.04,.016,'#394e44','wood')
    elif i in (7,12):
        ops = [window(L*.26,1.62),window(L*.74,1.62)]
        grille(f,L/2,3.45,1.1,.55,lod)
    elif L>3:
        for j,x in enumerate(bays(L,max(1,round(L/3.3)))):
            if j%3==1:
                ops.append(window(x,.79,1.35,.64,(0,1)))
            else:
                ops.append(window(x,1.25,.88,1.19))
    return ops


def draw(m, b, lod, pieces):
    for angle, ids, axis, runs in [
        (-3.5,[6,7,8,9],0,[
            (-36,-22.4,[(-19,2.53),(-12.83,5.29),(-6,2.36)],'#444844'),
            (-22.4,-10.2,[(-19,2.56),(-13.13,5.52),(-6,2.02)],'#775d49'),
            (-10.2,22,[(-19,2.53),(-10.68,4.15),(-6,1.89)],'#414541')]),
        (20.5,[9,10,11,12,0,1,2,3,4,5,6],1,[
            (-10,17.45,[(14,1.43),(19.5,4.12),(30,2.41)],'#42433d'),
            (17.45,29,[(14,2.88),(19.8,5.34),(27,2.34)],'#806550')])]:
        r = uv(b['ring'],angle)
        plan = Polygon([r[i] for i in ids])
        unit = Mesh()
        for lo,hi,profile,col in runs:
            cut = box(-40,lo,40,hi) if axis==0 else box(lo,-40,hi,40)
            part = plan.intersection(cut)
            section(unit,lod,r,list(part.exterior.coords)[:-1],axis,profile,
                    ('roof_asphalt',col),('clapboard','#bfaa80' if axis else '#c2b28c'),units)
        m.add(unit,yaw=math.radians(angle))


draw.angle = 0
build = turned(draw)
