"""House and connected wing. Ground-level appearance is unproven."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import O, bx, height, offset, runs, shell, square, turned, uv, zones

NAME = 'cloud_survey_01_ma_109220_899107'
IDS = ['ma-109220_899107']
WALL = '#b5b9a7'
TRIM = '#e3dfd2'
ROOF = dict(top=0, cope=('#b8b5ad', .05, 0), roofc='#625951', roofslot='roof_asphalt')


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], -4.15))
    roofs = zones(ring, [
        ('house west plane', (-3.0, 4.34, 3.13, 20), lambda u, v: 9.04+.622*(u-4.34), ROOF),
        ('east lean-to', (11.1, 17, 3.13, 20), lambda u, v: 4.57-.47*(u-11.1), ROOF),
        ('house east plane', (4.34, 11.1, 3.13, 20), lambda u, v: 9.04-.661*(u-4.34), ROOF),
        ('south gable west', (-12, -4.55, -25, -11.6), lambda u, v: 6.88+.29*(u+4.55), ROOF),
        ('south gable east', (-4.55, 0, -25, -11.1), lambda u, v: 6.88-.72*(u+4.55), ROOF),
        ('connector west', (-12, -5.6, -12, -3), lambda u, v: 5.54+.61*(u+5.6), ROOF),
        ('connector north-west', (-12, -5.6, -3, 5.4),
         lambda u, v: 5.54+.61*(u+5.6)-.14*(v+3), ROOF),
        ('connector north-east', (-5.6, 0, -3, 5.4),
         lambda u, v: 5.54-.657*(u+5.6)-.14*(v+3), ROOF),
    ], ('connector east', lambda u, v: 5.54-.657*(u+5.6), ROOF))

    def look(zone, neighbour, length, side, a, b, low):
        openings = []
        name = zone['name']
        main = name.startswith('house')
        front = neighbour is None and side == 'S'
        if neighbour is None and length > 3.4:
            if front and (name == 'house east plane' or name == 'south gable east'):
                openings.append(O(length*.53, 1.01, .02, 2.13, 'door'))
            elif main or length > 6.5 or (front and name == 'south gable west'):
                for x in (length*.31, length*.69) if length > 8 else (length*.5,):
                    openings.append(O(x, .86, .91, 2.16, 'win', frame=TRIM, nv=0, zs=(1.54,)))
                    if main and side in 'NS':
                        openings.append(O(x, .73, 3.73, 4.78, 'win', frame=TRIM, nv=0, zs=(4.25,)))

        def detail(f, span):
            if lod or neighbour is not None:
                return
            ceiling = min(height(zone, a), height(zone, b))
            for op in openings:
                x0, x1, z0, z1 = (op[k] for k in ('x0', 'x1', 'z0', 'z1'))
                if z1+.13 >= ceiling:
                    continue
                for x in (x0, x1+.08):
                    bx(f, x-.08, x, 0, .04, z0, z1+.08, TRIM, 'wood')
                bx(f, x0, x1, 0, .04, z1, z1+.08, TRIM, 'wood')
            if front and any(op.get('door') for op in openings):
                x = span*.53
                bx(f, x-.67, x+.67, 0, .64, -.34, .01, '#9b9689', 'stone')
                bx(f, x-.70, x+.70, .64, .98, -.34, -.15, '#8c877b', 'stone')
                bx(f, x-.70, x+.70, 0, .55, 2.29, 2.42, TRIM, 'wood')
                f.poly([(x-.70, -.55, 2.42), (x+.70, -.55, 2.42),
                        (x+.70, 0, 2.58), (x-.70, 0, 2.58)],
                       'roof_asphalt', ROOF['roofc'])
                for x0 in (x-.70, x+.70):
                    p = [(x0, 0, 2.42), (x0, -.55, 2.42), (x0, 0, 2.58)]
                    f.poly(p if x0 < x else p[::-1], 'wood', TRIM)

        tint = WALL if main else '#a29f8e'
        return dict(layers=[(.28, '#8d887b', 'stone'), (100, tint, 'clapboard')],
                    ops=openings, extra=detail)

    shell(mesh, roofs, lod, -.48, look)
    draw_eaves(mesh, ring, roofs)


def draw_eaves(mesh, ring, roofs):
    outer = offset(ring, .35)
    for zone, neighbour, a, b in runs(roofs):
        if neighbour is not None:
            continue
        for i, start in enumerate(ring):
            j = (i+1) % len(ring)
            end = ring[j]
            dx, dy = end[0]-start[0], end[1]-start[1]
            length = math.hypot(dx, dy)
            if not length:
                continue
            if any(abs((p[0]-start[0])*dy-(p[1]-start[1])*dx) > .04*length for p in (a,b)):
                continue
            fractions = [((p[0]-start[0])*dx+(p[1]-start[1])*dy)/length**2 for p in (a,b)]
            if fractions[0] < -.01 or fractions[1] > 1.01 or fractions[1] <= fractions[0]:
                continue
            c, d = [tuple(x+(y-x)*t for x,y in zip(outer[i], outer[j])) for t in fractions]
            za, zb = height(zone, a), height(zone, b)
            zc, zd = height(zone, c), height(zone, d)
            mesh.poly([(*a,za), (*c,zc), (*d,zd), (*b,zb)],
                      'roof_asphalt', ROOF['roofc'])
            mesh.poly([(*c,zc-.12), (*d,zd-.12), (*d,zd), (*c,zc)], 'wood', TRIM)
            mesh.poly([(*b,zb-.06), (*d,zd-.12), (*c,zc-.12), (*a,za-.06)],
                      'wood', TRIM)
            break


draw.angle = -4.15
build = turned(draw)
