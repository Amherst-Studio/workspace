"""Tall yard barn, Whately.
MEASURED  2024 USGS 18TXN696702. Ridge 8.8 m, pitch 0.634.
FOUND  Dark long gable with clear apron to south. https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED  High vehicle doors from yard access.
MADE UP  Unseen elevations, opening rhythm, hardware and finish tones. See research.
"""
from mesh import Mesh

NAME = 'cloud_na312_264'
IDS = ['na312-264']


def build(b, lod, m, pieces):
    part = Mesh()

    trim, leaf = '#d2cfbd', '#697572'
    part.extrude([(-5.23, -1.2), (5.23, -1.2), (5.23, 5.38), (0, 8.69), (-5.23, 5.38)],
                 -29.69, 29.69, 'metal_panel', '#adaca1')
    part.extrude([(-5.63, 5.1), (0, 8.66), (5.63, 5.1), (5.63, 5.23),
                  (0, 8.79), (-5.63, 5.23)], -29.85, 29.85, 'roof_asphalt', '#59595b')

    def shutter(x, y, width, head, sill=0):
        left, right = x-width/2, x+width/2
        part.box(left, right, y-.04, y+.01, sill, head, 'metal_panel', leaf)
        if lod:
            return
        for j in (left, right):
            part.box(j-.07, j+.07, y-.16, y, sill, head+.04, 'metal', trim)
        part.box(left-.12, right+.12, y-.22, y-.01, head+.05, head+.18, 'metal', trim)
        for k in range(1, int((head-sill)/.42)):
            z = sill+.42*k
            part.box(left+.07, right-.07, y-.063, y-.035, z, z+.022, 'metal', '#545653')
        part.box(x-.18, x+.18, y-.12, y-.05, sill+.73, sill+.77, 'metal', '#373933')
        part.box(left, right, y-.35, y-.01, sill-.15, sill+.015, 'concrete', '#908e80')

    # Sills follow the surveyed game apron along the building.
    for x, sill in [(-24, -0.19), (-17.6, -0.19), (-11.2, -0.25), (-4.8, -0.26), (1.6, -0.26), (8, -0.26), (14.4, -0.29), (20.8, -0.33)]:
        shutter(x, -5.23, 4.95, 4.32, sill)
    part.box(25, 26, -5.31, -5.21, -.33, 1.77, 'paint', '#405452')
    if not lod:
        part.box(25.8, 25.95, -5.4, -5.3, .66, .72, 'metal', trim)
        for x in (-29.7, 29.7):
            for j in range(7):
                part.box(x-.09, x+.09, -.68, .68, 6+j*.12, 6.07+j*.12, 'metal', leaf)
        for side in (-1, 1):
            y = side*5.6
            part.box(-29.8, 29.8, y-.09, y+.09, 4.99, 5.13, 'metal', trim)
            for x in (-29.3, -14.4, 4.8, 23.7, 29.32):
                part.tube((x, y, 5.05), (x, side*5.33, 4.6), .074, color=trim)
                part.tube((x, side*5.33, 4.6), (x, side*5.33, -.75), .074, color=trim)
        for x in (-23, -10, 3, 16, 26):
            part.box(x-.19, x+.19, 5.24, 5.5, 3.8, 4.02, 'metal', leaf)
            part.box(x-.16, x+.16, 5.27, 5.48, 3.73, 3.8, 'lit_glass', '#ede1bc')
    m.add(part, yaw=.1142)
