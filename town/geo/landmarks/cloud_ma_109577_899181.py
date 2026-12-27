"""White cross-gabled house. Measured B24 pitches and returns.
Found modern east and south elevations in the town tour p47 top.
Inferred carriage doors and porch depth. Invented north and west fenestration.
"""
from math import pi
from mesh import Mesh

NAME = 'triangle_light'
IDS = ['ma-109577_899181']


def build(b, lod, m, pieces):
    a = Mesh()
    white, trim, dark = '#deddd7', '#efece2', '#42433e'
    slate, panes = '#595e60', '#505e65'

    def run(x, y, yaw, length, top, centres, door=None, upper=True, shutters=True):
        w = Mesh()
        w.box(.01, length-.01, -.012, .2, -.44, .28, 'concrete', '#a09e94')
        def face(l, r, z, h):
            w.poly([(l, 0, z), (r, 0, z), (r, 0, h), (l, 0, h)], 'clapboard', white)
        last = 0
        for c in centres:
            left, right = c-.55, c+.55
            face(last, left, .27, top)
            foot = .27
            for level in range(1+int(upper)):
                entry = c == door and level == 0
                z, h = (.35, 2.12) if entry else (1+level*2.91, 1.48)
                face(left, right, foot, z)
                foot = z+h
                w.box(left, right, .125, .155, z, foot, 'wood' if entry else 'glass',
                      '#683f36' if entry else panes, skip='lrbud')
                for side in (-1, 1):
                    t = c+side*.55
                    w.box(t-.055, t+.055, -.047, .14, z-.03, foot+.04, 'wood', trim,
                          skip='bud' if lod else '')
                    if not entry and shutters:
                        s = c+side*.785
                        w.box(s-.17, s+.17, -.082, .005, z+.008, foot-.008, 'wood', dark,
                              skip='lrbud' if lod else '')
                        if not lod:
                            for q in (.09, .74, 1.38):
                                w.box(s-.145, s+.145, -.108, -.074, z+q-.03, z+q+.03, 'wood', '#464743')
                if lod:
                    for h0 in (z, foot):
                        w.box(left, right, -.027, .142, h0-.026, h0+.026, 'wood', trim, skip='lrb')
                if not lod:
                    w.box(left-.09, right+.09, -.1, .146, z-.08, z+.02, 'wood', trim)
                    w.box(left-.07, right+.07, -.07, .153, foot-.02, foot+.075, 'wood', trim)
                    if entry:
                        for t in (c-.23, c+.23):
                            for p in (.5, 1.41):
                                w.box(t-.176, t+.176, .095, .126, p, p+.76, 'wood', '#593328')
                        w.box(c+.35, c+.416, .01, .132, 1.31, 1.42, 'metal', '#bea368')
                    else:
                        w.box(left, right, .045, .13, z+.69, z+.765, 'wood', trim)
                        for t in (c-.17, c+.17):
                            w.box(t-.012, t+.012, .058, .124, z+.01, foot-.01, 'wood', '#bcbdb3')
            face(left, right, foot, top)
            last = right
        face(last, length, .27, top)
        w.box(.014, length-.014, -.11, .12, top-.17, top-.02, 'wood', trim)
        a.add(w, (x, y, 0), yaw)

    # Two pairs on the east end, three axes on the entrance elevation.
    run(15.43, -4.51, pi/2, 9.24, 5.98, [2.38, 6.65])
    run(4.85, -4.51, 0, 10.58, 5.98, [1.52, 5.28, 9.08], 5.28)
    run(15.43, 4.72, pi, 10.58, 5.98, [1.84, 4.72, 9.3])
    run(4.85, 4.72, -pi/2, 9.23, 5.98, [])
    run(-.35, -4.51, 0, 5.2, 3.41, [1.22, 3.26], 3.26, False, False)
    run(4.85, 4.72, pi, 5.2, 3.41, [1.9, 4.28], None, False, False)
    run(-.35, 4.72, pi, 12.18, 3.39, [1.6, 4.7, 7.95], None, False, False)
    run(-12.53, 4.72, -pi/2, 2.3, 3.39, [])
    run(-12.53, 2.42, pi, 3.83, 3.51, [1.87], None, False, False)
    run(-16.36, 2.42, -pi/2, 6.93, 3.51, [1.9, 5.2], 5.2, False, False)
    a.box(-16.35, -.35, -4.49, -4.27, -.47, 3.4, 'clapboard', white)
    # Measured approach samples at the outer edge, in increasing local east.
    for x, sill, samples in [
            (-14.49, .039, [.015, .012, .006, 0, -.007]),
            (-10.55, .011, [-.013, -.020, -.026, -.032, -.032]),
            (-4.85, -.007, [-.031, -.031, -.031, -.030, -.030])]:
        a.box(x-1.57, x+1.57, -4.525, -4.485, sill, 2.79, 'wood', '#c7c7bf')
        apron = Mesh()
        for j in range(4):
            l = x-1.56+j*.78
            r = l+.78
            p, q = (l,-4.83,samples[j]+.006), (r,-4.83,samples[j+1]+.006)
            t, u = (r,-4.55,sill), (l,-4.55,sill)
            for face in ([p,q,t], [p,t,u], [(l,-4.83,-.24),(r,-4.83,-.24),q,p]):
                apron.poly(face, 'concrete', '#a6a59c')
            if j == 0:
                apron.poly([(l,-4.55,-.24),(l,-4.83,-.24),p,u], 'concrete', '#96968d')
            if j == 3:
                apron.poly([(r,-4.83,-.24),(r,-4.55,-.24),t,q], 'concrete', '#96968d')
        apron.box(x-1.56, x+1.56, -4.55, -4.46, -.27, sill, 'concrete', '#a6a59c', skip='f')
        a.add(apron)
        if not lod:
            for v in (-1.61, 1.61):
                a.box(x+v-.08, x+v+.08, -4.62, -4.47, -.13, 2.94, 'wood', trim)
            for j in range(5):
                z = .57+j*.54
                a.box(x-1.55, x+1.55, -4.56, -4.51, z, z+.026, 'metal', '#99988e')
            for j in range(4):
                u = x-.99+j*.66
                a.box(u-.27, u+.27, -4.58, -4.52, 2.23, 2.57, 'glass', panes)

    def peak(x, end, l, r, centre, eave, ridge, turn=False):
        g = Mesh()
        g.extrude([(l+.01, eave-.19), (r-.01, eave-.19),
                   (r-.01, eave-.09+.22*(ridge-eave+.025)/(r+.21-centre)),
                   (centre, ridge-.06),
                   (l+.01, eave-.09+.22*(ridge-eave+.025)/(centre-l+.21))],
                  x+.009, end-.009, 'clapboard', white)
        for y in (l-.21, r+.21):
            g.extrude([(y, eave-.175), (centre, ridge-.15), (centre, ridge), (y, eave-.025)],
                      x-.25, end+.25, 'roof_asphalt', slate)
            for t in (x-.276, end+.196):
                g.extrude([(y+.012, eave-.26), (centre-.015, ridge-.22), (centre-.015, ridge-.12), (y+.012, eave-.13)],
                          t, t+.08, 'wood', trim)
        a.add(g, yaw=pi/2 if turn else 0)

    peak(4.85, 15.43, -4.51, 4.72, -.63, 5.99, 9.07)
    peak(-12.53, -.35, -4.51, 4.72, -.44, 3.32, 7.85)
    peak(-.35, 4.85, -4.54, 4.76, .18, 3.4, 5.64)
    peak(-4.56, 4.64, 4.02, 8.37, 6.19, 5.93, 7.91, True)
    peak(-4.6, -.32, -12, -8.26, -10.13, 6.02, 7.81, True)
    a.box(-16.37, -12.45, -4.52, 2.44, 3.35, 3.71, 'roof_membrane', '#767575')
    for x, z in [(-6.19, 4.37),]:
        a.box(x-.61, x+.61, -4.61, -4.44, z, z+1.18, 'wood', trim)
        a.box(x-.51, x+.51, -4.65, -4.595, z+.08, z+1.09, 'glass', panes)
    for y in (-4.51, 2.52):
        a.box(-8.23, -4.15, y, y+2.2, 3.28, 5.94, 'clapboard', white)
    a.box(-12.55, -12.39, -4.48, 2.43, 3.15, 3.58, 'clapboard', white)
    a.box(-16.91, -16.35, -3.53, -2.06, -.42, .32, 'stone', '#aea598')
    a.box(-17.25, -16.91, -3.53, -2.06, -.4, .16, 'stone', '#aea598')
    # Segmented triangular gable light and arched head above the south door.
    a.poly([(15.46, -1.08, 6.54), (15.46, .57, 6.54), (15.46, -.26, 7.21)], 'glass', '#404948')
    for x, y in [(-1.08, .57), (-1.08, -.26), (.57, -.26)]:
        a.tube((15.47, x, 6.54), (15.47, y, 7.21 if y < 0 else 6.54), .039, n=5, slot='wood', color=dark)
    a.tube((15.47, -.26, 6.55), (15.47, -.26, 7.19), .025, n=5, slot='wood', color=dark)
    # Raise the light into the central gable, proud of the cornice return.
    from math import cos, sin
    a.box(9.58, 10.68, -4.767, -4.49, 5.28, 5.86, 'glass', panes)
    for side in (-1, 1):
        u = 10.13+.55*side
        a.box(u-.047, u+.047, -4.817, -4.48, 5.24, 5.89, 'wood', trim)
    n = 8 if lod else 16
    for j in range(n):
        def arc(k, radius, y):
            t = pi*k/n
            return (10.13+radius*cos(t), y, 5.86+radius*sin(t))
        a.poly([(10.13,-4.767,5.86), arc(j,.55,-4.767), arc(j+1,.55,-4.767)], 'glass', panes)
        a.poly([arc(j,.51,-4.815), arc(j,.6,-4.815), arc(j+1,.6,-4.815),
                arc(j+1,.51,-4.815)], 'wood', trim)
        a.poly([arc(j,.6,-4.815), arc(j,.6,-4.54), arc(j+1,.6,-4.54),
                arc(j+1,.6,-4.815)], 'wood', trim)
        a.poly([arc(j,.51,-4.815), arc(j+1,.51,-4.815), arc(j+1,.51,-4.76),
                arc(j,.51,-4.76)], 'wood', trim)
    a.box(9.55, 10.71, -4.83, -4.62, 5.81, 5.9, 'wood', trim)
    if not lod:
        for u in (9.97, 10.29):
            a.box(u-.014,u+.014,-4.79,-4.75,5.3,5.82,'wood',trim)
    for x in (2.91, 10.13):
        a.box(x-1.26, x+1.26, -5.9, -4.47, -.42, .33, 'stone', '#918c80')
        for j in range(2):
            a.box(x-.95, x+.95, -6.21-j*.31, -5.9-j*.31, -.35, .18-j*.155, 'stone', '#aba699')
        a.box(x-1.47, x+1.47, -6.02, -4.48, 2.95, 3.14, 'wood', trim)
        for dx in (-1.06, 1.06):
            a.tube((x+dx, -5.66, .315), (x+dx, -5.66, 3), .077, n=8, slot='wood', color=trim)
            if not lod:
                for z in (.309, 2.84):
                    a.box(x+dx-.126, x+dx+.126, -5.79, -5.53, z, z+.126, 'wood', trim)
        if not lod:
            a.box(x-.83, x-.68, -4.67, -4.48, 1.97, 2.26, 'metal', dark)
            a.box(x-.81, x-.7, -4.7, -4.66, 2.02, 2.21, 'glass', '#dfd5a9')
        if x > 5:
            a.box(x-.97, x+.97, -6.82, -6.52, -.37, -.1, 'stone', '#a39e90')
            peak(-6, -4.43, -11.56, -8.7, -10.13, 3.21, 3.89, True)
    if not lod:
        for x in (-7.16, -5.22):
            a.box(x-.145, x+.145, -4.64, -4.49, 4.35, 5.59, 'wood', dark)
        for x in (4.93, 15.33):
            a.tube((x, 4.79, .08), (x, 4.79, 5.93), .052, slot='metal', color=trim)
    m.add(a, yaw=.0286)
