"""Comins Road residence. LOOKS UNPROVEN.

MEASURED: elongated paired ridges, shallow west shed, and cross-gable.
FOUND: gray roof and southwest drive in the MassGIS orthophoto.
INFERRED: horizontal siding, service bay and the door and window layout.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, q, turned, wall

NAME = 'cloud_survey_22_ma_113576_907246'
IDS = ['ma-113576_907246']
ANGLE = 16.51
SIDING = '#c9b39a'
TRIM = '#eee6d7'
ROOF = '#626469'

def finish(mesh, a, b, za, zb, lod):
    def facade(frame, length):
        h = min(za, zb) - .04
        entry = a[1] > 10 and b[1] > 10 and length > 3.5
        garage = entry and min(a[0], b[0]) < -5
        cuts = []
        if garage:
            cuts.append(W(length * .53, min(3.0, length - .55), -.01, 2.22,
                          depth=.16, frame=TRIM, glass='#a7a398', head=None, sill=False))
        elif entry and a[0] > 2:
            cuts.append(W(length * .55, .98, .05, 2.15, door=True,
                          depth=.2, leaf='#627067', frame=TRIM, head=None, sill=False))
        elif length > 3.3:
            for x in ([length * .5] if length < 7 else [length * .25, length * .73]):
                cuts.append(W(x, .96, .93, 2.37, bars=(0, 1), depth=.13,
                              frame=TRIM, head=None, sill=False))
        wall(frame, length, -.56, h, SIDING, cuts, lod, 'clapboard')
        frame.poly([(0, 0, h), (length, 0, h),
                    (length, 0, zb), (0, 0, za)], 'clapboard', SIDING)
        if lod:
            return
        for opening in cuts:
            left, right, low, high = (opening[k] for k in ('x0', 'x1', 'z0', 'z1'))
            for x in (left - .065, right):
                bx(frame, x, x + .065, 0, .038, low, high, TRIM, 'wood', 'bdu')
            bx(frame, left - .065, right + .065, 0, .04, high, high + .068,
               TRIM, 'wood', 'bd')
            if not opening.get('door') and not garage:
                bx(frame, left - .065, right + .065, 0, .048, low - .06, low,
                   TRIM, 'wood', 'bu')
        if garage and cuts:
            opening = cuts[0]
            for z in (.35, .74, 1.13, 1.52, 1.91):
                q(frame, opening['x0'] + .06, opening['x1'] - .06,
                  z, z + .028, -.10, '#8b8a83', 'metal_panel')
        elif entry and a[0] > 2:
            x = length * .55
            bx(frame, x - .67, x + .67, 0, .38, -.22, .055,
               '#a4a198', 'concrete', 'b')
            bx(frame, x + .70, x + .86, 0, .16, 1.77, 2.02,
               '#6c6960', 'metal', 'b')
            cover = [(x - .78, -.71, 2.49), (x + .78, -.71, 2.49),
                     (x + .78, 0, 2.79), (x - .78, 0, 2.79)]
            frame.poly(cover, 'roof_asphalt', ROOF)
            frame.poly([(u, v, z - .10) for u, v, z in reversed(cover)],
                       'wood', TRIM)
            bx(frame, x - .78, x + .78, .70, .74, 2.37, 2.50,
               TRIM, 'wood', 'b')
    face(mesh, a, b, facade)


def rectangles(mesh, lod, limits, split, direction, left, right, overhang):
    """Two roof planes and their closed walls, with eaves outside the walls."""
    west, east, north, south = limits
    ow, oe, on, osouth = overhang
    if direction == 'v':
        roofs = [
            ([(west-ow,north-on),(split,north-on),(split,south+osouth),(west-ow,south+osouth)], left, 1),
            ([(split,north-on),(east+oe,north-on),(east+oe,south+osouth),(split,south+osouth)], right, 3),
        ]
        edges = [(west,north),(split,north),(east,north),(east,south),
                 (split,south),(west,south)]
    else:
        roofs = [
            ([(west-ow,north-on),(east+oe,north-on),(east+oe,split),(west-ow,split)], left, 2),
            ([(west-ow,split),(east+oe,split),(east+oe,south+osouth),(west-ow,south+osouth)], right, 0),
        ]
        edges = [(west,north),(east,north),(east,split),(east,south),
                 (west,south),(west,split)]

    for ring, top, join in roofs:
        mesh.poly([(*p, top(*p)) for p in ring], 'roof_asphalt', ROOF)
        if lod:
            continue
        mesh.poly([(*p, top(*p) - .12) for p in reversed(ring)], 'wood', TRIM)
        for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
            flush = any(abs(a[dim] - value) < .001 and abs(b[dim] - value) < .001
                        for dim, value in ((0, west), (0, east), (1, north), (1, south)))
            if i != join and not flush:
                mesh.poly([(*a,top(*a)-.12),(*b,top(*b)-.12),
                           (*b,top(*b)),(*a,top(*a))], 'wood', TRIM)
    for a, b in zip(edges, edges[1:] + edges[:1]):
        dim = 0 if direction == 'v' else 1
        top = left if (a[dim] + b[dim]) / 2 < split else right
        finish(mesh, a, b, top(*a), top(*b), lod)


def draw(mesh, record, lod, pieces):
    rectangles(mesh,lod,(-4.33,8.02,-13.29,-8.05),.81,'v',
               lambda u,v:.558*u+6.07, lambda u,v:-.552*u+6.9691,
               (.34,.34,.34,0))
    rectangles(mesh,lod,(-4.33,8.02,-8.05,11.22),.40,'v',
               lambda u,v:.525*u+6.56, lambda u,v:-.552*u+6.9908,
               (.34,.34,0,.34))
    # Low shed between the main hall and the end of the west wing.
    rectangles(mesh,lod,(-7.47,-4.29,-5.31,2.25),-2.1,'u',
               lambda u,v:.35*u+6.10, lambda u,v:.35*u+6.10,
               (.34,0,.34,0))
    rectangles(mesh,lod,(-10.81,-4.29,2.22,11.22),2.85,'u',
               lambda u,v:.60*v+4.03, lambda u,v:-.36*v+6.766,
               (.34,0,.34,.34))


draw.angle = ANGLE
build = turned(draw)
