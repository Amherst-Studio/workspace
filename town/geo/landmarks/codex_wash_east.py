"""Town line washes. Load with lib/landmark.py. Axes in frame() are u across
the exit and v upstream. All heights relative to the record ground datum.
Motion corridors and integration limits are documented alongside this source.
"""
from math import atan2, cos, sin, pi, hypot
from mesh import Mesh
from letters import sign, signband

NAME = "Town line washes"
TUNNEL, NORTH, SQUARE = IDS = ["toa-16729", "toa-16749", "toa-16737"]

# u centre, throat width, lintel z before equipment, confidence in position
LANES = {
    TUNNEL: [(1.88, 3.46, 2.86, "high")],
    NORTH: [(-9.45, 4.05, 3.39, "low"), (-4.93, 4.02, 3.39, "low"),
            (4.85, 4.02, 3.39, "medium"), (9.44, 4.08, 3.39, "medium")],
    SQUARE: [(-1.38, 3.20, 3.58, "medium"), (2.96, 3.20, 3.58, "medium")],
}
SAND = "#eadac1"
GOLD = "#eedfca"
CAP = "#35322d"
MILK = "#fffefa"
DARK = "#26292a"
STEEL = "#80888a"
BLUE = "#103787"
INK = "#1c2130"
GLASS = "#344550"
LEMON = "#f5c633"
GREY = "#a9a597"
STONE = "#dbc099"
BASE = -1.18


def frame(b):
    a, d = b["ring"][:2]
    if b["id"] != TUNNEL:
        a, d = d, a
    yaw = atan2(d[1]-a[1], d[0]-a[0])
    c, s = cos(yaw), sin(yaw)
    return yaw, [(c*x+s*y, c*y-s*x) for x, y in b["ring"]]


def slab(m, ring, lo, hi, slot, tint):
    """Vertical extrusion, supplied CCW in plan."""
    for a, b in zip(ring, ring[1:]+ring[:1]):
        m.poly([(*a, lo), (*b, lo), (*b, hi), (*a, hi)], slot, tint)
    m.poly([(*p, hi) for p in ring], slot, tint)
    m.poly([(*p, lo) for p in reversed(ring)], slot, tint)


def wall(m, left, right, front, back, head, tint, slot="clapboard"):
    m.box(left, right, front, back, BASE, -.15, "concrete", GREY, "du")
    m.box(left, right, front, back, -.15, head, slot, tint, "du")


def trim(m, x, y, z, w, h, color, depth=.06):
    m.box(x-w/2, x+w/2, y-depth, y, z, z+h, "paint", color, "b")


def roundel(m, x, y, z, rad, color, face):
    m.tube((x,y,z), (x,y-.037,z), rad, n=20, color=color)
    m.tube((x,y-.037,z), (x,y-.049,z), rad*.87, n=20, color=face)


def leaf_detail(m, x, y, z, tint):
    trim(m, x, y-.048, z+.06, .925, .16, STEEL if tint != SAND else GOLD, .01)
    trim(m, x+.348, y-.048, z+.87, .084, .32, CAP, .016)
    trim(m, x, y-.048, z+1.98, .25, .07, CAP, .053)
    for h in (.91, 1.14):
        m.tube((x+.35,y-.064,z+h), (x+.35,y-.132,z+h), .02, slot="metal", color=STEEL)
    m.tube((x+.35,y-.132,z+.898), (x+.35,y-.132,z+1.151), .017, slot="metal", color=STEEL)
    m.tube((x+.35,y-.064,z+1.236), (x+.35,y-.08,z+1.236), .022, slot="metal", color=STEEL)
    for h in (.35, 1.04, 1.83):
        trim(m, x-.455, y-.048, z+h, .046, .135, STEEL, .023)


