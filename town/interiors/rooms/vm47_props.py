"""Number 47 movable pieces in local space, facing the foyer."""
import math

from lib import Mesh


def seat(m):
    def shell(x0, x1, y0, y1, radius, steps, profile, color,
              slot="weave", welt=None, crown=0):
        rings = []
        for z, inset, shift in profile:
            r = radius - inset
            corners = ((x1, y1, 1, 1), (x0, y1, -1, 1),
                       (x0, y0, -1, -1), (x1, y0, 1, -1))
            ring = []
            for corner, (x, y, sx, sy) in enumerate(corners):
                for step in range(steps):
                    a = math.pi / 2 * (corner + step / (steps-1))
                    dx = radius - r*abs(math.cos(a))
                    dy = radius - r*abs(math.sin(a))
                    ring.append((x-sx*dx, y+shift-sy*dy, z))
            rings.append(ring)

        smooth = slot == "weave"
        m.poly(rings[0][::-1], slot, color)
        for band, (lower, upper) in enumerate(zip(rings, rings[1:])):
            tint = "#712b2c" if band == welt else color
            for i in range(len(lower)):
                j = (i+1) % len(lower)
                m.poly([lower[i], lower[j], upper[j], upper[i]], slot, tint, smooth)
        top = rings[-1]
        if crown:
            center = ((x0+x1)/2, (y0+y1)/2, top[0][2]+crown)
            for i, point in enumerate(top):
                m.poly([center, point, top[(i+1) % len(top)]], slot, color, smooth)
        else:
            m.poly(top, slot, color, smooth)

    oatmeal = "#c4b39a"
    shell(-.443, .443, -.423, .400, .069, 3,
          ((.066,.024,0), (.102,0,0), (.319,0,0), (.356,.036,0)), oatmeal)
    for x in (-.350, .350):
        shell(x-.069, x+.069, -.346, .343, .029, 2,
              ((0,.009,0), (.013,0,0), (.109,.004,0)), "#302b27", "paint")
    for x in (-.387, .387):
        shell(x-.093, x+.093, -.45, .342, .076, 3,
              ((.247,.035,.014), (.322,0,0), (.615,0,0), (.667,.046,.012)),
              oatmeal)
    shell(-.454, .454, .246, .450, .087, 4,
          ((.275,.027,-.056), (.352,0,-.047), (.826,0,0), (.9,.057,0)),
          "#c8b79e")
    shell(-.311, .311, -.399, .252, .069, 3,
          ((.342,.036,0), (.372,.009,0), (.400,.003,0), (.406,0,0),
           (.449,.009,0), (.478,.047,0)), "#a4403d", welt=2, crown=.008)


def table(m):
    cream = "#eee4d0"
    brass = "#b18a50"

    # Cast pedestal with a broad foot and a gently flared stem.
    foot_z = 0.0
    foot_radius = 0.226
    pedestal_sides = 14
    pedestal = [
        (foot_radius, foot_z), (0.238, 0.024), (0.080, 0.166),
        (0.108, 0.425), (0.0, 0.425),
    ]
    m.lathe(pedestal, n=pedestal_sides, slot="paint", color=cream)
    angles = [math.tau * i / pedestal_sides for i in range(pedestal_sides)]
    m.poly([(foot_radius * math.cos(a), foot_radius * math.sin(a), foot_z)
            for a in reversed(angles)], "paint", cream)

    # Beveled slab seated over the top of the pedestal.
    sides = 20
    underside = 0.421
    surface = 0.46
    rim = (0.424, surface)
    m.lathe([(0.0, underside), (0.414, underside)], n=sides,
            slot="gloss", color=cream, smooth=False)
    m.lathe([(0.414, underside), (0.43, 0.449), rim], n=sides,
            slot="gloss", color=cream)

    # The brass occupies its own strip in the tabletop plane.
    outer_inlay = (0.397, surface)
    inner_inlay = (0.391, surface)
    m.lathe([rim, outer_inlay], n=sides, slot="gloss", color=cream, smooth=False)
    m.lathe([outer_inlay, inner_inlay], n=sides, slot="metal", color=brass, smooth=False)
    m.lathe([inner_inlay, (0.0, surface)], n=sides,
            slot="gloss", color=cream, smooth=False)


