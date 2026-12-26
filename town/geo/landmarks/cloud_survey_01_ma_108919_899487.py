"""Scan-fitted roadside restaurant footprint. Ground-level appearance unproven."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import O, bx, shell, square, turned, uv, zones

NAME = 'cloud_survey_01_ma_108919_899487'
IDS = ['ma-108919_899487']
BROWN = dict(top=0, cope=('#a28b71', .04, 0), roofc='#8e735c', roofslot='roof_asphalt')
DARK = dict(BROWN, roofc='#564f46')


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], 12.67))
    west_ridge = -6.48
    east_ridge = 8.72
    west_peak, east_peak = 6.49, 5.93
    west_west = lambda u, v: west_peak+.60*(u-west_ridge)
    west_east = lambda u, v: west_peak-.60*(u-west_ridge)
    east_west = lambda u, v: east_peak+.53*(u-east_ridge)
    east_east = lambda u, v: east_peak-.60*(u-east_ridge)

    planes = []
    for name, y0, y1, z0, z1 in (
        ('street cross slope', -6.55, -1.46, 3.06, 5.85),
        ('rear cross slope', -1.46, 2.25, 5.85, 3.25),
    ):
        slope = (z1-z0)/(y1-y0)
        cross = lambda u, v, y0=y0, z0=z0, slope=slope: z0+slope*(v-y0)
        west_valley = lambda z: west_ridge+(z-west_peak)/.60
        middle_valley = lambda z: west_ridge-(z-west_peak)/.60
        east_valley = lambda z: east_ridge+(z-east_peak)/.53
        planes.extend([
            (name+' west', [(-20, y0), (west_valley(z0), y0),
                            (west_valley(z1), y1), (-20, y1)], cross, BROWN),
            (name+' center', [(middle_valley(z0), y0), (east_valley(z0), y0),
                              (east_valley(z1), y1), (middle_valley(z1), y1)], cross, BROWN),
        ])
    planes.extend([
        ('west gable west', (-20, west_ridge, -20, 20), west_west, BROWN),
        ('west gable east', (west_ridge, -.54, -20, 20), west_east, BROWN),
        ('east wing outer', (east_ridge, 20, -20, 20), east_east, DARK),
        ('east wing inner', (3.30, east_ridge, -20, 20), east_west, BROWN),
    ])
    roofs = zones(ring, planes, ('center connector', 3.28, BROWN))

    def look(zone, neighbour, length, side, a, b, low):
        openings = []
        if neighbour is None and length > 3.0:
            if side == 'S':
                if zone['name'] == 'east wing inner':
                    openings = [O(length*.52, 1.10, .02, 2.14, 'door')]
                else:
                    openings = [O(length*.5, min(2.5, length*.55), .72, 2.12, 'win', nv=2)]
            elif side == 'W' and length > 7:
                openings = [O(length*f, 1.62, .78, 2.11, 'win', nv=1) for f in (.28, .68)]
            elif side == 'N' and length > 5:
                openings = [O(length*.64, 1.02, -.02, 2.1, 'door')]
        return dict(layers=[(.40, '#8d7f6b', 'block'), (100, '#bdab91', 'wood')],
                    ops=openings)

    shell(mesh, roofs, lod, -.56, look)
    # An inside corner board closes the small return between the two roof cuts.
    u, v = ring[2]
    mesh.box(u-.05, u+.045, v-.054, v+.043, -.54, 3.08,
             'clapboard', '#aa9e8e')


draw.angle = 12.67
build = turned(draw)