def sconce(m, x, y, z, classic=False):
    trim(m, x, y, z-.115, .15, .27, CAP, .085)
    if classic:
        trim(m, x, y-.085, z+.044, .076, .058, DARK, .21)
        m.lathe([(.025,z-.34),(.126,z-.2),(.15,z-.18),(.15,z-.15),(.112,z-.13)],
                8, (x,y-.27), color=DARK)
        m.lathe([(.1,z-.15),(.136,z+.091)],8,(x,y-.27),slot="lit_glass",color="#fceac5")
        m.lathe([(.177,z+.09),(.171,z+.14),(.064,z+.238),(.028,z+.25),(.02,z+.32)],
                8, (x,y-.27), color=DARK)
        for dx, dy in ((.075,.077),(-.075,.077),(.075,-.077),(-.075,-.077)):
            m.tube((x+dx,y-.27+dy,z-.15), (x+1.32*dx,y-.27+1.32*dy,z+.106), .013, n=6, color=DARK)
    else:
        trim(m, x, y-.085, z, .37, .16, CAP, .16)
        m.box(x-.153, x+.153, y-.226, y-.088, z-.068, z, "lit_glass", "#fff1bc", "u")


def panel(m, x, y, z, width, height):
    trim(m, x, y, z, width, height, CAP, .075)
    trim(m, x, y-.075, z+.04, width-.08, height-.08, STEEL, .018)
    for j in range(6):
        trim(m, x, y-.094, z+.11+j*.058, width-.15, .023, DARK, .024)
    trim(m, x+width*.34, y-.094, z+height*.68, .052, .125, DARK, .03)


def downpipe(m, x, y):
    trim(m, x, y, .16, .123, 4.64, GOLD, .146)
    for z in (.42, 2.31, 4.2):
        trim(m, x, y, z, .155, .055, CAP, .165)
    trim(m, x, y, 4.8, .27, .18, CAP, .187)
    m.tube((x,y-.073,.16), (x,y-.277,.032), .067, n=8, slot="metal", color=CAP)


def sidework(m, lod, key, left, right, front, back):
    if lod:
        return
    for signum, wall_x in ((1,right),(-1,left)):
        side = Mesh()
        low, high = sorted((front*signum, back*signum))
        if key != NORTH:
            # Recessed service louvre with independent cill and folded blades.
            x = -3.5 if key == TUNNEL else 1.42
            if signum < 0:
                x = low+2.44
            trim(side,x,0,1.87,1.27,.81,CAP,.041)
            trim(side,x,-.041,1.96,1.1,.63,DARK,.024)
            for i in range(8):
                z = 1.96+.078*i
                side.extrude([(-.065,z+.065),(-.14,z+.025),(-.14,z),(-.065,z+.04)],
                             x-.55,x+.55,"metal",STEEL)
            trim(side,x,0,1.81,1.36,.06,GOLD,.16)
            for dx in (-.589,.589):
                trim(side,x+dx,-.041,1.9,.063,.76,GOLD,.052)
            panel(side,x-.81 if key == SQUARE else x-1.34,0,.75,.53,.72)
            sconce(side, low+1.43,0,2.96)
            if key == TUNNEL:
                sconce(side, high-2.51,0,3.12)
                for a in (low+.52, high-1.05):
                    downpipe(side,a,0)
                for a in (low+.16, -6.72, 0, 6.72, high-.16):
                    trim(side,a,0,-.51,.087,4.14,GOLD,.043)
                if signum == 1:
                    for a in (3.3, 4.15):
                        panel(side,a,0,1.04,.62,1.09)
                        side.tube((a,-.037,-.15),(a,-.037,1.04),.037,slot="metal",color=STEEL)
            else:
                trim(side, high-.33,0,-.42,.18,4.33,GOLD,.093)
                trim(side, low+.28,0,-.39,.18,4.30,GOLD,.093)
        else:
            sconce(side, 2.91 if signum > 0 else -3.21,0,2.95)
            for a in (low+.14, high-.14):
                trim(side, a,0,-.42,.101,4.15,GOLD,.031)
            trim(side,0,0,-.38,high-low-.5,.71,"#958566",.021)
            if signum < 0:
                panel(side, 1.67,0,.9,.45,.73)
        m.add(side,(wall_x,0,0),signum*pi/2)