def sofa(m):
    oatmeal, deck, welt = '#cbbda7', '#b5a58f', '#b8a88f'

    def loft(mesh, bounds, radius, profile, color, seam=-1, crown=0):
        x0, x1, y0, y1 = bounds
        rings = []
        for z, inset, shift in profile:
            corners = ((x1-radius, y0+radius), (x1-radius, y1-radius),
                       (x0+radius, y1-radius), (x0+radius, y0+radius))
            ring = []
            for i, (x, y) in enumerate(corners):
                for j in range(3):
                    angle = (2*i - 2 + j) * math.pi / 4
                    r = radius - inset
                    ring.append((x+r*math.cos(angle), y+shift+r*math.sin(angle), z))
            rings.append(ring)
        mesh.poly(rings[0][::-1], 'weave', color)
        for k, (a, b) in enumerate(zip(rings, rings[1:])):
            for i in range(12):
                j = (i+1) % 12
                mesh.poly([a[i], a[j], b[j], b[i]], 'weave', welt if k == seam else color, True)
        top = rings[-1]
        if crown:
            tip = ((x0+x1)/2, (y0+y1)/2, top[0][2]+crown)
            for i in range(12):
                mesh.poly([top[i], top[(i+1) % 12], tip], 'weave', color, True)
        else:
            mesh.poly(top, 'weave', color)

    loft(m, (-.991, .991, -.443, .405), .062,
         ((.130, .026, 0), (.157, 0, 0), (.331, .012, 0)), deck)
    loft(m, (-.989, .989, .226, .46), .070,
         ((.267, .032, -.038), (.816, 0, 0), (.90, .034, 0)), deck)
    for a, b in ((-1.02, -.777), (.777, 1.02)):
        loft(m, (a, b, -.46, .383), .071,
             ((.152, .028, 0), (.594, 0, 0), (.648, .036, .018)), oatmeal)
    for x in (-.389, .389):
        loft(m, (x-.383, x+.383, -.448, .239), .062,
             ((.318, .029, 0), (.365, .002, 0), (.370, -.002, 0),
              (.375, 0, 0), (.469, .028, 0)), oatmeal, seam=2)
        loft(m, (x-.381, x+.381, .119, .400), .069,
             ((.406, .043, 0), (.482, 0, 0), (.765, 0, .053),
              (.857, .041, .063)), oatmeal)
    for x, yaw, color, crown in ((-.569, -13, '#582c34', .016), (.557, 14, '#4b354c', 0)):
        pillow = Mesh()
        loft(pillow, (-.181, .181, -.184, .184), .066,
             ((-.065, .044, 0), (-.023, .004, 0), (.020, 0, 0),
              (.062, .041, 0)), color, crown=crown)
        m.add(pillow, (x, .106, .628), yaw=yaw, tilt=77)
    for x in (-.832, .832):
        for y in (-.322, .305):
            m.tube((x, y, 0), (x, y, .154), .018, .027, n=7,
                   slot='paint', color='#191919')


def counter(m):
    # Recessed plinth, front backing and low stretcher on the teller side.
    m.box(-.774, .774, -.302, .346, 0, .146, 'paint', '#302522')
    m.box(-.768, .768, -.370, -.339, .131, .982, 'paint', '#593428')
    m.box(-.765, .765, .322, .362, .137, .209, 'grain', '#704634')

    # The side panels leave the working side open above the stretcher.
    for left, right in ((-.800, -.742), (.742, .800)):
        m.box(left, right, -.383, .386, .123, .984, 'grain', '#88523a')

    cherry = ('#965c42', '#9c6045', '#90563e', '#985b41', '#925840')
    for i in range(22):
        x = (i - 10.5) * .067
        outline = [
            (x - .026, -.399), (x - .018, -.408),
            (x + .018, -.408), (x + .026, -.399),
            (x + .026, -.358), (x - .026, -.358),
        ]
        m.prism(outline, .144, .986, 'grain', cherry[i % len(cherry)])

    # The satin cherry top has broad front bevels and a square rear edge.
    nosing = [
        (-.417, .978), (.430, .978), (.430, 1.030),
        (-.420, 1.030), (-.430, 1.020), (-.430, .991),
    ]
    m.run(nosing, -.825, .825, 'grain', '#a0684c')


