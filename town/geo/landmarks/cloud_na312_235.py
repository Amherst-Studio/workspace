"""Tree line drying barn, Whately.
MEASURED  2024 USGS 18TXN696702. East ridge 8.72 m, pitch 0.654.
FOUND  Light silver roof at field margin. https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED  Tobacco drying form with longitudinal ventilation.
MADE UP  Unseen elevations, opening rhythm, hardware and finish tones. See research.
"""
from mesh import Mesh

NAME = 'cloud_na312_235'
IDS = ['na312-235']


def build(b, lod, m, pieces):
    part = Mesh()

    roof = '#b9bdb9'
    part.extrude([(-5.21, -1.2), (5.21, -1.2), (5.21, 5.22), (0, 8.62), (-5.21, 5.22)],
                 -22.36, 22.36, 'board_batten', '#705446')
    part.extrude([(-5.52, 5.0), (0, 8.6), (5.52, 5.0), (5.52, 5.12),
                  (0, 8.72), (-5.52, 5.12)], -22.55, 22.55, 'roof_seam', roof)
    for side in (-1, 1):
        x = side*22.36
        for y in (-2.34, 2.34):
            part.box(x-.065, x+.065, y-1.84, y+1.84, .06, 4.37, 'wood', '#59463c')
            if not lod:
                for z in (.32, 2.16, 4.13):
                    part.box(x-.11, x+.11, y-1.86, y+1.86, z, z+.14, 'wood', '#937764')
                for edge in (-1, 1):
                    j = y+edge*1.66
                    part.box(x-.13, x+.13, j-.07, j+.07, .08, 4.36, 'wood', '#866651')
                    part.box(x-.18, x+.18, j-.035, j+.035, 1, 1.35, 'metal', '#393635')
        if lod:
            continue
        part.box(x-.14, x+.14, -4.5, 4.5, 4.42, 4.54, 'metal', '#443f38')
        for k in range(7):
            part.box(x-.08, x+.08, -.61, .61, 6+k*.13, 6.08+k*.13, 'wood', '#483a31')
        y = side*5.21
        for k in range(36):
            j = -21.7+k*1.24
            part.box(j-.19, j+.19, y-.032, y+.032, .22, 4.98,
                     'wood', ('#60473a', '#806150', '#735343')[k%3])
            for h in (.54, 4.62):
                part.box(j-.17, j+.22, y-.05, y+.05, h, h+.055, 'metal', '#403935')
        for j in (-22.31, 22.31):
            part.box(j-.083, j+.083, y-.081, y+.081, -.22, 5.18, 'wood', '#9c8270')
    m.add(part, yaw=.0969)
