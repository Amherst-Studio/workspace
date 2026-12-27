"""Animal Eye Care of New England, Whately.
MEASURED  2024 USGS 18TXN696702. Crossing ridges at 9.32 and 8.9 m, lower entry and garage.
FOUND  Yellow siding, white trim, shaped glazing, stone bases. https://animaleyecareofne.com/hospital-tour/ https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED  Rear openings and exact depths.
MADE UP  Unseen elevations, opening rhythm, hardware and finish tones. See research.
"""
from mesh import Mesh

NAME = 'cloud_na312_250'
IDS = ['na312-250']


def build(b, lod, m, pieces):
    part = Mesh()

    trim, glass = '#f5f3e8', '#37464b'
    siding, roof = '#f0deb9', '#816557'

    def gable(start, stop, centre, half, peak, pitch, transverse=False):
        wing = Mesh()
        base = -1.2 + .01*centre
        e = peak-pitch*half
        wing.extrude([(-half, base), (half, base), (half, e-.105),
                      (0, peak-.105), (-half, e-.105)], start, stop, 'clapboard', siding)
        a = half+.18
        z = e-.18*pitch
        wing.extrude([(-a, z-.138), (0, peak-.138), (a, z-.138),
                      (a, z), (0, peak), (-a, z)], start-.2, stop+.2, 'roof_asphalt', roof)
        if not lod:
            for x in (start-.2, stop+.2):
                wing.extrude([(-a+.022, z-.21), (0, peak-.21), (a-.022, z-.21),
                              (a-.022, z-.052), (0, peak-.052), (-a+.022, z-.052)],
                             x-.035, x+.035, 'paint', trim)
            for y in (-half, half):
                wing.box(start-.11, stop+.11, y-.08, y+.08, e-.33, e-.14, 'paint', trim)
                for x in (start+.08, stop-.08):
                    wing.box(x-.135, x+.135, y-.085, y+.085, -.24, e-.31, 'paint', trim)
        if transverse:
            part.add(wing, (centre, 0, 0), 1.570796)
        else:
            part.add(wing, (0, centre, 0))

    gable(-9.32, 4.91, 2.48, 7.45, 9.32, .738)
    gable(-13.55, 2.38, -2.57, 6.81, 8.91, .746, True)
    gable(-15.6, -11.4, -.66, 4.88, 7.44, .75, True)
    gable(4.75, 15.04, 2.145, 5.275, 7.48, .735)
    # Low projection towards the approach from the car park.
    part.box(-11.25, -9.24, 3.75, 10.07, -1.12, 3.64, 'clapboard', siding)
    part.extrude([(3.65, 3.5), (6.91, 5.86), (10.17, 3.5),
                  (10.17, 3.65), (6.91, 6.01), (3.65, 3.65)],
                 -11.4, -8.95, 'roof_asphalt', roof)

    def light(x, y, z, width, height, yaw=0, entry=False):
        frame = Mesh()
        w = width/2
        frame.box(-w, w, -.046, .015, .015, height-.015, 'glass', glass)
        if not lod:
            for a in ((-w, w) if z > 3.5 else (-w, w, 0)):
                frame.box(a-.04, a+.04, -.135, .01, 0, height, 'paint', trim)
            for h in ((0, height) if z > 3.5 else (0, height, height-.29)):
                frame.box(-w-.065, w+.065, -.15, -.015, h-.045, h+.045, 'paint', trim)
            if entry:
                for a in (-.11, .11):
                    frame.box(a-.018, a+.018, -.216, -.114, .88, 1.22, 'metal', '#aeb3ad')
                frame.box(-w-.16, w+.16, -.55, .01, -.16, -.01, 'concrete', '#aaa59a')
            else:
                frame.box(-w-.08, w+.08, -.2, 0, -.1, -.045, 'paint', trim)
        part.add(frame, (x, y, z), yaw=yaw)

    light(-3.61, -15.6, .14, 1.88, 2.1, entry=True)
    for x in (-1.45, -.08, 1.29, 2.66):
        light(x, -15.6, 1.03, .93, 1.74)
    for x in (-1.45, -.08):
        light(x, -15.6, 3.69, .94, 1.46)
    for x, side in ((-2.81, -1), (1.28, 1)):
        for depth, w, base, height, slot, colour in (
                (.055, .57, 3.61, 5.12, 'paint', trim), (.081, .46, 3.72, 4.92, 'glass', glass)):
            y = -15.6-depth
            part.poly([(x-w, y, base), (x+w, y, base),
                       (x+w, y, height-(.72 if side==1 else 0)),
                       (x-w, y, height-(.72 if side==-1 else 0))], slot, colour)
    for x in (-8.19, -6.74):
        light(x, -13.55, 1, .95, 1.8)
    for y in (-11.85, -10.15, -8.45, -5.65, -4, -2.35, .18, 1.78):
        light(-9.38, y, .96, 1.02, 1.68, -1.5708)
    for y in (-12.18, -10.5, -7.6, -5.99):
        light(4.24, y, 1.01, .97, 1.62, 1.5708)
    for x in (-7.37, -5.21, -1.61, .55, 2.71):
        light(x, 9.93, 1.06, 1.14, 1.63, 3.14159)
    light(11.52, 7.42, .06, 1.04, 2.1, 3.14159, True)
    light(-11.25, 6.88, .94, 2.1, 1.61, -1.5708)
    for y in (4.65, 9.1):
        light(-11.25, y, .97, .91, 1.58, -1.5708)
    for x in (10.62, 13.26):
        light(x, -3.13, 1.57, 1.02, .94)
    for y in (-1.3, 1.22, 4.58):
        light(15.04, y, 1.14, 1.15, 1.58, 1.5708)
    part.box(5.61, 8.87, -3.21, -3.12, .02, 2.88, 'paint', trim)
    porch = Mesh()
    porch.extrude([(-1.67, 2.79), (0, 3.99), (1.67, 2.79),
                   (1.67, 2.95), (0, 4.15), (-1.67, 2.95)],
                  -18.17, -15.54, 'roof_asphalt', roof)
    porch.extrude([(-1.67, 2.71), (0, 3.91), (1.67, 2.71), (1.67, 2.92),
                   (0, 4.12), (-1.67, 2.92)], -18.23, -18.17, "paint", trim)
    part.add(porch, (-3.61, 0, 0), 1.570796)
    for x in (-4.91, -2.31):
        part.box(x-.26, x+.26, -18.1, -17.58, -.45, 1.17, 'stone', '#a28d72')
        part.box(x-.31, x+.31, -18.15, -17.53, 1.17, 1.26, 'concrete', '#b9af9a')
        part.box(x-.14, x+.14, -17.98, -17.7, 1.26, 3.04, 'paint', trim)
    part.box(-5.13, -2.09, -18.19, -17.72, 2.73, 2.94, 'paint', trim)
    part.box(-3.69, -3.53, -18.16, -17.95, 2.94, 4, 'paint', trim)
    if not lod:
        part.box(-5.53, 4.21, -15.7, -15.58, 3.26, 3.46, 'paint', trim)
        part.box(-2.54, 1.22, -15.69, -15.55, 5.75, 5.88, 'paint', trim)
        part.box(-.73, -.59, -15.7, -15.57, 5.85, 7.16, 'paint', trim)
        for j in range(5):
            part.box(5.64, 8.84, -3.24, -3.2, .48+j*.5, .51+j*.5, 'metal', '#adaea4')
        for x, y in ((-9.44, -13.3), (4.31, -15.35), (14.91, 7.49), (-11.32, 9.91)):
            part.tube((x, y, -.12), (x, y, 3.54), .065, color=trim)
    aligned = Mesh()
    aligned.add(part, at=(-1.712, .493, 0))
    m.add(aligned, yaw=-.41)