def terminal(m):
    def corners(a, b, clip):
        return [(-a+clip, -b), (a-clip, -b), (a, -b+clip), (a, b-clip),
                (a-clip, b), (-a+clip, b), (-a, b-clip), (-a, -b+clip)]

    def deck(x, y, z, a, b, clip, pitch=0):
        return [(x+u, y+v, z+pitch*v) for u, v in corners(a, b, clip)]

    def loft(rings, coats, cap=None):
        m.poly(rings[0][::-1], 'paint', coats[0])
        for lower, upper, color in zip(rings, rings[1:], coats):
            for i in range(len(lower)):
                j = (i+1) % len(lower)
                m.poly([lower[i], lower[j], upper[j], upper[i]], 'paint', color)
        m.poly(rings[-1], *(cap or ('paint', coats[-1])))

    # Pedestal and tilted display housing
    loft([deck(-.18,.159,0,.191,.141,.037), deck(-.18,.159,.034,.176,.128,.033)], ['#292c2c'])
    loft([deck(-.18,.174,.026,.089,.069,.016), deck(-.18,.164,.080,.065,.050,.014),
          deck(-.18,.150,.211,.084,.046,.015)], ['#303334', '#272a2b'])
    def screen(u, v, depth):
        return (-.18+u, depth+.28*v, .285+v)
    housing = [(.220,.259,.107,.024), (.192,.300,.135,.022), (.087,.300,.135,.022),
               (.064,.283,.121,.017), (.071,.258,.101,.013)]
    loft([[screen(u,v,y) for u,v in corners(a,b,c)] for y,a,b,c in housing],
         ['#303334', '#242727', '#383c3c', '#191e1e'], ('glow', '#263b3a'))
    for left, right, bottom, top, color in [(-.219,.218,.058,.073,'#456363'),
            (-.215,.004,.015,.022,'#56736d'), (.094,.213,-.055,-.034,'#47675b')]:
        m.poly([screen(u,v,.070) for u,v in [(left,bottom), (right,bottom),
               (right,top), (left,top)]], 'glow', color)

    # Sloped keyboard with separate caps
    loft([deck(-.18,-.196,0,.217,.096,.021), deck(-.18,-.196,.013,.227,.104,.022),
          deck(-.18,-.196,.036,.215,.095,.022,.075)], ['#222526', '#343737'])
    rows = [[(-.336+i*.052,.021) for i in range(7)]] * 2
    rows.append([(-.336,.021), (-.205,.099), (-.075,.021), (-.024,.019)])
    for y, keys in zip((-.255,-.207,-.159), rows):
        z = .036+.075*(y+.196)
        for x, w in keys:
            m.box(x-w,x+w,y-.017,y+.017,z-.004,z+.009,'paint','#4a504e' if x > -.05 else '#383c3b')

    # Printer with recessed exit and a six-segment paper curl
    case = [(0,.113,.115,.014),(.018,.1225,.128,.018),(.124,.1225,.128,.018),(.145,.109,.113,.015)]
    printer = [deck(.3575,.136,z,a,b,c) for z,a,b,c in case]
    printer += [deck(.3575,.166,z,.091,.010,.005) for z in (.145,.131)]
    loft(printer, ['#212424','#303435','#383c3c','#303435','#171a1a'])
    m.flat(.385,.420,.064,.074,.146,'glow','#496456')
    curl = [[(x,.100+r*math.cos(t),.138+r*math.sin(t)) for x,r in
             ((.279,.065),(.436,.065),(.436,.067),(.279,.067))] for t in (i*.42 for i in range(7))]
    loft(curl, ['#d6d0bf']*6)


