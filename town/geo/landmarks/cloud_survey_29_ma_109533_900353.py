"""Connected West Street residential wings. LOOKS UNPROVEN.

MEASURED: 2025 aerial and scan distinguish the tall crosswise roof, its
lower south extension, two links and the road-facing east gable.
FOUND: the historic-age residential group still stands.
INFERRED: drive-side entries, wood siding and double-hung windows.
MADE UP: wall palette, precise openings, stairs and trim.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'engine')]
from old_campus_common import W, bx, face, q, turned, uv, wall
from roofs import _Wing, _emit, _rect_poly

NAME = 'cloud_survey_29_ma_109533_900353'
IDS = ['ma-109533_900353']
ANGLE = 3.7
EAVE = 2.45
WEST = '#b7b39a'
EAST = '#aa9281'
TRIM = '#e1dcd1'
FRAME = '#6e6254'
GLASS = '#485752'
LIGHT_METAL = '#b4b9b6'
DARK_SHINGLE = '#88867d'

# Each pair comprises two measured planar slopes in building coordinates.
WEST_MAIN = ((.803, 0, 18.624), (-1.078, 0, -.484))
WEST_LOWER = ((.730, 0, 14.889), (-.899, 0, -1.291))
LINK = ((0, .172, 5.261), (0, -.257, 6.245))
LOW_LINK = ((0, .659, 5.118), (0, -.441, 4.468))
EAST_MAIN = ((0, .661, 6.730), (0, -.621, 5.668))
WINGS = (
    ((-15.83, -4.22, -4.56, 7.52), WEST_MAIN),
    ((-14.69, -4.20, -10.13, -4.36), WEST_LOWER),
    ((-5.30, 6.77, -.48, 6.82), LINK),
    # Shallow shed over the narrow return between the taller wing and link.
    ((-4.52, -2.17, -1.84, .17), ((0, .21, 3.77),)),
    ((6.59, 13.20, -3.40, 4.42), LOW_LINK),
    ((12.87, 17.59, -4.51, 3.44), EAST_MAIN),
    ((17.43, 22.24, -4.51, 5.02), EAST_MAIN),
)


def upper_sash(f, x, lod):
    q(f, x-.36, x+.36, 3.62, 4.85, .02, GLASS, 'glass')
    if lod:
        return
    for u in (x-.40, x+.40):
        bx(f, u-.043, u+.043, .012, .080, 3.59, 4.90, TRIM, 'wood', 'b')
    for z in (3.59, 4.22, 4.89):
        bx(f, x-.36, x+.36, .012, .080, z-.029, z+.03, TRIM, 'wood', 'b')


def elevation(mesh, a, b, side, lod):
    tone = EAST if (a[0]+b[0])/2 > 8 else WEST

    def features(f, length):
        openings = []
        if side in (3, 9, 13):
            center = length*.49
            openings.append(W(center, .96, .22, 2.32, frame=TRIM,
                              glass=GLASS, depth=.22, head=None,
                              sill=False, door=True))
            if length > 6.0:
                openings.append(W(length*.20, .90, 1.03, 2.39, frame=TRIM,
                                  glass=GLASS, bars=(0, 1), head=None, depth=.14))
        elif length > 2.70:
            count = max(1, round(length/4.01))
            for i in range(count):
                openings.append(W(length*(i+.5)/count, 1.04, .99, 2.40,
                                  frame=TRIM, glass=GLASS,
                                  bars=(0, 1), depth=.15, head=None))
        wall(f, length, -.64, EAVE, tone, openings, lod, 'clapboard')
        if side in (0, 23):
            count = max(1, round(length/3.9))
            for i in range(count):
                upper_sash(f, length*(i+.5)/count, lod)
        if lod:
            return
        if side in (3, 9, 13):
            bx(f, center-.79, center+.79, 0, .77, -.04, .07, '#a69a85', 'concrete', 'b')
            bx(f, center-.68, center+.68, 0, .53, .07, .22, '#a69a85', 'concrete', 'b')
            bx(f, center-.83, center+.83, 0, .59, 2.48, 2.61, TRIM, 'wood', 'b')
            for x in (center-.64, center+.64):
                bx(f, x-.035, x+.035, .26, .54, 2.29, 2.51, TRIM, 'wood', 'b')
        if length > 2.3:
            bx(f, .14, .235, .014, .079, .12, EAVE-.015, TRIM, 'wood', 'b')
    face(mesh, a, b, features)


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    wings = [_Wing(_rect_poly(bounds, (.32,)*4), planes)
             for bounds, planes in WINGS]
    _emit(mesh, wings, ring, dict(z=EAVE), dict(
        to=lambda u, v, z: (u, v, z), slot='roof_seam', color=LIGHT_METAL,
        wslot='clapboard', wcol=WEST, trim=TRIM, lod=lod))
    # The east house has a darker roof and a different siding finish.
    for i, (indices, slot, color, smooth) in enumerate(mesh.f):
        u = sum(mesh.v[j][0] for j in indices)/len(indices)
        if u > 8 and slot == 'roof_seam':
            mesh.f[i] = indices, 'roof_asphalt', DARK_SHINGLE, smooth
        if u > 8 and slot == 'clapboard':
            mesh.f[i] = indices, slot, EAST, smooth
    for side, a in enumerate(ring):
        elevation(mesh, a, ring[(side+1) % len(ring)], side, lod)


draw.angle = ANGLE
build = turned(draw)
