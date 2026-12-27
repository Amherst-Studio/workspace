"""South utility-yard building. Exterior evidence is in its research note."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_common import W, bx, mass, q, square, tile, turned, uv

NAME = 'cloud_survey_01_ma_108926_899202'
IDS = ['ma-108926_899202']
PANEL = '#a7aaa4'
DOOR = '#777c77'


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], 3.39))
    zones = tile(ring, [('hall', (-30, 30, -30, 2.86), 10.21, dict(top=.1))],
                 ('low wing', 4.52, dict(top=.07)))

    def look(zone, neighbour, length, side, a, b, low):
        openings = []
        if neighbour is None:
            if side in ('N', 'S') and length > 7:
                openings.append(W(length*.23, 1.03, -.02, 2.1, door=True,
                                  leaf=DOOR, frame='#949890', head=None))

        def detail(f, span):
            if neighbour is not None:
                return
            if side == 'E' and zone['name'] == 'hall' and span > 8:
                left, right = span*.52-2.05, span*.52+2.05
                q(f, left, right, -.05, 4.28, .035, DOOR, 'metal_panel')
                for x in (left, right):
                    bx(f, x-.06, x+.06, 0, .12, -.05, 4.39, '#969a92', 'metal_panel')
                bx(f, left+.06, right-.06, 0, .12, 4.28, 4.39, '#969a92', 'metal_panel')
                if not lod:
                    for row in range(1, 10):
                        q(f, left+.06, right-.06, row*.42, row*.42+.018,
                          .042, '#646963', 'metal_panel')
                for x in (span*.52-2.5, span*.52+2.5):
                    bx(f, x-.08, x+.08, .15, .31, -.02, .9, '#9c833d', 'metal_panel')
            if not lod and zone['name'] == 'hall' and side == 'S' and span > 10:
                for fraction in (.48, .69, .83):
                    x = span*fraction
                    bx(f, x-.37, x+.37, .018, .13, 5.32, 5.91, '#767c76', 'metal_panel')

        return dict(color=PANEL if zone['name'] == 'hall' else '#989d95',
                    slot='metal_panel', ops=openings, extra=detail)

    mass(mesh, zones, lod, -.52, look, deckcol='#b9bab2', cope='#a7a9a1',
         copeslot='metal_panel')


draw.angle = 3.39
build = turned(draw)