def gate(m):
    walnut, brass = '#342019', '#b58c4d'
    m.box(-.88,.88,-.027,.07,0,2.1,'grain',walnut)
    for x0,x1 in ((-.869,-.745),(.745,.869)):
        m.box(x0,x1,-.048,-.026,.012,2.088,'grain','#4a2d21',skip='b')
    for z0,z1 in ((.012,.105),(1.983,2.088)):
        m.box(-.744,.744,-.047,-.026,z0,z1,'grain','#4a2d21',skip='b')
    for x0,x1 in ((-.741,-.728),(.728,.741)):
        m.box(x0,x1,-.044,-.026,.106,1.982,'metal','#856538',skip='b')
    for z0,z1 in ((.292,.319),(1.851,1.878)):
        m.box(-.655,.655,-.052,-.026,z0,z1,'metal',brass,skip='b')
    m.box(-.724,.724,-.042,-.026,.108,.28,'metal','#776047',skip='b',b=.004)
    for i in range(-7,8):
        x = i*.087
        profile = [(x-.022,-.025),(x-.022,-.034),(x-.013,-.048),
                   (x+.013,-.048),(x+.022,-.034),(x+.022,-.025)]
        m.prism(profile,.315,1.855,'metal',brass if i%2 else '#c19a5c')
    m.box(.652,.724,-.054,-.026,.914,1.089,'metal','#947243',skip='b',b=.004)
    m.tube((.688,-.053,1.022),(.688,-.065,1.022),.027,.023,12,'metal',brass,caps='b')
    m.box(.685,.691,-.066,-.0649,1.010,1.032,'paint','#211b18',skip='b')
    seal = Mesh()
    for profile,slot,color in (
        ([(.224,.044),(.224,.056),(.213,.067),(.193,.067)],'metal',brass),
        ([(.193,.067),(.182,.068)],'glow','#76f0d3'),
        ([(.182,.068),(.174,.059),(0,.059)],'gloss','#102923'),
    ):
        seal.lathe(profile,32,slot=slot,color=color,smooth=False)
    m.add(seal,at=(0,0,1.397),tilt=90)
    for x in (-.091,0,.091):
        spring = 1.426 + (.018 if x == 0 else 0)
        for i in range(6):
            a,b = i*math.pi/6,(i+1)*math.pi/6
            m.poly([(x+r*math.cos(t),-.070,spring+r*math.sin(t))
                    for r,t in ((.032,a),(.032,b),(.022,b),(.022,a))],
                   'glow','#acf9e5')
        for dx in (-.027,.027):
            m.poly([(x+dx+u,-.070,z) for u,z in
                    ((-.005,1.343),(.005,1.343),(.005,spring),(-.005,spring))],
                   'glow','#acf9e5')
    m.box(-.133,.133,-.064,-.058,1.322,1.332,'metal',brass,skip='b')
    m.poly([(0,-.070,1.502),(.019,-.070,1.526),(0,-.070,1.550),
            (-.019,-.070,1.526)],'glow','#acf9e5')


