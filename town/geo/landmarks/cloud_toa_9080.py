"""College Hall. Portico, rose and lantern from exterior photos. Surveyed
gable and tower, inferred side bays, invented west service details."""
from math import cos, sin, pi
from letters import sign
from mesh import Mesh

IDS = ['toa-9080']
NAME = 'college_hall'
IVORY = '#f6f5f0'
CREAM = '#f0eee0'
STONE = '#aba599'
DARK = '#292932'
SLATE = '#565558'


def elevation(m, lod, width, rows, top):
    """Build interrupted masonry courses. Window coordinates are centres."""
    base = -1.45
    for sill, head, span, centres, door in rows:
        def panel(a, b, z, h):
            m.poly([(a, 0, z), (b, 0, z), (b, 0, h), (a, 0, h)], 'stucco', CREAM)
        panel(-width/2, width/2, base, sill)
        prev = -width/2
        for x in centres:
            a, b = x-span/2, x+span/2
            panel(prev, a, sill, head)
            prev = b
            # Four returns lead to the sash. The door transoms are glazed too.
            pts = [(a, sill), (b, sill), (b, head), (a, head)]
            for (u, z), (v, h) in zip(pts, pts[1:]+pts[:1]):
                m.poly([(u, 0, z), (v, 0, h), (v, .22, h), (u, .22, z)], 'paint', IVORY)
            low = head-.7 if door else sill
            m.poly([(a, .22, low), (b, .22, low), (b, .22, head), (a, .22, head)], 'glass', '#344153')
            if door:
                m.box(a, b, .14, .23, sill, low, 'wood', DARK, 'lrudb')
            if lod:
                continue
            for u in (a, b):
                m.box(u-.055, u+.055, -.045, .17, sill, head, 'wood', IVORY)
            for z in (low, head):
                m.box(a-.09, b+.09, -.08, .135, z-.06, z+.06, 'wood', IVORY)
            for u in (x-span/6, x+span/6):
                m.box(u-.018, u+.018, .145, .219, low, head, 'wood', IVORY)
            if door:
                for j in (-1, 1):
                    u = x+j*span/4
                    for z in (.42, 1.44):
                        m.box(u-span*.21, u+span*.21, .096, .14, sill+z-.32, sill+z+.32, 'wood', '#37343a')
                    m.box(x+j*.095-.022, x+j*.095+.022, .01, .14, sill+.86, sill+1.21, 'metal', '#bd995f')
                for j in range(3):
                    u = a+j*span/3
                    for y in (0, 1):
                        m.tube((u, .085, low+y*.7), (u+span/3, .085, head-y*.7), .018, n=5, color=IVORY)
            else:
                for j in range(1, 6):
                    z = low+(head-low)*j/6
                    t = .046 if j == 3 else .016
                    m.box(a, b, .10, .143, z-t, z+t, 'wood', IVORY)
                m.box(a-.13, b+.13, -.16, .09, sill-.14, sill-.012, 'stone', STONE)
                m.box(a-.14, b+.14, -.115, .05, head+.061, head+.21, 'stone', IVORY)
        panel(prev, width/2, sill, head)
        base = head
    panel(-width/2, width/2, base, top)