def bay_detail(m, key, lod, front, back):
    """Guide equipment is outboard of the listed throat. No floor or collision lid."""
    for j,(u,w,h,_) in enumerate(LANES[key]):
        tint = DARK if key == TUNNEL else CAP if key == NORTH else GOLD
        for s in (-1,1):
            x = u+s*(w/2+.055)
            for y in (front,back):
                m.box(x-.053,x+.053,y-.077 if y==front else y,y if y==front else y+.077,-.29,h,"paint",tint,"b" if y==front else "f")
        if lod:
            continue
        stations = (-12,-7,-1,4.6,10.7) if key==TUNNEL else (-2.7,2.45)
        for i,v in enumerate(stations):
            m.box(u-w/2+.035,u+w/2-.035,v-.081,v+.081,h-.067,h,"metal",CAP,"u")
            m.box(u-.62,u+.62,v-.069,v+.069,h-.12,h-.067,"lit_glass","#f8eac2","u")
        for s in (-1,1):
            # Shallow interior panels and vertical steel guides.
            a = u+s*w/2
            m.box(a-s*.035,a,front+.29,back-.24,.01,h-.16,"block","#847867")
            for i,v in enumerate(stations):
                x = a-s*.066
                m.box(x-.03,x+.03,v-.068,v+.068,-.28,h-.07,"metal",STEEL,"d")
                m.box(x-.04,x+.04,v-.094,v+.094,-.31,.34,"paint",LEMON,"d")
            if key == TUNNEL:
                for i,v in enumerate((-9.6,-4,2.25,8.02)):
                    x = a-s*.067
                    m.tube((x,v,.41),(x,v,h-.176),.052,n=8,slot="metal",color=STEEL)
                    for z in (.61,.94,1.29,1.68,2.04):
                        m.tube((x,v,z),(x-.073*s,v+.04,z-.043),.033,.021,n=6,color=BLUE)
            elif key == NORTH and s == (1 if j%2==0 else -1):
                x = a-s*.087
                m.box(x-.05,x+.05,-.32,.32,1.08,1.79,"paint","#234060")
                # Hose loop on the wall. Small flags distinguish the controls.
                def hose(i, k):
                    t, phi = i*pi/8, k*pi/3
                    return (a-s*.117+.021*sin(phi),
                            1.31+(.32+.021*cos(phi))*cos(t),
                            1.49+(.75+.021*cos(phi))*sin(t))
                for i in range(16):
                    for k in range(6):
                        m.poly([hose(i,k), hose(i+1,k), hose(i+1,k+1), hose(i,k+1)],
                               "paint", DARK, True)
                trim_y = .94 if j % 2 == 0 else 1.23
                m.box(min(a-s*.018,a-s*.123),max(a-s*.018,a-s*.123),.815,.862,trim_y,trim_y+.083,"metal",STEEL)
                m.box(min(a-s*.018,a-s*.126),max(a-s*.018,a-s*.126),1.265,1.355,2.18,2.26,"metal",STEEL)
                m.tube((a-s*.12,.83,.87),(a-s*.12,.83,2.25),.022,n=6,slot="metal",color=STEEL)
                m.tube((a-s*.12,.83,.96),(a-s*.12,.83,1.34),.039,n=6,color=BLUE)
        for y in (front-.06,back+.06):
            m.box(u-w/2,u+w/2,y-.052,y+.052,h,h+.093,"metal",tint)
        if key != TUNNEL:
            for x in (u-w/2-.119,u+w/2+.119):
                m.box(x-.066,x+.066,back-.016,back+.094,.71,.92,"paint",CAP,"f")
                m.box(x-.044,x+.044,back+.094,back+.113,.74,.88,"paint",LEMON,"f")


def service(m, lod, x, y, z, tint):
    """Steel staff leaf at the back of a three-sided reveal."""
    if not lod:
        leaf_detail(m,x,y,z,tint)
    trim(m, x, y, z, 1.06, 2.19, CAP, .025)
    trim(m, x, y-.025, z+.02, .94, 2.08, tint, .022)
    for a in (x-.505, x+.505):
        trim(m, a, y, z+.009, .09, 2.151, GOLD, .151)
    trim(m, x, y, z+2.16, 1.1, .105, GOLD, .155)
    m.box(x-.54, x+.54, y-.175, y, z-.115, z, "concrete", GREY, "b")