def dial(m):
    def join(back, front, slot, color, smooth=False):
        for i in range(len(back)):
            j = (i + 1) % len(back)
            m.poly((back[i], back[j], front[j], front[i]), slot, color, smooth)

    petrol = "#123a3e"
    angles = [math.pi / 2 * (q + i / steps)
              for q, steps in enumerate((16, 16, 16, 15)) for i in range(steps)]
    circle = [(math.cos(a), math.sin(a)) for a in angles]
    # Turned rim, recessed enamel and a flush brass inlay.
    profile = ((1.730, .100), (1.790, .048), (1.790, -.037),
               (1.784, -.057), (1.750, -.078), (1.649, -.078), (1.614, -.052), (1.161, -.052), (1.133, -.052))
    rings = [[(r * x, y, r * z) for x, z in circle] for r, y in profile]
    finishes = (("metal", "#906b37", True), ("metal", "#79572e", True),
                ("metal", "#aa8047", True), ("metal", "#cba362", True),
                ("metal", "#b88b49", False),
                ("metal", "#a3773f", False), ("gloss", petrol, False),
                ("metal", "#c5a167", False))
    for back, front, finish in zip(rings, rings[1:], finishes):
        join(back, front, *finish)
    for i in range(len(circle)):
        j = (i + 1) % len(circle)
        m.poly(((0, .100, 0), rings[0][j], rings[0][i]), "metal", "#79572e")
        m.poly(((0, -.052, 0), rings[-1][i], rings[-1][j]), "gloss", petrol)

    for hour in range(12):
        a = math.pi / 2 - hour * math.tau / 12
        c, s = math.cos(a), math.sin(a)
        cardinal = hour % 3 == 0
        half_length = .178 if cardinal else .151
        half_width = .058 if cardinal else .049
        baton = []
        for y, inset in ((-.047, 0), (-.083, 0), (-.100, .010)):
            edge = []
            radius = .018 - inset
            for q, (u_sign, v_sign) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                for k in range(3):
                    corner = (2 * q + k) * math.pi / 4
                    u = 1.401 + u_sign * (half_length - .018) + radius * math.cos(corner)
                    v = v_sign * (half_width - .018) + radius * math.sin(corner)
                    edge.append((u * c - v * s, y, u * s + v * c))
            baton.append(edge)
        join(baton[0], baton[1], "gloss", "#bacac5", True)
        join(baton[1], baton[2], "gloss", "#dee8df", True)
        m.poly(baton[0][::-1], "gloss", "#bacac5")
        m.poly(baton[2], "gloss", "#ecf0df")


def hands(m):
    bronze, edge, ridge, dark = "#8d6039", "#b88750", "#c89a60", "#60432d"
    # Clockwise from twelve, with stations of reach, half-width and relief.
    hand_specs = (
        (149.5, -.017, ((-.330, .017, .017), (-.282, .071, .022), (-.211, .080, .026),
                       (-.080, .042, .024), (.176, .043, .022), (.398, .074, .029),
                       (.594, .090, .031), (.737, .061, .025), (.982, .003, .016))),
        (-6, -.058, ((-.365, .012, .016), (-.310, .047, .020), (-.225, .050, .023),
                     (-.095, .031, .023), (.190, .028, .021), (.596, .037, .024),
                     (.918, .057, .027), (1.076, .046, .024), (1.419, .0025, .016))),
    )
    for angle, back, stations in hand_specs:
        angle = math.radians(angle)
        sine, cosine = math.sin(angle), math.cos(angle)
        rings = []
        for reach, width, depth in stations:
            section = ((-1, -.008), (-.62, -depth), (-.13, -depth-.007),
                       (.13, -depth-.007), (.62, -depth), (1, -.008),
                       (.74, 0), (-.74, 0))
            rings.append([(reach*sine + u*width*cosine, back+y,
                           reach*cosine - u*width*sine) for u, y in section])
        colors = (edge, bronze, ridge, bronze, edge, dark, dark, dark)
        for a, b in zip(rings, rings[1:]):
            for j, color in enumerate(colors):
                k = (j+1) % 8
                m.poly((a[j], a[k], b[k], b[j]), "metal", color)
        m.poly(rings[0][::-1], "metal", dark)
        m.poly(rings[-1], "metal", edge)

    profile = ((.109, 0), (.143, -.019), (.143, -.034), (.112, -.052),
               (.112, -.076), (.124, -.091), (.059, -.120))
    angles = [math.tau*j/25 for j in range(25)]
    rings = [[(r*math.cos(a), y, r*math.sin(a)) for a in angles] for r, y in profile]
    bands = (edge, bronze, edge, dark, bronze, ridge)
    for a, b, color in zip(rings, rings[1:], bands):
        for j in range(25):
            k = (j+1) % 25
            m.poly((a[j], a[k], b[k], b[j]), "metal", color, smooth=True)
    for j in range(25):
        k = (j+1) % 25
        m.poly(((0, 0, 0), rings[0][k], rings[0][j]), "metal", dark)
        m.poly(((0, -.120, 0), rings[-1][j], rings[-1][k]), "metal", edge)


