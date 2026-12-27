"""Ideal Movers, western drive-up row at Mill Valley.

MEASURED: spring 2024 3DEP, two very low metal planes. Ground falls 0.10 m.
FOUND: https://www.rentcafe.com/storage-units/us/ma/hadley/ Mill Valley
gallery, aisle looking north with B on right. Narrow green shutters at left.
INFERRED: module mix from guide returns, white ends from facility palette.
INVENTED: latch and lamp shapes, rear plumbing intervals. See research note.
"""
import math
from mesh import Mesh

NAME = 'cloud_ma_112347_900472'
IDS = ['ma-112347_900472']
GREEN = '#214734'
TRIM = '#e3e5e3'

def shutters(row, length, east, floor, head, lod):
    pitch = length / 49
    widths = [1]*49 if east else [2]*24 + [1]
    start = 0
    for units in widths:
        end = start + pitch*units
        mid = (start+end)/2
        left, right = start+.22, end-.22
        # Wide jamb trim returns to the recessed curtain at both sides.
        row.box(start, left, 0, .19, floor, head, 'metal', TRIM, 'bdu' if start == 0 else 'lbdu')
        row.box(right, end, 0, .19, floor, head, 'metal', TRIM, 'bdu' if end >= length-.001 else 'rbdu')
        start = end
        if lod:
            row.box(left, right, .14, .18, floor, head, 'metal', GREEN, 'lrubd')
            continue
        for x in (left, right):
            row.box(x-.025, x+.025, .079, .175, floor, head, 'metal', '#68746d', 'ud')
        # Horizontal folded sheet with an actual shadow line at each roll.
        step = (head-floor-.09) / 25
        for j in range(25):
            z = floor + .09 + j*step
            profile = [(.15,z), (.131,z+.022), (.131,z+step-.018), (.15,z+step)]
            for a,b in zip(profile,profile[1:]):
                row.poly([(left,*a),(right,*a),(right,*b),(left,*b)], 'metal', GREEN)
        row.box(left, right, .095, .16, floor, floor+.09, 'metal', '#26382f', 'lrdu')
        row.box(mid-.14, mid+.14, .048, .13, floor+.08, floor+.11, 'metal', '#858b85')
        # Galvanized latch and lock hasp on the guide.
        x = right-.16
        row.box(x-.09, right, .094, .14, .75, .845, 'metal', '#91958a')
        row.box(x-.044, x+.044, .052, .103, .77, .819, 'metal', '#444e48')
        row.box(x-.015, x+.015, .036, .079, .735, .80, 'metal', '#b2a26b')


def build(b, lod, m, pieces):
    # Local x goes north along edge 3, y across the row to the west.
    ne, nw, sw, se = b['ring']
    length, width = math.dist(se, ne), math.dist(se, sw)
    floor, head = .10, 2.65
    row = Mesh()
    row.box(0, length, 0, width, -1.1, floor, 'concrete', '#ada596', 'd')
    for east in (True, False):
        wall = Mesh()
        shutters(wall, length, east, floor, head, lod)
        wall.box(0, length, 0, .2, head, 3.09, 'metal_panel', '#b0bfc2', 'lru')
        wall.box(-.035, length+.035, -.08, .23, 3.09, 3.21, 'metal', TRIM)
        if not lod:
            # Folded gutter outlets run on piers, clear of curtain tracks.
            for i in (4, 14, 24, 34, 44):
                x = length*i/49
                wall.box(x-.05, x+.05, -.094, .012, .21, 3.12, 'metal', TRIM, 'bu')
                wall.extrude([(-.09,.28),(-.24,.14),(-.18,.095),(0,.21)], x-.05, x+.05, 'metal', TRIM)
                for z in (.52, 2.31):
                    wall.box(x-.063,x+.063,-.106,.01,z,z+.032,'metal','#afb6b9','b')
            for i in (2, 10, 18, 26, 36, 42, 48):
                x = length*i/49
                wall.box(x-.091, x+.091, -.13, .015, 2.81, 2.94, 'metal', '#303438')
                wall.box(x-.07, x+.07, -.118, -.025, 2.79, 2.81, 'paint', '#ebe6cf','u')
        if east:
            row.add(wall)
        else:
            row.add(wall, (length,width,0), math.pi)
    for x in (0,length-.16):
        row.box(x,x+.16,.19,width-.19,floor,3.08,'metal_panel','#d1d5d3','fbdu')
        if not lod:
            edge = 0 if x == 0 else length
            for j in range(1, 21):
                y = .19 + j*(width-.38)/21
                row.box(edge-.024, edge+.024, y-.022, y+.022, floor, 3.08,
                        'metal', '#c0c6c6', 'du')
    # Ridge parallel to the aisle. Use a single closed folded roof section.
    row.extrude([(0,3.08),(width,3.08),(width,3.22),(width/2,3.286),(0,3.22)],
                0,length,'roof_seam','#d9d9d4')
    if not lod:
        row.box(0, length, width/2-.085, width/2+.085, 3.275, 3.304, 'metal', '#dce0df', 'dlr')
    # Interpolate both recorded end lines to keep even the small skew.
    for i,(x,y,z) in enumerate(row.v):
        t, w = x/length, y/width
        row.v[i] = (*((1-t)*((1-w)*se[k]+w*sw[k])+t*((1-w)*ne[k]+w*nw[k])
                      for k in (0,1)),z)
    m.add(row)
