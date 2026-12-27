"""Low roadside store, Whately.
MEASURED  2024 USGS 18TXN696702. Northward fall of 0.141 m/m, including class 1 low edge.
FOUND  Grey, uninterrupted narrow roof beside road. https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED  South high edge faces access lane.
MADE UP  Unseen elevations, opening rhythm, hardware and finish tones. See research.
"""
from mesh import Mesh

NAME = 'cloud_na312_263'
IDS = ['na312-263']


def build(b, lod, m, pieces):
    part = Mesh()

    trim, leaf = '#d2cabb', '#988b79'
    part.extrude([(-3.18, -1.2), (3.18, -1.2), (3.18, 1.81), (-3.18, 2.71)],
                 -15.69, 15.69, 'board_batten', '#ac9b81')
    part.extrude([(-3.47, 2.71), (3.47, 1.73), (3.47, 1.83), (-3.47, 2.81)],
                 -15.86, 15.86, 'roof_asphalt', '#757272')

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
    for x, sill in [(-13.8, -0.07), (-10.75, -0.15), (-7.7, -0.22), (-4.65, -0.29), (-1.6, -0.35), (1.45, -0.39), (4.5, -0.42), (7.55, -0.45), (10.6, -0.46), (13.65, -0.48)]:
        shutter(x, -3.18, 2.48, 2.19, sill)
    if not lod:
        part.box(-15.75, 15.75, 3.37, 3.54, 1.64, 1.76, 'metal', trim)
        for x in (-15.45, .35, 15.45):
            part.tube((x, 3.4, 1.7), (x, 3.27, -.35), .057, color=trim)
        for x in (-15.71, 15.71):
            for y in (-3.1, 3.1):
                part.box(x-.06, x+.06, y-.07, y+.07, -.65, 2.23-.14*y, 'wood', trim)
    m.add(part, yaw=.122)