def cap(m):
    # Radius and Y from the rear rim to the raised enamel cartouche.
    profile = (
        (.142, 0, 24), (.154, -.007, 24), (.16, -.017, 24),
        (.16, -.043, 24), (.153, -.052, 24), (.143, -.052, 24),
        (.137, -.098, 24), (.119, -.130, 24), (.075, -.146, 12),
        (.050, -.16, 3),
    )
    brass = ('#8b693c', '#c09959', '#ad8147', '#c29a57', '#e2ba71')
    enamel = ('#17483a', '#205744', '#28644d', '#337657')
    rings = []
    for radius, y, count in profile:
        angles = (math.pi / 2 + math.tau * i / count for i in range(count))
        rings.append([(radius * math.cos(a), y, radius * math.sin(a))
                      for a in angles])

    m.poly(rings[0][::-1], 'metal', brass[0])
    for band, (outer, inner) in enumerate(zip(rings, rings[1:])):
        count = len(inner)
        step = len(outer) // count
        for j, tip in enumerate(inner):
            next_tip = inner[(j + 1) % count]
            if band < len(brass):
                slot, color = 'metal', brass[band]
            elif band == 8:
                slot, color = 'metal', '#bf9657'
            else:
                vein = math.cos(math.tau * 5 * (j + .5) / count + .6 * band)
                slot, color = 'gloss', enamel[int(2 + 1.9 * vein)]

            start = j * step
            if step == 1:
                m.poly([outer[j], outer[(j + 1) % count], next_tip, tip],
                       slot, color, smooth=band != 4)
                continue

            # Fan each wider span around its midpoint to keep the bevel symmetric.
            mid = start + step // 2
            m.poly([outer[mid], next_tip, tip], slot, color, smooth=band == 7)
            for i in range(start, start + step):
                corner = tip if i < mid else next_tip
                m.poly([outer[i], outer[(i + 1) % len(outer)], corner],
                       slot, color, smooth=band == 7)

    m.poly(rings[-1], 'gloss', '#215943')


def tray(m):
    # Counterclockwise perimeter with a lowered lip at each pull.
    quarter = [(1, 0, .032), (.999, .22, .025), (.995, .52, .010),
               (.982, .77, 0), (.941, .92, 0), (.853, .988, 0), (0, 1, 0)]
    outline = (quarter[:-1] + [(-x, y, d) for x, y, d in quarter[:0:-1]]
               + [(-x, -y, d) for x, y, d in quarter[:-1]]
               + [(x, -y, d) for x, y, d in quarter[:0:-1]])
    profile = [(.408, .259, 0, 0), (.424, .275, .014, 0),
               (.431, .280, .120, 1), (.407, .256, .120, 1),
               (.385, .234, .044, 0), (.369, .218, .033, 0)]
    rings = [[(x * rx, y * ry, z - d * scoop) for x, y, d in outline]
             for rx, ry, z, scoop in profile]
    bands = [('paint', '#24272b', False), ('paint', '#303439', True),
             ('paint', '#42464b', False), ('paint', '#303439', True),
             ('weave', '#454942', False)]
    m.poly(rings[0][::-1], 'paint', '#24272b')
    for lower, upper, finish in zip(rings, rings[1:], bands):
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            m.poly([lower[i], lower[j], upper[j], upper[i]], *finish)
    m.poly(rings[-1], 'weave', '#55594f')

    # Mitered pulls with wider shoulders and roots set into the shell.
    sections = [((.411, -.129), (.411, -.156), .063, .090),
                ((.476, -.098), (.500, -.119), .076, .103),
                ((.476, .098), (.500, .119), .076, .103),
                ((.411, .129), (.411, .156), .063, .090)]
    for side in (1, -1):
        pull = [[(side * x, y, z) for (x, y), z in
                 ((inner, low), (outer, low), (outer, high), (inner, high))]
                for inner, outer, low, high in sections]
        faces = [pull[0], pull[-1][::-1]]
        for start, end in zip(pull, pull[1:]):
            for i in range(4):
                j = (i + 1) % 4
                faces.append([start[i], end[i], end[j], start[j]])
        for face in faces:
            m.poly(face[::side], 'metal', '#bb914e')