def vent(m, lod, x, y, base, w, d, high):
    m.box(x-w*.52, x+w*.52, y-d*.52, y+d*.52, base, base+.19, "metal", CAP, "d")
    m.box(x-w/2, x+w/2, y-d/2, y+d/2, base+.19, high-.07, "metal_panel", STEEL, "du")
    m.box(x-w*.55, x+w*.55, y-d*.55, y+d*.55, high-.07, high, "paint", "#dad7c7")
    if not lod and high-base > .42:
        trim(m, x, y-d*.5, base+.24, w*.74, high-base-.38, DARK, .015)
        for i in range(4):
            trim(m, x, y-d*.5-.015, base+.24+(i+.5)*(high-base-.38)/4, w*.73, .021, STEEL, .035)


def lane_walls(m, key, lod, left, right, front, back, top, tint, slot):
    start = left
    for x, width, h, _ in LANES[key]:
        a, d = x-width/2, x+width/2
        wall(m, start, a, front, back, top, tint, slot)
        m.box(a, d, front, back, h, top, slot, tint, "lru")
        start = d
    wall(m, start, right, front, back, top, tint, slot)


def wing(m, lod, x, side):
    # Flared returns with a rolled outer end. Profile in distance from exit and height.
    a = Mesh()
    curve = [(-2.65, 3.26), (-2.61, 3.45), (-2.50, 3.60), (-2.31, 3.69), (-2.15, 3.71)]
    prof = [(-2.65, BASE)] + curve + [(.14, 3.71), (.14, BASE)]
    a.extrude(prof, -.37, .37, "clapboard", SAND)
    a.extrude(curve + [(.14, 3.71), (.14, 3.79), (-2.2, 3.79),
                       (-2.39, 3.75), (-2.59, 3.63), (-2.70, 3.46), (-2.74, 3.26)],
              -.412, .412, "paint", GOLD)
    if not lod:
        # Shallow diagonal joints on the inside of the flared return.
        face = -.37*side
        for j in range(27):
            k = -.35+j*.228
            p, q = max(-2.63, -k), min(-.03, 3.27-k)
            if q > p+.06:
                a.tube((face,p,p+k),(face,q,q+k),.008,n=5,color="#c1a77e")
    m.add(a, (x, -14.49, 0), side*.435)


