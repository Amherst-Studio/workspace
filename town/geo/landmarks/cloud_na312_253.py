"""Industrial building beside clinic, Whately.
MEASURED  2024 USGS 18TXN696702. Single plane falling 0.021 m/m east. Three plant clusters.
FOUND  White membrane, west parking and south loading apron. https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED  West walk entrances and south docks.
MADE UP  Unseen elevations, opening rhythm, hardware and finish tones. See research.
"""
from mesh import Mesh

NAME = 'cloud_na312_253'
IDS = ['na312-253']


def build(b, lod, m, pieces):
    part = Mesh()

    trim, glass, leaf = '#dedbc8', '#394952', '#737a79'
    part.extrude([(-7.45, -1.2), (11.33, -1.2), (11.33, 6.76), (-7.45, 6.36)],
                 -29.9, 29.48, 'metal_panel', '#b6afa2')
    part.extrude([(-7.58, 6.31), (11.47, 6.72), (11.47, 6.86), (-7.58, 6.45)],
                 -30, 29.6, 'roof_membrane', '#d5d2c4')
    part.box(-30.65, -29.84, 1.1, 8.2, -1.16, 4.34, 'block', '#908c80')
    for x, y, h in ((8, 6.72, 8.46), (7.9, -2.41, 8.26), (21.35, 1.76, 7.79)):
        part.box(x-.82, x+.82, y-1.24, y+1.24, 6.38, h, 'metal', '#b6b8b4')
        if not lod:
            for j in (-.55, .55):
                part.tube((x, y+j, h), (x, y+j, h+.055), .43, n=16, color='#464a47')
            for j in range(5):
                part.box(x-.84, x+.84, y-1.27, y-1.23, h-.65+.1*j, h-.6+.1*j, 'metal', '#515758')
    part.tube((18.3, 2, 6.45), (18.3, 2, 9.85), .114, slot='metal', color=trim)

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

    for x in (22.9, .75, -13.6):
        light(x, 11.33, .1, 1.83, 2.1, 3.14159, True)
        part.box(x-1.63, x+1.63, 11.31, 12.41, 2.56, 2.77, 'metal', '#51676a')
    for x in (18, 15.7, 13.4, 6.5, 4.2, -4, -6.3, -8.6):
        light(x, 11.33, 1.01, 1.69, 1.35, 3.14159)
    for y in (-3, -.8, 1.4, 7.2, 9.4):
        light(29.48, y, 1.19, 1.57, 1.17, 1.5708)
    for x in (-21, -12, -3, 6, 15, 24):
        light(x, -7.45, 4.12, 3.7, .97)
    light(-24, -7.45, .01, 1, 2.1, entry=True)
    for y, x in ((-3.75, -29.9), (3.02, -30.65), (6.37, -30.65)):
        part.box(x-.045, x+.01, y-1.38, y+1.38, .79, 3.91, 'metal_panel', leaf)
        if not lod:
            for j in (-1.46, 1.46):
                part.box(x-.25, x+.018, y+j-.09, y+j+.09, .37, 4, 'metal', '#343633')
                part.box(x-.32, x, y+j-.15, y+j+.15, .19, .86, 'metal', '#262728')
            for j in range(6):
                part.box(x-.076, x-.04, y-1.36, y+1.36, .87+.51*j, .91+.51*j, 'metal', trim)
    if not lod:
        for x in (-29, -10, 10, 28):
            part.tube((x, -7.54, 6.39), (x, -7.54, -.28), .082, color=trim)
        for y in (-6.2, -.12, 9):
            part.tube((-30.94, y, -.27), (-30.94, y, 1.13), .105, color='#c49c46')

    # Survey axes are centred on the ridge grid, not the map anchor.
    aligned = Mesh()
    aligned.add(part, at=(0.361, -1.961, 0))
    m.add(aligned, yaw=1.711)
