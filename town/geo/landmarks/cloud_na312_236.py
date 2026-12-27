"""East field barn, Whately.
MEASURED  2024 USGS 18TXN696702. N–S ridge at 8.70 m, pitch 0.655.
FOUND  Pale roof parallel to cart track. https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED  Ventilated crop barn, access from both ends.
MADE UP  Unseen elevations, opening rhythm, hardware and finish tones. See research.
"""
from mesh import Mesh

NAME = 'cloud_na312_236'
IDS = ['na312-236']


def build(b, lod, m, pieces):
    part = Mesh()

    part.extrude([(-5.30, -1.2), (5.30, -1.2), (5.30, 5.14), (0, 8.59), (-5.30, 5.14)],
                 -22.375, 22.375, 'board_batten', '#735e4b')
    part.extrude([(-5.6, 4.91), (0, 8.58), (5.6, 4.91), (5.6, 5.03),
                  (0, 8.70), (-5.6, 5.03)], -22.57, 22.57, 'roof_seam', '#c4c2b8')
    for side in (-1, 1):
        x = side*22.375
        # Follow the apron at each set of barn doors.
        sill = -.17 if side > 0 else .09
        for y in (-2.65, 0, 2.65):
            part.box(x-.07, x+.07, y-1.23, y+1.23, sill, 4.6, 'board_batten', '#594a3e')
            if lod:
                continue
            for j in (y-1.21, y+1.21):
                part.box(x-.12, x+.12, j-.055, j+.055, sill+.01, 4.58, 'wood', '#98836c')
            for z in (sill+.13, 2.32, 4.41):
                part.box(x-.1, x+.1, y-1.15, y+1.15, z, z+.12, 'wood', '#887059')
            part.box(x-.15, x+.15, y+.88, y+.93, .99, 1.36, 'metal', '#312f2d')
        if lod:
            continue
        part.box(x-.18, x+.18, -4.29, 4.29, 4.63, 4.78, 'metal', '#636059')
        for y in (-1.12, 1.12):
            part.box(x-.04, x+.04, y-.29, y+.29, 5.58, 6.63, 'wood', '#3d3831')
            for k in range(5):
                part.box(x-.095, x+.095, y-.33, y+.33, 5.6+.2*k, 5.7+.2*k, 'wood', '#988671')
        y = side*5.3
        for k in range(15):
            j = -22.35+2.98*k
            part.box(j-.045, j+.045, y-.075, y+.075, -.12, 5.1, 'wood', '#a18a74')
            for a in (.47, 1.37, 2.27):
                part.box(j+a, j+a+.27, y-.048, y+.048, .31, 4.79,
                         'wood', '#55483f' if k%4 else '#8b7562')
        for z in (.23, 4.81):
            part.box(-22.4, 22.4, y-.08, y+.08, z, z+.115, 'wood', '#685342')
    m.add(part, yaw=-1.4474)
