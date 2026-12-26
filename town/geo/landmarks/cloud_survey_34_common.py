"""Three-pavilion Presidential Apartments blocks with measured gable profiles."""
import math

from shapely import orient_polygons
from shapely.geometry import Polygon

from old_campus_common import Mesh, W, bays, bx, face, q, uv, wall

from cloud_survey_39_common import shell

BRICK = '#9a6e5d'
BASE = '#a49c8e'
TRIM = '#c9c7ba'
SHINGLES = '#73736c'


def elevation(mesh, length, heights, floors, entrance, lod):
    """Fill one exterior wall up to its roof, with recessed openings."""
    low, high = heights
    eave = min(heights)
    openings = []
    if length > 4.0:
        centers = bays(length, max(2, round(length / 3.8)), .32)
        entry = length * .5
        for level in range(floors):
            bottom = .78 + 2.62 * level
            for x in centers:
                if not level and entrance and abs(x - entry) < 1.45:
                    continue
                if eave > bottom + 1.28:
                    openings.append(W(x, 1.30, bottom, bottom + 1.26,
                                      frame=TRIM, bars=(1, 1), depth=.18))
        if entrance:
            openings.append(W(entry, 1.48, .10, 2.20, door=True,
                              frame=TRIM, depth=.27))
    wall(mesh, length, -.87, eave, BRICK, openings, lod)
    if abs(low - high) > .002:
        peak = (0, 0, low) if low > high else (length, 0, high)
        mesh.poly([(0, 0, eave), (length, 0, eave), peak], 'brick', BRICK)
    if length > 4.0 and abs(low - high) < .07:
        eave_drop = .35 * .43
        mesh.poly([(0, -.35, low - eave_drop), (length, -.35, high - eave_drop),
                   (length, 0, high), (0, 0, low)], 'roof_asphalt', SHINGLES)
        bx(mesh, 0, length, .31, .35, eave - eave_drop - .13, eave - eave_drop,
           TRIM, 'wood', '')
    if not lod:
        mesh.poly([(0, -.024, low - .13), (length, -.024, high - .13),
                   (length, -.024, high), (0, -.024, low)], 'wood', TRIM)
        if entrance and length > 4.0:
            bx(mesh, entry - 1.08, entry + 1.08, 0, .56, -.13, .10, BASE, 'concrete')
            a, b = entry - 1.06, entry + 1.06
            mesh.poly([(a, -.60, 2.40), (b, -.60, 2.40),
                       (b, 0, 2.56), (a, 0, 2.56)], 'roof_asphalt', SHINGLES)
            bx(mesh, a, b, .56, .60, 2.30, 2.40, TRIM, 'wood', '')
            bx(mesh, entry - 1.0, entry - .88, .02, .13, 1.72, 1.94, '#474442', 'metal')
            q(mesh, entry - .98, entry - .90, 1.75, 1.89, .135, '#d8c08e', 'lit_glass')


def apartment(record, lod, mesh, angle, joints, profiles):
    """Clip the roof planes at the measured diagonal party walls."""
    footprint = orient_polygons(Polygon(uv(record['ring'], angle)))
    x0, y0, x1, y1 = footprint.bounds
    south, north = y0 - 2, y1 + 2

    def extend(joint, y):
        (x, z), (u, v) = joint
        return x + (y - z) * (u - x) / (v - z)

    dividers = [((x0 - 2, south), (x0 - 2, north))]
    dividers.extend(((extend(joint, south), south), (extend(joint, north), north))
                    for joint in joints)
    dividers.append(((x1 + 2, south), (x1 + 2, north)))
    cells = []
    for (a, b), (c, d), (ridge, peak, pitch) in zip(dividers, dividers[1:], profiles):
        cells.append((Polygon((a, c, d, b)),
                      [(0, pitch, peak - pitch * ridge), (0, -pitch, peak + pitch * ridge)]))

    def facade(model, p, end, h0, h1, level):
        street = end[0] - p[0] > 6 and abs(p[1] - end[1]) < .25
        floors = 3 if min(h0, h1) > 7.7 else 2
        face(model, p, end, lambda f, length: elevation(f, length, (h0, h1),
                                                        floors, street, level))

    model = Mesh()
    shell(model, footprint, cells, facade, SHINGLES, BRICK, lod, exact_walls=True)
    mesh.add(model, yaw=math.radians(angle))
