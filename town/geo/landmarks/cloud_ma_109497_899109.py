"""Long field gable. Local X follows the slightly southward drive axis."""
from math import sin, cos

NAME = 'hadley_field_gable'
IDS = ['ma-109497_899109']


def build(b, lod, m, pieces):
    length, width = 18.60, 4.965
    ridge = -.54
    def roof(y):
        return 8.41 - abs(y - ridge) * .654

    red = '#bb5142'
    trim = '#d3b99a'
    iron = '#453c36'
    m.extrude([(-width, -.56), (width, -.56), (width, roof(width)-.09),
               (ridge, 8.32), (-width, roof(-width)-.09)],
              -length, length, 'board_batten', red)
    # Two different runs at the recorded wall lines.
    for side in (-1, 1):
        y = side * (width + .26)
        m.extrude([(ridge, 8.29), (y, roof(y)-.12), (y, roof(y)), (ridge, 8.41)],
                  -18.87, 18.87, 'roof_asphalt', '#725b51')
        m.box(-18.86, 18.86, y-.04, y+.04, roof(y)-.19, roof(y)+.01, 'wood', '#79584a')
        for end in (-1, 1):
            x = end * 18.87
            m.extrude([(ridge, 8.24), (y, roof(y)-.17), (y, roof(y)), (ridge, 8.41)],
                      x-end*.015, x+end*.055, 'wood', trim)
        # Deep breaks between sections and narrower vertical cover boards.
        for j in range(1, 12 if lod else 144):
            x = -length + 37.2*j/(12 if lod else 144)
            strong = lod or j % 12 == 0
            t = .052 if strong else .021
            m.box(x-t, x+t, side*width, side*(width+t), -.49, roof(side*width)-.13,
                  'wood', '#984032' if strong else '#bd5444')
    m.extrude([(ridge-.16, 8.31), (ridge, 8.445), (ridge+.16, 8.31),
               (ridge+.16, 8.29), (ridge, 8.414), (ridge-.16, 8.29)],
              -18.93, 18.93, 'metal', '#756864')

    # Faded west gable, stronger paint at the drive. Closed leaves sit behind the casing.
    for end, floor in ((-1, .09), (1, -.17)):
        def endbox(a, c, low, high, face, depth, color, material='wood'):
            m.box(end*(length+face), end*(length+face+depth), a, c, low, high, material, color)
        for s in (-1, 1):
            endbox(s*4.84, s*4.97, -.52, roof(s*width)-.11, 0, .105, trim)
            endbox(s*2.24, s*2.37, -.41, 4.52, 0, .145, '#843d30')
            endbox(s*.015, s*2.23, floor, 4.49, 0, .045, '#914337' if end < 0 else '#973728')
            if not lod:
                for j in range(10):
                    y = s*(.025+j*.22)
                    endbox(y, y+s*.208, floor+.012, 4.47, .045, .024,
                           ('#ab5041', '#9b4537', '#b45846', '#a0493a')[(j+end+s)%4])
                for z in (floor+.35, 4.08):
                    endbox(s*.04, s*2.2, z, z+.11, .069, .046, '#863a2d')
                endbox(s*.09, s*.14, 1.02+floor, 1.32+floor, .068, .06, iron, 'metal')
        endbox(-4.95, 4.95, 4.65, 4.78, 0, .105, trim)
        endbox(-2.48, 2.48, 4.51, 4.59, .005, .15, iron, 'metal')
        # Short timber threshold follows the crossfall outside each closed door.
        toes = (.061, .085, .06) if end < 0 else (-.224, -.19, -.22)
        for j in range(2):
            y0 = (j-1)*2.23
            y1 = y0+2.23
            a, c = end*length, end*(length+.32)
            A, B = (a,y0,floor), (a,y1,floor)
            C, E = (c,y1,toes[j+1]), (c,y0,toes[j])
            F, H = (c,y0,-.48), (c,y1,-.48)
            for face in ((A,E,C), (A,C,B), (F,H,C,E)):
                m.poly(face if end > 0 else face[::-1], 'wood', '#78604b')
            Y = y0 if not j else y1
            side = [(a,Y,-.48), (c,Y,-.48), (c,Y,toes[2*j]), (a,Y,floor)]
            m.poly(side if end*(1-2*j)>0 else side[::-1], 'wood', '#705543')
        if not lod:
            for j in range(-18, 19):
                y = j*.25
                endbox(y-.022, y+.022, 4.79, roof(y)-.16, 0, .048, '#c9735d')
    for x in (-6.8, 9.6):
        m.box(x-.11, x+.11, ridge-.11, ridge+.11, 8.30, 8.65, "metal", "#93887e")
        m.box(x-.15, x+.15, ridge-.15, ridge+.15, 8.65, 8.71, "metal", "#766964")
    a = -.04221
    m.v = [(x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z) for x,y,z in m.v]