def tunnel(m, lod, r):
    left, right = -5.68, 5.53
    front, back = -14.492, 13.977
    lane_walls(m, TUNNEL, lod, left, right, front, back, 3.63, SAND, "clapboard")
    # Keep the surveyed NE finger below the lower inlet hood.
    slab(m, [(r[4][0], back), (right, back), r[2], r[3]], BASE, 3.36, "clapboard", SAND)
    main = [r[0], r[1], (right, back), r[5]]
    slab(m, main, 3.63, 4.935, "metal_panel", GOLD)
    slab(m, main, 4.935, 4.965, "roof_membrane", "#e9e8e3")
    for a, d in ((left, left+.16), (right-.16, right)):
        m.box(a, d, front-.025, back+.025, 4.91, 5.21, "metal_panel", GOLD, "d")
        m.box(a-.035, d+.035, front, back, 5.21, 5.29, "paint", CAP)
    m.box(left-.018, right+.018, front-.53, front, 3.70, 5.15, "metal_panel", GOLD)
    m.box(left-.04, right+.04, front-.57, front+.03, 5.15, 5.302, "paint", CAP)
    m.box(left-.1, right+.1, front-.69, front, 3.61, 3.70, "paint", GOLD)
    name = Mesh()
    sign(name, "Car Wash", 0, 0, 0, 1.04, depth=.17, color=MILK, lod=lod)
    # Dark sides give depth to the individual white faces.
    name.f = [(idx, sl, CAP if len(idx)==4 else col, smooth)
              for idx, sl, col, smooth in name.f] if not lod else name.f
    m.add(name, (.37, front-.53, 3.82), scale=(1.09, 1, 1))
    m.box(left+.16, right-.16, back-.16, back+.015, 4.94, 5.20, "metal_panel", GOLD, "d")
    m.box(left+.16, right-.16, back-.19, back+.04, 5.20, 5.28, "paint", CAP)
    if not lod:
        for x in (.65,3.10):
            roundel(m,x,front-.16,3.23,.22,"#bfcbdf",BLUE)
            sign(m,"Exit",x,front-.209,3.18,.095,color=MILK,lod=lod)
        sconce(m,6.24,-16.99,2.69,True)
        # Anchor at the front of the canted east return.
        m.box(6.16,6.32,-16.99,-16.74,2.585,2.805,"paint",CAP)
        trim(m,-2.27,front,.93,.05,.12,CAP,.04)
        trim(m,-3.9,front,.54,1.20,.06,STEEL,.083)
        # Low conduit beneath the service area.
        for a in (-4.44,-3.35):
            m.tube((a,front-.062,-.08),(a,front-.062,.54),.025,color=STEEL)
    sidework(m,lod,TUNNEL,left,right,front,back)
    bay_detail(m,TUNNEL,lod,front,back)
    for x, side in ((-5.28, -1), (5.13, 1)):
        wing(m, lod, x, side)
    trim(m, 1.88, front, 2.878, 3.61, .76, BLUE, .16)
    sign(m, "Clean Car Exit", 1.88, front-.16, 3.12, .205, color=MILK, lod=lod)
    service(m, lod, -1.48, front, .35, SAND)
    m.extrude([(front-2.25, -.19), (front-.18, -.19), (front-.18, .35),
               (front-2.25, .19)], -2.04, -.92, "concrete", GREY)
    # Canopy and secondary shutter on the north elevation.
    m.box(-1.49, 4.96, back, 20.31, 3.36, 3.66, "metal_panel", GOLD)
    m.box(-1.55, 5.02, back, 20.37, 3.66, 3.765, "roof_membrane", "#757778")
    for x in (-.94, 4.44):
        m.box(x-.11, x+.11, 19.62, 19.84, BASE, 3.36, "metal", CAP, "du")
    approach = Mesh()
    trim(approach, 2.48, 0, .25, 3.23, 2.98, "#737878", .079)
    trim(approach, -1.88, 0, 2.876, 3.74, .55, BLUE, .1)
    sign(approach, "Wash", -1.88, -.1, 2.99, .30, color=MILK, lod=lod)
    if not lod:
        for i in range(16):
            trim(approach, 2.48, -.079, .33+i*.181, 3.18, .024, "#565953", .02)
        trim(approach,2.48,-.079,3.23,3.5,.18,BLUE,.081)
        for u in (.80,4.16):
            trim(approach,u,0,.19,.13,3.07,CAP,.14)
        for x in (-.94,4.44):
            m.box(x-.175,x+.175,19.56,19.90,-.15,.61,"concrete",GREY,"d")
            trim(m,x,19.928,.67,.189,.22,LEMON,.088)
        for y in (15.64,18.51):
            m.box(.96,2.75,y-.1,y+.1,3.30,3.36,"lit_glass",MILK,"u")
        booth = Mesh()
        trim(booth,0,0,1.26,1.32,1.16,CAP,.073)
        booth.box(-.59,.59,-.11,-.073,1.36,2.32,"glass",GLASS,"b")
        trim(booth,0,-.11,1.36,.047,.96,GOLD,.039)
        trim(booth,0,-.073,1.23,1.41,.09,GOLD,.17)
        m.add(booth,((r[2][0]+r[3][0])/2,(r[2][1]+r[3][1])/2,0),
              atan2(r[3][1]-r[2][1],r[3][0]-r[2][0]))
    m.add(approach, (0, back, 0), pi)
    vent(m, lod, -3.94, -7.11, 4.94, .68, .63, 5.88)