def build(b, lod, m, pieces):
    hall = Mesh()
    box = hall.box
    for side in (-1, 1):
        wall = Mesh()
        bays = [-10, -5, 0, 5, 10]
        elevation(wall, lod, 25, [(1.65, 4.12, 1.4, bays, False),
                                   (5.88, 8.93, 1.45, bays, False)], 9.95)
        hall.add(wall, (-1.5, side*10.74, 0), pi if side == 1 else 0)
        box(-14.1, 11, side*10.74, side*10.85, -.2, .33, 'stone', STONE)
        box(-14.12, 16, side*10.64, side*11.02, 9.57, 10, 'wood', IVORY)
        if not lod:
            for x in (-13.8, 10.64):
                box(x-.21, x+.21, side*10.73, side*10.92, .33, 9.57, 'wood', IVORY)
                hall.tube((x-.35, side*10.91, -.45), (x-.35, side*10.91, 9.58),
                          .07, n=8, slot='metal', color=STONE)
    front = Mesh()
    elevation(front, lod, 21.48, [(1.16, 4.32, 1.88, [-4.26, 0, 4.26], True)], 9.92)
    hall.add(front, (11, 0, 0), pi/2)
    # Recessed western annex and the two narrow shoulders of the nave.
    for side in (-1, 1):
        box(-14, -13.9, side*7.93, side*10.74, -1.45, 9.92, 'stucco', CREAM, 'bfr')
    back = Mesh()
    elevation(back, lod, 15.86, [(.22, 2.98, 1.55, [-4, 0, 4], True),
                                  (4.1, 6.49, 1.39, [-6, -3, 0, 3, 6], False)], 8.94)
    hall.add(back, (-16.56, 0, 0), -pi/2)
    box(-16.56, -14, -7.93, 7.93, -1.45, 8.94, 'stucco', CREAM, 'lru')
    box(-16.65, -13.97, -8, 8, 8.94, 9.09, 'roof_membrane', SLATE)
    box(-14, -13.9, -7.94, 7.94, 9.09, 9.92, 'stucco', CREAM, 'brf')
    for k in range(9):
        box(-17.05-k*.26, -16.56, -5.4, 5.4, .06-k*.18, .24-k*.18, 'stone', STONE, 'r')
    if not lod:
        for y in (-5.22, 5.22, 1.9):
            for k in (0, 4, 8):
                x = -17-k*.26
                hall.tube((x, y, .19-k*.18), (x, y, 1.2-k*.18), .044, n=6, color=DARK)
            hall.tube((-17, y, 1.2), (-19.08, y, -.24), .05, n=6, color=DARK)
        for y in (-6.8, 6.8):
            box(-16.72, -16.55, y-.4, y+.4, 1, 1.86, 'metal', STONE)
            for j in range(7):
                box(-16.78, -16.72, y-.35, y+.35, 1.08+.1*j, 1.13+.1*j, 'metal', DARK)
            hall.tube((-16.68, y, -1), (-16.68, y, 1), .043, n=6, color=SLATE)
            hall.tube((-16.75, y, .66), (-16.9, y, .66), .17, n=10, color=STONE)
    # Portico, columns and their stepped capitals.
    box(11, 16, -10.75, 10.75, -1.4, 1.14, 'stone', STONE)
    box(16, 17.29, -8.95, 8.95, -1.24, .50, 'stone', STONE, 'l')
    for j in range(4):
        box(16, 16.36+.31*j, -8.96, 8.96, .98-.16*j, 1.14-.16*j, 'stone', STONE, 'l')
    for y in (-10, -6, -2, 2, 6, 10):
        box(14.83, 15.97, y-.57, y+.57, 1.14, 1.36, 'stone', IVORY)
        hall.tube((15.4, y, 1.36), (15.4, y, 8.87), .49, .388, 10 if lod else 28, color=IVORY, caps=False)
        box(14.85, 15.95, y-.55, y+.55, 8.87, 9.15, 'wood', IVORY)
        if not lod:
            for z, r in ((1.39,.52), (8.64,.425), (8.76,.48)):
                hall.tube((15.4, y, z), (15.4, y, z+.1), r, n=20, color=IVORY)
    box(11.01, 16.07, -10.78, 10.78, 9.15, 9.92, 'wood', IVORY)
    box(10.98, 16.16, -10.95, 10.95, 9.83, 10.05, 'paint', '#faf7ef')
    if not lod:
        box(13.67, 13.73, -1.84, 1.84, 4.52, 5.94, 'paint', '#542581')
        sign(hall, 'Loeb Center', 13.74, 0, 5.02, .41, pi/2, .018)
        for y in (-1.78, 1.78):
            hall.tube((13.7,y,5.94), (13.7,y,9.15), .017, n=5, color=DARK)
            for x,z in ((16.05,1.14),(17.16,.66)):
                hall.tube((x,y,z), (x,y,z+.89), .035, n=6, color=DARK)
            hall.tube((16.05,y,2.03), (17.16,y,1.55), .04, n=6, color=DARK)
    # The front pediment is a triangular annulus around a radial sash.
    hall.poly([(-14,-10.74,9.92),(-14,0,15.08),(-14,10.74,9.92)], 'stucco', CREAM)
    box(-14.32, -14, -10.84, 10.84, 9.72, 9.98, 'wood', IVORY)
    for j in range(7 if not lod else 1):
        width = 1.32-.08*j
        box(-14.14, -14, -width, width, 11+j*.16, 11.11+j*.16, 'metal', SLATE)
    for side in (-1, 1):
        pts = [(-14.4,0,15.14),(16.4,0,15.14),(16.4,side*11.22,9.86),(-14.4,side*11.22,9.86)]
        hall.poly(pts[::side], 'roof_slate', SLATE)
        for x in (-14.08,16.08):
            trim = Mesh()
            trim.extrude([(0,14.68),(11.15,9.51),(11.15,9.86),(0,15.13)], -.29,.29,'wood',IVORY)
            hall.add(trim, (x,0,0), 0 if side>0 else pi)
    n = 12 if lod else 36
    def ring(x, r, a):
        return (x, r*cos(a), 12.08+r*sin(a))
    angles = sorted([2*pi*j/n for j in range(n)]+[pi+.189, 2*pi-.189])
    for a, beta in zip(angles, angles[1:]+[2*pi]):
        def edge(t):
            return ring(15.98,min(2.04/max(-sin(t),.001), 2.97/max(.465*abs(cos(t))+sin(t),.001)),t)
        hall.poly([ring(15.98,.87,a),edge(a),edge(beta),ring(15.98,.87,beta)], 'stucco', CREAM)
        hall.poly([ring(16.14,.75,a),ring(16.14,1,a),ring(16.14,1,beta),ring(16.14,.75,beta)], 'wood', IVORY)
        hall.poly([ring(16.14,.75,beta),ring(15.82,.75,beta),ring(15.82,.75,a),ring(16.14,.75,a)], 'wood', IVORY)
        hall.poly([(15.82,0,12.08),ring(15.82,.75,a),ring(15.82,.75,beta)], 'glass', '#354165')
        if not lod and abs(sin(6*a)) < .001:
            hall.tube(ring(15.93,.02,a), ring(15.93,.77,a), .025, n=5, color=IVORY)
    # Square curb, octagonal louvres, metal dome and weather vane.
    for z,h,w,col in [(13.3,17.17,3.12,CREAM),(17.17,17.48,3.38,IVORY),(17.48,17.6,3.46,SLATE)]:
        box(8.16-w,8.16+w,-w,w,z,h,'clapboard' if col==CREAM else 'paint',col)
    for j in range(8):
        a = j*pi/4
        face = Mesh()
        face.box(-1.04,1.04,-2.51,-2.38,17.6,23.27,'wood',CREAM)
        face.box(-.72,.72,-2.55,-2.51,18.48,22.64,'metal',DARK)
        if not lod:
            for s in (-1,1):
                face.box(.78*s-.094,.78*s+.094,-2.68,-2.5,18.39,22.77,'wood',IVORY)
            for k in range(22):
                face.box(-.71,.71,-2.61,-2.55,18.57+.18*k,18.63+.18*k,'metal',SLATE)
        hall.add(face,(8.16,0,0),a)
    for z,r,h,col in [(18.22,2.85,.2,SLATE),(22.81,2.9,.23,IVORY),(23.14,3,.22,IVORY),(23.36,3.05,.11,SLATE)]:
        hall.tube((8.16,0,z),(8.16,0,z+h),r,n=8,color=col)
    hall.lathe([(2.26,23.47),(2.03,24.03),(1.57,24.5),(.87,24.79),(0,25.04)], 12 if lod else 32,
               center=(8.16,0),slot='metal',color='#d3b56e')
    hall.tube((8.16,0,24.86),(8.16,0,26.29),.091,.04,8,color=STONE)
    hall.tube((8.16,-.84,25.99),(8.16,.84,25.99),.067,n=6,color=STONE)
    m.add(hall,yaw=.051)
