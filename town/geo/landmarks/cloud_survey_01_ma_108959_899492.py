"""Food market on Russell Street. See the research note for exterior evidence."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_common import W, bx, mass, square, tile, turned, uv

NAME = 'cloud_survey_01_ma_108959_899492'
IDS = ['ma-108959_899492']
WALL = '#b9b2a2'
FRAME = '#494d4a'


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], 8.8))
    zones = tile(ring, [
        ('storefront', (-20, 4.25, -20, -3.9), 4.17, dict(top=.07)),
        ('east wing', (4.25, 20, -20, 20), 5.67, dict(top=.07)),
    ], ('main store', 5.38, dict(top=.08)))

    def look(zone, neighbour, length, side, a, b, low):
        openings = []
        if neighbour is None and side == 'S' and length > 3:
            for fraction in (.18, .49, .79) if length > 8 else (.5,):
                width = min(2.35, length*.24)
                glazed_door = zone['name'] == 'storefront' and fraction == .49
                openings.append(W(length*fraction, width, .04 if glazed_door else .62,
                                  2.20 if glazed_door else 2.47, bars=(1, 0),
                                  frame=FRAME, glass='#39454a', head=None,
                                  depth=.22, door=glazed_door,
                                  leaf='#585b55'))
        elif neighbour is None and side == 'N' and length > 5:
            openings.append(W(length*.68, 1.05, -.04, 2.1, door=True,
                              frame=FRAME, leaf='#7f827b', head=None))

        def detail(f, span):
            if neighbour is None and side == 'S' and span > 3:
                bx(f, .05, span-.05, 0, .37, 2.82, 3.08, '#626358', 'metal_panel')
                if not lod:
                    bx(f, span*.44, span*.56, .035, .14, 3.28, 3.44,
                       '#73766c', 'metal_panel')

        return dict(color=WALL if side == 'S' else '#a29d90', slot='block',
                    ops=openings, extra=detail)

    mass(mesh, zones, lod, -.47, look, deckcol='#d4d2c9', cope='#b9b9af',
         copeslot='metal_panel')


draw.angle = 8.8
build = turned(draw)
