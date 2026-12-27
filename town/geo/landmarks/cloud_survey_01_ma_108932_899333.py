"""Measured large utility-yard building. See the research note for facade limits."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import O, bx, rtu, shell, square, turned, uv, zones

NAME = 'cloud_survey_01_ma_108932_899333'
IDS = ['ma-108932_899333']
WHITE = '#dedbd1'
WALL = '#b8b5ab'
LOW = dict(top=0, cope=('#b0ada5', .06, 0), roofc=WHITE)


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], 4.89))
    roofs = zones(ring, [
        ('plant enclosure', (-19.4, -2.8, -34.6, -22.6), 9.16, LOW),
        ('south skirt', (-40, 40, -60, -43.2), 5.9, LOW),
        ('southeast annex', [(15.2, -43.2), (35, -43.2),
                             (35, -33.5), (22.7, -33.5)], 5.9, LOW),
        ('west skirt', (-40, -21.1, -43.2, 2.37), lambda u, v: 7.73+.215*(u+21.1), LOW),
        ('north gap', (-2.7, 8.3, -.8, 10.0), 6.96, LOW),
        ('west shoulder', (-40, -9.9, 9.82, 60), lambda u, v: 6.95+.22*(u+9.9), LOW),
        ('east shoulder', (20.2, 40, 5.5, 60), lambda u, v: 6.94-.248*(u-20.2), LOW),
        ('north hall', (-40, 40, 9.82, 60), 6.96, LOW),
        ('east front', (8.3, 40, 5.5, 9.82), 6.96, LOW),
    ], ('main hall', 7.76, LOW))

    def look(zone, neighbour, length, side, a, b, low):
        outside = neighbour is None
        openings = []
        if outside and side == 'E' and length > 12 and zone['name'] != 'plant enclosure':
            openings = [O(length*.25, 1.05, -.04, 2.1, 'door'),
                        O(length*.63, 3.8, -.05, 3.4, 'dock')]
        elif outside and side == 'S' and length > 12:
            openings = [O(length*.35, 1.03, -.07, 2.08, 'door')]
        elif outside and side in ('W', 'N') and length > 11:
            openings = [O(length*.72, 1.0, -.07, 2.08, 'door')]

        def detail(f, span):
            if lod or not outside or span < 9 or side != 'E':
                return
            x = span*.25
            bx(f, x-.22, x+.22, 0, .2, 2.38, 2.54, '#696b64', 'metal_panel')

        return dict(layers=[(.35, '#85847d', 'concrete'), (100, WALL, 'metal_panel')],
                    ops=openings, extra=detail)

    shell(mesh, roofs, lod, -.56, look, deckcol=WHITE, copeslot='metal_panel')
    for x, y, z, width, depth, height in [
        (-1.0, 21, 6.96, 6.15, 4.2, .6), (11.5, 33.5, 6.96, 2.2, 2.0, .51),
        (-7.0, 33.0, 6.96, 2.1, 1.9, .5), (-4.8, -14.0, 7.76, 1.35, 1.4, .48),
        (13.8, -18.8, 7.76, 1.7, 1.9, .56),
    ]:
        rtu(mesh, x, y, z, width, depth, height, lod)


draw.angle = 4.89
build = turned(draw)