def bundle(m):
    outline = (
        (-.098, -.050), (-.034, -.050), (.035, -.050), (.098, -.050),
        (.105, -.043), (.105, .043), (.098, .050), (.035, .050),
        (-.034, .050), (-.098, .050), (-.105, .043), (-.105, -.043),
    )
    profile = ((0, .974), (.005, 1), (.034, .990), (.043, .996))
    rings = [[(x * scale, y * scale, z) for x, y in outline]
             for z, scale in profile]

    # Wrap the band through the same faces as the paper edges.
    for lower, upper, paper in zip(rings, rings[1:], (
        "#78836e", "#a4ae95", "#909c83",
    )):
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            color = {1: "#d8b75f", 7: "#cfab55"}.get(i, paper)
            m.poly([lower[i], lower[j], upper[j], upper[i]], "paint", color)

    bottom, top = rings[0], rings[-1]
    for panel in ((8, 9, 10, 11, 0, 1), (2, 3, 4, 5, 6, 7)):
        m.poly([bottom[i] for i in reversed(panel)], "paint", "#8e9a81")
        m.poly([top[i] for i in panel], "paint", "#b4bda3")
    band = (1, 2, 7, 8)
    m.poly([bottom[i] for i in reversed(band)], "paint", "#c9a654")

    # Set the abstract ink mark into the band surface.
    a, b, c, d = (top[i] for i in band)
    z = a[2]
    p, q, r = (-.013, -.019, z), (.017, -.019, z), (.003, .022, z)
    for face in ((a, b, q, p), (b, c, r, q), (c, d, r), (d, a, p, r)):
        m.poly(face, "paint", "#ebcf7d")
    m.poly((p, q, r), "paint", "#b68b43")


def duffel(m):
    navy, binding, ochre = '#192942', '#101c2e', '#ad783a'
    # Cross-sections from the loaded belly to the rounded end panels.
    half = [(0, .240, .238), (.201, .236, .234), (.247, .232, .231),
            (.334, .218, .223), (.394, .195, .204), (.438, .163, .178),
            (.453, .135, .150), (.460, .104, .114)]
    sections = [(-x, w, h) for x, w, h in half[:0:-1]] + half
    sides, mid = 24, .221
    def signed_power(v):
        return math.copysign(abs(v)**.84, v)
    angles = [math.tau * j / sides for j in range(sides)]
    rings = [[(x, w * signed_power(math.cos(a)),
               max(0, mid + h * signed_power(math.sin(a)))) for a in angles]
             for x, w, h in sections]
    for left, right in zip(rings, rings[1:]):
        x0, x1 = left[0][0], right[0][0]
        stripe = .201 < abs((x0 + x1) / 2) < .247
        for j in range(sides):
            k = (j + 1) % sides
            panel = binding if 15 <= j < 21 or abs(x0 + x1) > .88 else navy
            color = ochre if stripe else panel
            uv = [(x0 * 3, j / 6), (x0 * 3, (j + 1) / 6),
                  (x1 * 3, (j + 1) / 6), (x1 * 3, j / 6)]
            m.poly([left[j], left[k], right[k], right[j]], 'weave', color, True, uv)
    m.poly(rings[0][::-1], 'weave', '#21334c')
    m.poly(rings[-1], 'weave', '#21334c')

    shoulder = [(-.229, .366), (-.220, .450), (-.173, .527),
                (-.115, .546), (-.058, .527)]
    grip = shoulder + [(0, .507)] + [(-x, z) for x, z in reversed(shoulder)]
    for y in (-.172, .172):
        m.pipe([(x, y, z) for x, z in grip], .014, 8, 'weave', '#253650')

    track = [(x, 0, mid + h + .003) for x, _, h in sections if abs(x) in (0, .247, .334, .394)]
    m.pipe(track, .009, 6, 'metal', '#62686e')
    for x, n in ((-.087, 8), (.087, 9)):
        m.box(x - .009, x + .009, -.015, .011, .457, .475, 'metal', '#665641')
        pull = []
        for rx, ry, lift in ((.016, .025, 0), (.008, .016, 0),
                             (.016, .025, .005), (.008, .016, .005)):
            pull.append([(x + rx * math.cos(a) - 4 * x * ry * math.sin(a),
                          -.033 + ry * math.sin(a), .464 + lift + .003 * math.sin(a))
                         for a in (math.tau * j / n for j in range(n))])
        for j in range(n):
            k = (j + 1) % n
            for a, b in ((0, 2), (3, 1), (2, 3), (1, 0)):
                m.poly([pull[a][j], pull[a][k], pull[b][k], pull[b][j]], 'metal', '#b38b53')


