"""Raised deck and two exterior service enclosures at Amherst Wastewater.

MEASURED: deck z=1.78 m, tall north roof z=5.76 m, and the short
west shed roof and access steps, all above the supplied ground datum.
FOUND: spring 2025 MassGIS aerial confirms the concrete deck, light
north roof and the location between three circular tanks. The Town of
Amherst Wastewater page's 1979 photograph shows the deck-side entry
recesses, light concrete, metal rails and approach stair at this location.
INFERRED: the current door leaves and concealed elevations.
"""
import math
import os
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import bx, face, q, turned, uv

NAME = 'cloud_survey_05_toa_10569'
IDS = ['toa-10569']
ANGLE = math.degrees(.287)
DECK = '#c4c1af'
CONCRETE = '#d4d2c9'
CAP = '#dedcd0'
MEMBRANE = '#dedfd8'
DOOR = '#535953'
RAIL = '#a7aaa4'


def rails(f, length, z0):
    for z in (z0+.46, z0+.95):
        f.tube((.20, .11, z), (length-.20, .11, z), .024, n=6, slot='metal_panel', color=RAIL)
    count = math.ceil(length/2.15)
    for j in range(count+1):
        x = .20+(length-.40)*j/count
        f.tube((x, .11, z0), (x, .11, z0+.95), .026, n=6, slot='metal_panel', color=RAIL)


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    area = orient(Polygon(ring).intersection(box(-6.015,-16,6.09,16))).simplify(.12)
    ring = list(area.exterior.coords)[:-1]
    m.poly([(x, y, 1.78) for x, y in list(area.exterior.coords)[:-1]], 'concrete', DECK)
    for i, (a, c) in enumerate(zip(ring, ring[1:]+ring[:1])):
        def edge(f, length):
            q(f, 0, length, -.70, 1.78, 0, CONCRETE, 'concrete')
            if lod:
                return
            if length > 4 and abs(a[0]-c[0]) > 2:
                rails(f, length, 1.78)
            elif length > 4:
                cuts = sorted((abs(-5.34-a[1]), abs(-3.29-a[1])))
                for x0, x1 in ((0., cuts[0]), (cuts[1], length)):
                    if x1-x0 > .5:
                        face(f, (x0,0), (x1,0), lambda part, L: rails(part, L, 1.78))
            q(f, 0, length, 1.63, 1.77, .018, CAP, 'concrete')
        face(m, a, c, edge)

    # North equipment room. Its south wall opens onto the raised deck.
    u0, u1, v0, v1 = -2.82, 5.87, 4.78, 15.72
    m.box(u0, u1, v0, v1, 1.78, 5.69, 'concrete', CONCRETE, 'fdu')
    m.box(u0-.08, u1+.06, v0-.08, v1+.05, 5.69, 5.81, 'concrete', CAP, 'du')
    m.poly([(u0-.08,v0-.08,5.81),(u1+.06,v0-.08,5.81),
            (u1+.06,v1+.05,5.81),(u0-.08,v1+.05,5.81)], 'roof_membrane', MEMBRANE)

    def entrance(f, length):
        if lod:
            q(f, 0, length, 1.78, 5.69, 0, CONCRETE, 'concrete')
            q(f, 1.15, 6.80, 1.82, 4.55, .025, DOOR, 'metal_panel')
            return
        # Two separate inset bays beneath a continuous concrete lintel.
        for x0, x1 in ((0, .78), (2.39, 2.73), (7.65, length)):
            bx(f, x0, x1, -.25, 0, 1.78, 5.69, CONCRETE, 'concrete',
               'bdu' + ('l' if x0 == 0 else 'r' if x1 == length else ''))
        for x0, x1 in ((.78, 2.39), (2.73, 7.65)):
            bx(f, x0, x1, -.25, 0, 4.34, 4.62, CONCRETE, 'concrete', 'lrb')
            bx(f, x0, x1, -.25, 0, 5.27, 5.69, CONCRETE, 'concrete', 'lrbu')
            q(f, x0, x1, 1.78, 4.34, -.245, DOOR, 'metal_panel')
            q(f, x0, x1, 4.62, 5.27, -.245, '#575c56', 'metal_panel')
        for j in range(1, 13):
            z = 1.8+j*.18
            q(f, 2.76, 7.62, z, z+.021, -.239, RAIL, 'metal_panel')
        bx(f, 2.14, 2.24, -.242, -.175, 2.75, 2.80, RAIL, 'metal')
    face(m, (u0, v0), (u1, v0), entrance)

    # The shorter west enclosure has a single sloping roof behind the deck.
    a, c, y0, y1 = -5.96, -1.92, -12.78, -7.14
    high, low = 5.70, 3.68
    m.poly([(a,y0,high),(c,y0,low),(c,y1,low),(a,y1,high)], 'roof_membrane', '#d7d6cc')
    for ps in (
        [(a,y0,1.78),(c,y0,1.78),(c,y0,low),(a,y0,high)],
        [(c,y0,1.78),(c,y1,1.78),(c,y1,low),(c,y0,low)],
        [(c,y1,1.78),(a,y1,1.78),(a,y1,high),(c,y1,low)],
        [(a,y1,1.78),(a,y0,1.78),(a,y0,high),(a,y1,high)],
    ):
        m.poly(ps, 'concrete', CONCRETE)
    m.box(c, c+.025, -11.1, -10.02, 1.79, 3.57, 'metal_panel', DOOR, 'bd')
    if lod:
        return

    # Keep stairs and rail feet within the two surveyed side projections.
    for a, outward in ((6.095, 1), (-6.02, -1)):
        for j in range(10):
            x0 = a+outward*.182*j
            x1 = x0+outward*.182
            m.box(x0, x1, -5.34, -3.29, -.20, 1.76-.178*j, 'concrete', DECK, 'dl' if outward > 0 else 'dr')
        for y in (-5.31, -3.32):
            m.tube((a, y, 2.73), (a+outward*1.74, y, 1.10), .033, n=6, slot='metal_panel', color=RAIL)
            for j in (1, 5, 9):
                x, z = a+outward*.181*j, 1.76-.178*j
                m.tube((x,y,z), (x,y,z+.95), .028, n=6, slot='metal_panel', color=RAIL)
    for x, y in ((3.6,-12.6),(-3.2,3.2)):
        m.box(x-.35,x+.35,y-.35,y+.35,1.79,1.86,'metal_panel',CAP,'d')
    m.box(-1.6,-.7,11.42,12.1,5.82,5.98,'metal_panel',CAP,'d')


draw.angle = ANGLE
build = turned(draw)
