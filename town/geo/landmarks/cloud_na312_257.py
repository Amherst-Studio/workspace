"""Whately civic building, Whately.
MEASURED  2024 USGS 18TXN696702. Main pitch 0.254. Lower south-west wing and five ridge vents.
FOUND  Green seam roof and white walk canopy on parking side. https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED  Public lobby at covered walk.
MADE UP  Unseen elevations, opening rhythm, hardware and finish tones. See research.
"""
from mesh import Mesh

NAME = 'cloud_na312_257'
IDS = ['na312-257']


def build(b, lod, m, pieces):
    part = Mesh()

    trim, glass = '#e4e0cf', '#42575b'
    part.extrude([(-9.35, -1.2), (11.2, -1.2), (11.2, 6.1), (.84, 8.7), (-9.35, 6.12)],
                 -23.86, 27.65, 'metal_panel', '#c0b9a7')
    part.extrude([(-9.53, 6.04), (.84, 8.67), (11.38, 6), (11.38, 6.13),
                  (.84, 8.81), (-9.53, 6.17)], -24, 27.8, 'roof_seam', '#789587')
    part.extrude([(-16.1, -1.17), (-8.8, -1.17), (-8.8, 5.28), (-16.1, 4.04)],
                 -28.4, 13.9, 'clapboard', '#c6bfa9')
    part.extrude([(-16.3, 3.99), (-8.71, 5.25), (-8.71, 5.4), (-16.3, 4.14)],
                 -28.55, 14.08, 'roof_seam', '#819d8d')
    for x in (-15.12, -10.3, -.54, 15.74, 20.58):
        part.tube((x, .84, 8.48), (x, .84, 9.61), .76, n=16, color=trim)
        part.tube((x, .84, 9.58), (x, .84, 9.98), 1, .52, n=16, color='#eeeadd')
    # Transverse lobby gable, then the lower open pedestrian shelter.
    tower = Mesh()
    tower.extrude([(-2.21, -.88), (2.21, -.88), (2.21, 5.9), (0, 7.09), (-2.21, 5.9)],
                  -17.25, -7, 'clapboard', '#d6d0b8')
    tower.extrude([(-2.41, 5.75), (0, 7.06), (2.41, 5.75), (2.41, 5.9),
                   (0, 7.21), (-2.41, 5.9)], -17.4, -7, 'roof_seam', '#728e82')
    part.add(tower, (-15.95, 0, 0), 1.570796)
    part.box(-18.05, -13.85, -22.34, -17.2, 3.23, 3.47, 'metal', trim)
    for x in (-17.81, -14.09):
        for y in (-21.95, -18.1):
            part.box(x-.11, x+.11, y-.11, y+.11, -.46, 3.24, 'metal', trim)
            part.box(x-.21, x+.21, y-.21, y+.21, -.51, .55, 'concrete', '#9b978b')

    def light(x, y, z, width, height, yaw=0, entry=False):
        frame = Mesh()
        w = width/2
        frame.box(-w, w, -.046, .015, .015, height-.015, 'glass', glass)
        if not lod:
            for a in (-w, w, 0):
                frame.box(a-.04, a+.04, -.135, .01, 0, height, 'paint', trim)
            for h in (0, height, height-.29):
                frame.box(-w-.065, w+.065, -.15, -.015, h-.045, h+.045, 'paint', trim)
            if entry:
                for a in (-.11, .11):
                    frame.box(a-.018, a+.018, -.216, -.114, .88, 1.22, 'metal', '#aeb3ad')
                frame.box(-w-.16, w+.16, -.55, .01, -.16, -.01, 'concrete', '#aaa59a')
            else:
                frame.box(-w-.08, w+.08, -.2, 0, -.1, -.045, 'paint', trim)
        part.add(frame, (x, y, z), yaw=yaw)

    light(-15.95, -17.25, .28, 2.05, 2.1, entry=True)
    light(-15.95, -17.25, 3.83, 2.25, 1.54)
    for x in (-25.9, -23.5, -21.1, -11, -8.55, -6.1, -1.6, .85, 3.3, 8.7, 11.15):
        light(x, -16.1, 1.04, 1.46, 1.68)
    for x in (16.7, 19.3, 21.9, 24.5):
        light(x, -9.35, .94, 1.53, 1.64)
    for x in (-19, -15, -11, -3, 1, 5, 13, 17, 21):
        light(x, 11.2, 2.98, 1.82, 1.03, 3.14159)
    light(8, 11.2, -.09, 1.1, 2.1, 3.14159, True)
    for y in (-6.6, -3.8, 3.8, 6.6):
        light(27.65, y, .88, 1.74, 1.6, 1.5708)
        light(-23.86, y, 1.18, 1.42, 1.6, -1.5708)
    if not lod:
        for x in (-27.9, -19.1, -4.12, 13.58):
            part.tube((x, -16.21, 4.08), (x, -16.21, -.21), .065, color=trim)
        for x in (-20, -1, 23):
            part.box(x-.45, x+.45, 11.19, 11.59, .36, 1.68, 'metal', '#77796e')
        for x in (-17.55, -14.35):
            part.box(x-.11, x+.11, -17.49, -17.24, 2.14, 2.52, 'lit_glass', '#efdaab')

    # Survey axes are centred on the ridge grid, not the map anchor.
    aligned = Mesh()
    aligned.add(part, at=(1.154, 1.451, 0))
    m.add(aligned, yaw=-0.662)