def ticket(m):
    left = [(-.046 - .017 * (1 - i / 7), .0014 * (1 - i / 7)**2) for i in range(7)]
    right = [(.044 + .019 * (i / 12), .0092 * (i / 12)**2) for i in range(13)]
    sections = left + [(-.046, 0)] + right
    ivory, back, edge, ink = "#f4e9ce", "#e5d6b5", "#dcceaf", "#782b40"
    def face(points, color):
        m.poly(points, "paint", color)
    def section(x, z, w):
        return [(x, -w, z), (x, w, z), (x, -w, z + .00036), (x, w, z + .00036)]
    rims = [section(x, z, .0389 if i in (0, 20) else .040)
            for i, (x, z) in enumerate(sections)]
    for (a, b, c, d), (e, f, g, h) in zip(rims, rims[1:]):
        m.poly([c, g, h, d], "paint", ivory, smooth=True)
        face([b, f, e, a], back)
        face([a, e, g, c], edge)
        face([f, b, d, h], edge)
    a, b, c, d = rims[0]
    face([b, a, c, d], edge)
    a, b, c, d = rims[-1]
    face([a, b, d, c], edge)
    def print_quad(points, z_left=0, z_right=0):
        face([(x, y, .00040 + z) for (x, y), z in
              zip(points, (z_left, z_right, z_right, z_left))], ink)
    def rule(x0, x1, y0, y1, z0=0, z1=0):
        print_quad([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    for y in (-.033, .031):
        rule(-.044, -.038, y, y + .0018)
        rule(-.035, .035, y, y + .0018)
        for (x0, z0), (x1, z1) in zip(sections[2:5], sections[3:6]):
            rule(x0, x1, y, y + .0018, z0, z1)
    (x0, z0), (x1, z1) = sections[6:8]
    rule(x0, x1, -.027, .027, z0, z1)
    rule(-.035, -.004, -.009, -.002)
    rule(-.015, -.008, -.024, -.009)
    rule(-.015, -.008, -.002, .020)
    print_quad([(-.015, .020), (-.008, .020), (-.009, .024), (-.014, .024)])
    print_quad([(-.035, -.002), (-.027, -.002), (-.019, .024), (-.027, .024)])
    outer = [(.014, -.024), (.025, -.024), (.033, -.016), (.033, -.004),
             (.025, .004), (.014, .004), (.006, -.004), (.006, -.016)]
    inner = [(.017, -.017), (.022, -.017), (.026, -.013), (.026, -.007),
             (.022, -.003), (.017, -.003), (.013, -.007), (.013, -.013)]
    for i in range(8):
        print_quad([outer[i - 1], outer[i], inner[i], inner[i - 1]])
    hook = [(outer[6], outer[5]), ((.006, .012), (.014, .012)),
            ((.010, .020), (.020, .014)), ((.019, .024), (.022, .017)),
            ((.029, .024), (.029, .017))]
    for (a, b), (c, d) in zip(hook, hook[1:]):
        print_quad([a, b, d, c])