def rain_roof(m, r):
    """Low point under the dark patch. Four broad sloped pans, no stair steps."""
    low = [(.77, 3.63), (-.38, 3.63), (-.38, 1.37), (.77, 1.37)]
    for i in range(4):
        j = (i+1) % 4
        a, b, c, d = (*r[i], 5.33), (*r[j], 5.33), (*low[j], 4.36), (*low[i], 4.36)
        m.poly([a, b, c], "roof_membrane", "#464a4b")
        m.poly([a, c, d], "roof_membrane", "#464a4b")
    m.poly([(*p, 4.36) for p in low], "roof_membrane", "#363e3e")
    m.poly([(*p, 3.91) for p in reversed(r)], "paint", STONE)
    for a, b in zip(r, r[1:]+r[:1]):
        m.poly([(*a, 3.91), (*b, 3.91), (*b, 5.33), (*a, 5.33)], "clapboard", GOLD)


def piers(m, lod):
    if not lod:
        for a, b in ((-12.1, -11.475), (-7.425, -6.94), (6.86, 7.40), (11.48, 12.10)):
            for v, angle in ((-4.39, 0), (4.4, pi)):
                pier = Mesh()
                trim(pier, 0, 0, -.08, b-a-.06, .43, "#746a56", .034)
                for j in range(1, 15):
                    trim(pier, 0, 0, .35+.20*j, b-a-.02, .013, "#89765b", .014)
                m.add(pier, ((a+b)/2,v,0),angle)
        for x in (-.92, .85):
            trim(m, x, -4.39, 3.48, .44, .161, DARK, .055)


def wash_strip(m, lod, x, y, z, w, h, msg, cap):
    trim(m, x, y, z, w, h, "#191819", .075)
    letters = Mesh()
    length = sign(letters, msg, 0, 0, 0, cap, color=MILK, lod=lod)
    m.add(letters, (x, y-.075, z+(h-cap)*.5), scale=(w*.79/length, 1, 1))

def flat(m, lod, r, key, start, top, roof, fascia, band):
    if key == SQUARE:
        rain_roof(m, r)
    else:
        slab(m, r, start, top, "metal_panel", fascia)
        slab(m, r, top, top+.04, "roof_membrane", roof)
    for a, b in zip(r, r[1:]+r[:1]):
        edge = Mesh()
        length = hypot(b[0]-a[0], b[1]-a[1])
        rise = .012 if abs(b[1]-a[1]) > abs(b[0]-a[0]) else 0
        edge.box(-.025, length+.025, -.075, .17, top+.04-rise, top+.14+rise, "paint", band)
        m.add(edge, (*a, 0), atan2(b[1]-a[1], b[0]-a[0]))


def north(m, lod, r):
    lane_walls(m, NORTH, lod, -12.10, 12.10, -4.39, 4.40, 3.78, "#d4c8a2", "block")
    flat(m, lod, r, NORTH, 3.78, 5.025, "#505454", "#efdfc5", CAP)
    sidework(m,lod,NORTH,-12.10,12.10,-4.39,4.40)
    bay_detail(m,NORTH,lod,-4.39,4.40)
    # The two western lanes are unconfirmed. Make their closure visible at both ends.
    for center, width, head, confidence in LANES[NORTH]:
        if confidence != "low":
            continue
        for v in (-4.12, 4.13):
            m.box(center-width/2+.015, center+width/2-.015, v-.035, v+.035, -.3, head-.017, "metal_panel", "#909589")
            for z in (1.08, 1.24):
                m.box(center-width/2+.02, center+width/2-.02, v-.045, v+.045, z, z+.09, "paint", "#e7c341")
    piers(m, lod)
    if not lod:
        for x in (-2.41,2.41):
            panel(m,x,-4.39,1.09,.42,.78)
            trim(m,x,-4.483,1.61,.3,.113,BLUE,.025)
        for x in (-11.77,11.78):
            for a in (x-.15,x+.15):
                m.tube((a,-4.6,-.32),(a,-4.6,1.05),.041,n=8,color=MILK)
            m.tube((x-.15,-4.6,1.05),(x+.15,-4.6,1.05),.041,n=8,color=MILK)
    vent(m, lod, -1.46, -.10, 5.04, .57, .55, 6.02)
    signband(m, "EXIT", -.66, .66, -4.39, 2.47, 3.12, band=INK, lod=lod)
    staff = Mesh()
    service(staff, lod, .87, 0, .09, CAP)
    if not lod:
        sconce(staff,.85,0,2.55)
        panel(staff,-1.52,0,1.01,.68,.83)
        trim(staff,-.11,0,.21,.064,2.58,STEEL,.08)
    m.add(staff, (0, 4.4, 0), pi)


