"""Fearing Street telecom building.

MEASURED: rectangular deck, parapet and rooftop mechanical housings.
FOUND: utility use in the town record; same footprint and mechanical roof
in MassGIS 2025 imagery, with paved access from the north and east.
INVENTED: wall colours, access door details and ventilation grilles.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, flat_roof, lamp, louvre, turned, uv, wall

NAME = 'cloud_survey_16_toa_10319'
IDS = ['toa-10319']
ANGLE = 20.24
DECK = 9.83
PARAPET = 10.10
BLOCK = '#ada69a'
FOOT = '#8e897e'
TRIM = '#666664'


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    for side, a in enumerate(ring):
        b = ring[(side + 1) % len(ring)]

        def facade(f, length):
            access = {0: (length * .75, -1.02), 2: (length * .76, .10),
                      3: (length * .13, .38)}.get(side)
            openings = []
            if access:
                x, ground = access
                openings = [W(x, 1.12, ground, ground + 2.12, door=True,
                              frame='#7f807b', leaf='#696b66', glass='#565952',
                              depth=.18, head=None, sill=False)]
            wall(f, length, -1.38, PARAPET, BLOCK, openings, lod, 'block')
            if lod:
                return
            if access:
                x, ground = access
                bx(f, x - .71, x + .71, 0, .62, ground - .25, ground, FOOT,
                   'concrete', 'b')
                lamp(f, x + .82, ground + 2.37)
            if side in (1, 3):
                for x in (length * .37, length * .60):
                    louvre(f, x, 1.7, 3.0, 4.13)
            if side == 2:
                louvre(f, length * .28, 2.25, 1.10, 2.35)
            bx(f, 0, length, 0, .045, 7.08, 7.23, FOOT, 'concrete', 'b')

        face(mesh, a, b, facade)

    flat_roof(mesh, ring, DECK, PARAPET, '#bfbdb7', lod, TRIM)
    # The aerial shows an open screen around the northern mechanical deck.
    screen = (
        (-8.5, 8.7, 9.65, 10.35),
        (-8.95, -8.30, -.25, 9.65),
        (7.80, 8.50, .25, 9.65),
        (-8.95, -1.9, -.55, -.25),
        (1.60, 8.50, -.40, .25),
    )
    for x0, x1, y0, y1 in screen:
        mesh.box(x0, x1, y0, y1, DECK, 10.80, 'metal_panel', '#a1a09a', 'd')
    equipment = (
        (-6.1, -2.0, -7.65, -2.65, 11.25),
        (-.25, 3.75, -12.33, -4.55, 12.37),
        (5.65, 9.65, -12.23, -4.65, 12.32),
        (4.0, 8.8, 4.8, 7.3, 10.91),
    )
    for x0, x1, y0, y1, top in equipment:
        mesh.box(x0, x1, y0, y1, DECK, top, 'metal_panel', '#969994', 'd')
        if not lod:
            mesh.box(x0 + .18, x1 - .18, y0 - .035, y0, top - .65, top - .20,
                     'metal', '#646863', 'b')


draw.angle = ANGLE
build = turned(draw)
