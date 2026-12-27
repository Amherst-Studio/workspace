"""North equipment shed, Whately.
MEASURED  2024 USGS 18TXN696702. Ridge 5.05 m, slopes 0.408.
FOUND  Grey roof at north side of drive. https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED  Storage access from sheltered south side.
MADE UP  Unseen elevations, opening rhythm, hardware and finish tones. See research.
"""
from mesh import Mesh

NAME = 'cloud_na312_268'
IDS = ['na312-268']


def build(b, lod, m, pieces):
    part = Mesh()

    trim, leaf = '#c7c1b0', '#8a9391'
    part.extrude([(-3.26, -1.2), (3.26, -1.2), (3.26, 3.63), (0, 4.95), (-3.26, 3.63)],
                 -18.81, 18.81, 'board_batten', '#867969')
    part.extrude([(-3.68, 3.42), (0, 4.93), (3.68, 3.42), (3.68, 3.55),
                  (0, 5.05), (-3.68, 3.55)], -18.98, 18.98, 'roof_asphalt', '#676565')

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
    for x, sill in [(-15.6, -0.14), (-10.2, -0.22), (-4.8, -0.25), (0.6, -0.28), (6, -0.31), (11.4, -0.28)]:
        shutter(x, -3.26, 4.18, 3.04, sill)
    part.box(15.22, 16.22, -3.33, -3.25, -.22, 1.88, 'wood', '#485850')
    if not lod:
        part.box(16, 16.15, -3.43, -3.32, .73, .78, 'metal', trim)
        for x in (-18.82, 18.82):
            for y in (-3.19, 3.19):
                part.box(x-.06, x+.06, y-.09, y+.09, -.42, 3.6, 'wood', trim)
            for j in range(5):
                part.box(x-.07, x+.07, -.43, .43, 3.74+j*.1, 3.8+j*.1, 'metal', trim)
        for x in (-15, -5, 5, 15):
            part.box(x-.54, x+.54, 3.24, 3.34, 2.35, 3, 'wood', trim)
            part.box(x-.46, x+.46, 3.34, 3.36, 2.43, 2.92, 'glass', '#435057')
        part.box(-19, 19, 3.59, 3.77, 3.32, 3.46, 'metal', trim)
        for x in (-18.48, 18.48):
            part.tube((x, 3.65, 3.4), (x, 3.38, -.72), .06, color=trim)
    m.add(part, yaw=.1143)
