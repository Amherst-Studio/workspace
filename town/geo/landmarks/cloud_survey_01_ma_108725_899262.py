"""Survey of the two office wings. Ground-level appearance is unproven."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import O, bx, shell, square, turned, uv, zones

NAME = 'cloud_survey_01_ma_108725_899262'
IDS = ['ma-108725_899262']
ROOF = dict(top=0, cope=('#aea99d', .04, 0), roofc='#615d54', roofslot='roof_asphalt')


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], 5.55))
    roofs = zones(ring, [
        ('north end east', [(-.82, 24.6), (6.3, 24.6), (6.3, 19.6), (-.08, 20.2)],
         lambda u, v: 8.54-.365*(v-19.6), ROOF),
        ('north transverse south', [(-11, 10.4), (-4.7, 10.4), (-1.8, 13.55), (-11, 13.55)],
         lambda u, v: 8.73+.33*(v-13.55), ROOF),
        ('north transverse north', [(-11, 13.55), (-1.8, 13.55), (-5.4, 17.7), (-11, 17.7)],
         lambda u, v: 8.73-.34*(v-13.55), ROOF),
        ('north west pitch', (-12, -1.25, 6, 30),
         lambda u, v: 8.88+.341*(u+1.25), ROOF),
        ('north east pitch', (-1.25, 10, 6, 30),
         lambda u, v: 8.78-.133*(u+1.25), ROOF),
        ('west lobby upper', (-7.1, -3.2, -10.4, -5.8), 6.75, ROOF),
        ('west lobby', (-10, -3.32, -19, 4), lambda u, v: 4.15+.24*(u+5.9), ROOF),
        ('passage', (-12, 12, .88, 6), 4.16, ROOF),
        ('southeast eave', (7.25, 10, -30, -15.8), lambda u, v: 4.81-.42*(u-7.25), ROOF),
        ('south west pitch', (-10, 1.77, -30, .88), lambda u, v: 8.56+.411*(u-1.77), ROOF),
        ('south east pitch', (1.77, 10, -30, .88), lambda u, v: 8.56-.411*(u-1.77), ROOF),
    ], ('recessed connector', 4.18, ROOF))

    def look(zone, neighbour, length, side, a, b, low):
        openings = []
        approach = side == 'W' and zone['name'] in ('west lobby', 'west lobby upper', 'north west pitch')
        if neighbour is None and length > 4:
            if approach:
                openings.append(O(length*.48, 1.11, .04, 2.18, 'door'))
            elif length > 5:
                for x in (.29, .70):
                    openings.append(O(length*x, 1.11, .84, 2.22, 'win', nv=1))
            if 'pitch' in zone['name'] and length > 5:
                for x in (.30, .69):
                    openings.append(O(length*x, .89, 3.87, 5.04, 'win', nv=1))

        def detail(f, span):
            if neighbour is None and approach and span > 4:
                x = span*.48
                bx(f, x-.78, x+.78, 0, .83, -.29, .015, '#a09b8f', 'concrete')
                bx(f, x-.83, x+.83, 0, .47, 2.41, 2.57, '#9f9a8c', 'metal_panel')

        return dict(layers=[(.40, '#a29b8c', 'concrete'), (100, '#b7af9f', 'wood')],
                    ops=openings, extra=detail)

    shell(mesh, roofs, lod, -.63, look)


draw.angle = 5.55
build = turned(draw)
