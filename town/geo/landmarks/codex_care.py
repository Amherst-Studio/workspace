"""Nursing home, Hadley.

MEASURED  1995 record ring. Scan decks near 4.0 and 7.55 m, split at v=-26.1,
low end projection, service shed and two stages of the hexagonal lobby.
FOUND  White roofs, east loop and west service yard in MassGIS 2025
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Edge 56 covers the approach. The lobby glazing sits behind it.
FOUND  CareScout exterior photo shows red brick, white coping and balustrade,
round columns, divided lobby window and room air conditioners.
MADE UP  Unseen walls, room counts, flashing and plant details.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv, wall)

NAME = 'codex_care'
IDS = ['ma-113290_901759']

BRICK = '#8d5243'
CAP = '#e4e3df'
ROOF = '#d1d0c7'
SASH = '#e3e1de'
GREEN = '#42615a'


# Near-only joinery shared by the Hadley models. Distances are measured
# outward from the wall, so negative offsets sit inside the reveal.
def door_set(f, a, b, z, h, finish, mode='swing', depth=.21):
    d = -depth
    cap = min(z+2.1, h)
    steel = '#bbc1bd'
    rubber = '#292f30'
    count = 2 if b-a > 1.6 else 1
    width = (b-a-.12)/count
    bx(f, a, b, d-.04, .085, z, z+.025, steel, 'metal')
    for x in (a, b-.06):
        bx(f, x, x+.06, d-.035, d+.115, z+.025, h, finish, 'metal_panel')
    bx(f, a+.06, b-.06, d, d+.115, cap-.07, cap, finish, 'metal_panel')
    if mode == 'slide':
        bx(f, a-.04, b+.04, d+.06, .055, cap-.09, cap+.08, finish, 'metal_panel')
        bx(f, a, b, .055, .07, cap-.08, cap-.058, rubber, 'metal')
    for k in range(count):
        l = a+.065+k*width
        r = l+width-.01
        base = z+.03
        top = cap-.077
        for x in (l, r-.075):
            bx(f, x, x+.075, d-.01, d+.068, base, top, finish, 'metal_panel')
        kick = .74 if mode == 'service' else .19
        for lo, hi in [(base, base+kick), (top-.105, top)]:
            bx(f, l+.075, r-.075, d, d+.065, lo, hi, finish, 'metal_panel')
        bx(f, l+.08, r-.08, d+.065, d+.073, base+.015, base+.135, steel, 'metal')
        if mode == 'slide':
            q(f, l+.08, r-.08, z+.97, z+1.013, d+.03, '#dedfd9', 'paint')
            continue
        # Offset pull with two returns, kick plate and surface closer.
        x = l+.039 if k else r-.039
        for level in (z+.87, z+1.29):
            bx(f, x-.021, x+.021, d+.068, d+.17, level-.02, level+.02, steel, 'metal')
        f.tube((x, -d-.17, z+.825), (x, -d-.17, z+1.335), .019, n=8,
               slot='metal', color=steel)
        x = r-.24 if k else l+.24
        bx(f, x-.13, x+.13, d+.065, d+.127, top-.09, top-.019, steel, 'metal')
        bx(f, x-.015, x+.015, d+.106, d+.126, top-.019, top+.04, rubber, 'metal')
        if mode != 'service':
            bx(f, l+.075, r-.075, d+.005, d+.053, z+.91, z+.988, finish, 'metal_panel')


def street_wall(f, length, bottom, top, color, ops, lod, slot='brick',
                mode='swing', compact=False):
    if lod:
        wall(f, length, bottom, top, color, ops, lod, slot)
        return
    cuts = []
    for o in ops:
        a, b, z, h = (o[k] for k in ('x0', 'x1', 'z0', 'z1'))
        if z >= 4 or h > 4.2:
            cuts.append(o)
            continue
        if o.get('door'):
            finish = o['leaf']
            cuts.append(dict(o, door=False, depth=.26, frame=finish, bars=(0, 0),
                             glass=o.get('glass', '#52666c'), head=None, sill=False))
            door_set(f, a, b, z, h, finish, mode if b-a > 1.6 else 'service')
            continue
        cuts.append(o)
        d = -o.get('depth', .22)
        frame = o.get('frame', '#d8d4c8')
        nv, nh = o.get('bars', (1, 2))
        for j in range(1, nv+1):
            x = a+(b-a)*j/(nv+1)
            bx(f, x-.028, x+.028, d+.03, d+.102, z+.09, h-.09, frame, 'metal_panel', 'bdu')
        if compact:
            continue
        for x in (a, b-.09):
            bx(f, x, x+.09, d+.03, d+.125, z, min(h, 4), frame, 'metal_panel', 'bdu')
        for lo in ((z, h-.1) if h <= 4 else (z,)):
            bx(f, a+.09, b-.09, d+.038, d+.12, lo, lo+.1, frame, 'metal_panel', 'blr')
        for j in range(1, nh+1):
            t = z+(h-z)*j/(nh+1)
            bx(f, a+.09, b-.09, d+.04, d+.114, t-.03, t+.03, frame, 'metal_panel', 'blr')
        if not o.get('sill', True) and z > .35:
            bx(f, a-.025, b+.025, 0, .087, z-.055, z, frame, 'metal_panel')
    wall(f, length, bottom, top, color, cuts, lod, slot)


def landing(f, c, half, run, z=.12):
    """Scored concrete apron, tapered approach and ribbed inset mat."""
    bx(f, c-half, c+half, 0, run, -.32, z, '#b1ada4', 'concrete', 'bd')
    f.extrude([(-run, -.2), (-run, z), (-run-1.6, -.01), (-run-1.6, -.2)],
              c-half, c+half, 'concrete', '#aaa79f')
    mat = min(1.22, half-.16)
    bx(f, c-mat, c+mat, .11, 1.01, z, z+.012, '#343738', 'metal', 'd')
    for j in range(15):
        u = .14+j*.058
        bx(f, c-mat+.02, c+mat-.02, u, u+.02, z+.012, z+.017,
           '#626562', 'metal', 'dlr')
    for x in (c-mat-.08, c+mat+.08):
        bx(f, x, x+.014, .01, run, z, z+.003, '#6e6b65', 'concrete', 'dlr')


def draw(m, b, lod, pieces):
    r = uv(b['ring'], draw.angle)
    west = (-9.8, -26.1)
    east = (6, -26.1)
    # Divide the footprint at the roof steps. Indices below refer to the
    # original perimeter even where a roof has an internal closing edge.
    def block(points, edges, deck, bottom=-1.2):
        for j, edge in enumerate(edges):
            if edge is None:
                continue

            def panel(f, length):
                openings = []
                if edge == 54:
                    c = length/2
                    openings = [W(c, 2.12, .12, 2.22, door=True, leaf=SASH, glass='#879596'),
                                W(c, 2.12, 2.32, 4.09, bars=(1, 0), head=None, sill=False)]
                    for sign in (-1, 1):
                        openings.append(W(c+sign*2.37, 2.42, .15, 4.09, bars=(1, 1),
                                          frame=SASH, head=None, sill=False, glass='#849391'))
                elif edge in (53, 59):
                    c = length*.53
                    openings = [W(c, 3.2, .89, 2.51, bars=(4, 0), head=None, frame=SASH)]
                    if not lod:
                        for j in range(10):
                            a, b = (j-5)*.31, (j-4)*.31
                            f.poly([(c+a, -.05, 2.51), (c+b, -.05, 2.51),
                                    (c+b, -.05, 3.11-.23*b*b), (c+a, -.05, 3.11-.23*a*a)],
                                   'paint', '#c6c2b7')
                elif edge in (15, 16, 17, 48, 49, 50):
                    if length > 4:
                        openings.append(W(length/2, 1.3, .12, 2.22, door=True, leaf=GREEN))
                elif edge == 100:  # clerestory of the stair over the link
                    openings = [W(x, 1.3, 5, 6.5, bars=(1, 1), head=None)
                                for x in bays(length, 4)]
                elif length > 2.8 and (edge != 101 or deck > 7):
                    entry = edge in (4, 14, 24, 31, 40, 54, 68, 75)
                    count = max(1, round(length / (3.3 if edge in (60,) else 3.63)))
                    if entry and count % 2 == 0:
                        count += 1
                    for k, x in enumerate(bays(length, count)):
                        for level in range(int(edge == 101), 2 if deck > 7 else 1):
                            if entry and k == count//2 and not level:
                                openings.append(W(x, 2 if edge == 54 else 1.1, .12, 2.22,
                                                  door=True, leaf=GREEN, depth=.32))
                            else:
                                foyer = edge in (60,)
                                w = min(length/count-.65, 2.45 if foyer else 2.13)
                                sill = (.42 if foyer else 1.00) + 3.52*level
                                openings.append(W(x, w, sill, 3.15 if foyer else sill+1.47,
                                                  bars=(2, 0), frame=SASH,
                                                  glass=('#364a51', '#415359')[k % 2], head=None))
                color = shade(BRICK, (.97, 1, 1.02)[edge % 3])
                street_wall(f, length, 4 if edge == 100 or (edge == 101 and deck == 4.76) else bottom, deck+.18, color,
                            openings, lod, compact=edge not in (53, 54, 59, 60))
                if lod:
                    return
                if edge == 54:
                    landing(f, c, 3.6, 2.1)
                    for side in (-1, 1):
                        x = c+side*1.14
                        bx(f, x-.07, x+.07, 0, .13, .12, 3.97, SASH, 'paint')
                        # Low assist rails leave a clear centre for the drop-off.
                        x = c+side*1.69
                        for depth in (.4, 1.86):
                            f.tube((x, -depth, .16), (x, -depth, 1), .031, n=8, caps=False,
                                   slot='metal', color=CAP)
                            bx(f, x-.072, x+.072, depth-.072, depth+.072, .12, .16, CAP, 'paint')
                        f.tube((x, -.16, 1), (x, -2.08, 1), .036, n=8, slot='metal', color=CAP)
                if deck > 3 and edge != 54:
                    bx(f, 0, length, 0, .075, deck-.66, deck-.05, CAP, 'paint', 'blr')
                for o in openings:
                    if not o.get('door') and edge not in (53, 54, 59, 60, 100):
                        c = (o['x0']+o['x1'])/2
                        z = o['z0']-.71
                        bx(f, c-.52, c+.52, 0, .22, z, z+.46, '#d3cac0', 'metal_panel')
                        for j in range(4):
                            q(f, c-.45, c+.45, z+.09*j+.06, z+.09*j+.083, .23, '#958d86', 'metal')
                if deck > 7 and edge != 100:
                    bx(f, 0, length, 0, .06, 3.36, 3.54, CAP, 'concrete', 'blr')
                if edge in (13, 18, 19, 51, 63):
                    downpipe(f, .22, deck-.28)
                if edge in (15, 17, 48):
                    louvre(f, .85, 1, .75, 1.63)
                for o in openings:
                    if o.get('door') and edge != 54:
                        x = (o['x0']+o['x1'])/2
                        bx(f, x-1.16, x+1.16, 0, 1.35, -.45, .12, '#a6a299', 'concrete')
                        lamp(f, x, 2.57)
                        if edge not in (54, 15, 16, 17):
                            bx(f, x-1.34, x+1.34, 0, 1.52, 2.98, 3.16, GREEN, 'metal_panel')
            face(m, points[j], points[(j+1) % len(points)], panel)
        flat_roof(m, points, deck, deck+.18, ROOF, lod, CAP)

    # West shed and the east stair sit below their respective parapets.
    lower = r[:16] + [(-33.2, -7.1)] + r[18:21] + [west, east] + r[47:53] + r[61:]
    block(lower, [*range(15), 101, 17, 18, 19, 20, None, 46, *range(47, 52),
                  None, *range(61, 76)], 4.04)
    upper = [west] + r[21:40] + r[42:47] + [east]
    block(upper, [20, *range(21, 39), 101, *range(42, 47), 100], 7.56)
    block(r[39:43], [39, 40, 41, None], 3.82)
    block([r[15], r[16], r[17], (-33.2, -7.1)], [15, 16, 17, None], 2.5)
    block(r[52:55] + r[59:62], [52, 53, 54, 59, 60, 101], 4.76)
    lantern = [(25.4+5.25*math.sin(t*math.pi/3), 3.7-5.25*math.cos(t*math.pi/3))
               for t in range(6)]
    for a, c in zip(lantern, lantern[1:]+lantern[:1]):
        def lights(f, length):
            wall(f, length, 4.73, 6.38, GREEN,
                 [W(length/2, length-.42, 5.03, 6.04, bars=(4, 0), head=None,
                    sill=False, frame=SASH)], lod, 'metal_panel')
        face(m, a, c, lights)
    flat_roof(m, lantern, 6.26, 6.38, ROOF, lod, CAP)
    m.box(33.26, 38.8, -.08, 7.42, 4.13, 4.79, 'paint', CAP)
    for y in (.26, 7.09):
        for x in (33.68, 38.42):
            m.tube((x, y, -.35), (x, y, 4.13), .205, n=12, color=CAP)
            if not lod:
                for z in (.02, 3.95):
                    m.box(x-.26, x+.26, y-.26, y+.26, z, z+.15, 'paint', CAP)
    # Wrap the coping and open railing around the lobby and drop-off.
    outline = [r[52], r[53], r[54], (33.6, 0), (38.7, 0), (38.7, 7.36),
               (33.4, 7.36), r[59], r[60], r[61]]
    def rail(f, length):
        for z in (4.91, 5.72):
            bx(f, 0, length, -.06, .06, z, z+.11, CAP, 'paint', 'lr')
        count = math.ceil(length/2.65)
        for x in range(count):
            t = length*x/count
            bx(f, t-.1, t+.1, -.1, .1, 4.74, 5.96, CAP, 'paint', 'd')
            if not lod:
                for j in range(1, 10):
                    u = t+length*j/(10*count)
                    bx(f, u-.022, u+.022, -.03, .03, 5.02, 5.72, CAP, 'paint', 'du')
    for a, c in zip(outline, outline[1:]):
        face(m, a, c, rail)
    # Equipment centres in the plan frame, including the raised duct elbow.
    for x, y, w, d, h in [
            (-30, -.8, 2.3, 2.25, 1), (-26.5, 4.5, 1, 2, 1.22),
            (-24, -.8, 1.1, 3.5, 1), (-18.2, -11.8, 2.6, 2.3, .9),
            (-10.5, 3.2, 2, 1.5, .96), (-5.5, -9.8, 2.8, 2.5, 1),
            (-5.5, 41.5, 2.8, 2, 1.23), (-5.2, -18, 1.45, 2, .88),
            (-1.8, 49.8, 1.65, 1.4, .85), (2.8, -16.5, 1.6, 2, .88),
            (29.2, 51, 1.6, 2, .94), (30.8, 39.5, 1.35, 1.9, .92),
            (-4.8, -38.5, 3.5, 4.6, 1.12), (-1.2, -49, 3.2, 3.2, 1.5),
            (-3, -52.2, 1.85, 1.55, .9), (0, -52.2, 1.2, 1.45, .85),
            (25.8, -48.2, 1.5, 1.6, .95)]:
        plant(m, x, y, 7.56 if y < -26 else 4.04, w, d, h, lod)
    m.box(-1.7, -.6, -47.5, -41.3, 7.54, 8.96, 'metal_panel', '#aeaead', 'd')
    m.box(-.6, 4, -42.4, -41.3, 7.54, 8.94, 'metal_panel', '#aeaaa6', 'ld')
    if not lod:
        m.tube((-20.8, 12.5, 4), (-20.8, 12.5, 6.65), .33, slot='metal', color='#817d76')


draw.angle = -4.5
build = turned(draw)