def square(m, lod, r):
    face = -5.94
    lane_walls(m, SQUARE, lod, -6.30, 6.30, face, 5.94, 3.91, "#e3cfaa", "clapboard")
    flat(m, lod, r, SQUARE, 3.91, 5.29, "#47494a", GOLD, "#eeeadd")
    wash_strip(m, lod, 0, -6.36, 4.26, 13.62, .65, "TOUCHLESS CAR WASH", .425)
    service(m, lod, -4.07, face, .05, INK)
    trim(m, -5.51, face, .81, 1.12, 1.45, GOLD, .13)
    m.box(-5.99, -5.03, face-.154, face-.13, .9, 2.19, "glass", GLASS, "b")
    sidework(m,lod,SQUARE,-6.3,6.3,face,5.94)
    bay_detail(m,SQUARE,lod,face,5.94)
    if not lod:
        sconce(m,-4.07,face,2.74)
        for a in (-3.31,.79):
            roundel(m,a,face,1.48,.187,GOLD,"#253750")
            sign(m,"Exit",a,face-.049,1.434,.092,color=MILK,lod=lod)
        trim(m,.79,face,1.72,.79,1.12,DARK,.056)
        trim(m,.79,face-.056,1.78,.68,1.0,"#ece4cf",.02)
        sign(m,"Exit",.79,face-.076,2.46,.138,depth=.009,color=INK,lod=lod)
        for z in (2.08,2.19,2.30):
            trim(m,.79,face-.076,z,.49,.013,STEEL,.009)
        for x in (-6.027,-4.995):
            trim(m,x,face-.13,.88,.074,1.34,GOLD,.095)
        trim(m,-5.51,face-.13,.777,1.18,.12,GOLD,.18)
        trim(m,-5.51,face-.13,2.19,1.18,.11,GOLD,.119)
        for x in (-3.17,4.81):
            m.tube((x,face-.248,-.28),(x,face-.248,.94),.061,n=8,color=GOLD)
            trim(m,x,face-.311,.91,.203,.259,LEMON,.063)
        trim(m,0,-6.363,4.042,13.70,.107,GOLD,.123)
        entry = Mesh()
        for u in (1.38,-2.96):
            trim(entry,u,0,3.61,3.51,.21,CAP,.15)
        for x in (5.45,-.77,-5.45):
            sconce(entry,x,0,3.27)
        panel(entry,-5.44,0,1.12,.63,.88)
        m.add(entry,(0,5.94,0),pi)
    for x, y, w, d, h in [(4.77, 4.12, 1.08, 2.96, 6.31), (-5.34, 5.15, .75, .69, 6.66),
                          (4.99, -4.37, .54, .51, 6.1), (3.28, -1.73, 1.04, 1.19, 6.14),
                          (-4.37, -1.46, .42, .45, 6.57), (-5.11, .41, .39, .39, 6.03),
                          (-2.13, 2.69, .67, .47, 5.98), (-.31, -1.53, .91, 1.16, 5.83),
                          (-2.13, .38, .43, .43, 6.06)]:
        base = 4.36 + .93*max(abs(x-.2)/7, abs(y-2.35)/(4 if y > 2.35 else 8.7))
        vent(m, lod, x, y, base-.19, w, d, h)


def build(b, lod, m, pieces):
    yaw, r = frame(b)
    shell = Mesh()
    {TUNNEL: tunnel, NORTH: north, SQUARE: square}[b["id"]](shell, lod, r)
    m.add(shell, yaw=yaw)
