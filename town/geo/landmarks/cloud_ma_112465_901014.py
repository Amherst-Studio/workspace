"""Western Mass Family Golf Center, covered range.
MEASURED: 2024 3DEP unequal slopes, deck and offsets from edge 2.
FOUND: https://wmassfamilygolf.com/golf/ and operator gallery, see research.
INFERRED: bay spacing and approach grades. MADE UP: hidden service openings.
"""
from math import atan2, pi
from mesh import Mesh

NAME = 'western_mass_family_golf'
IDS = ['ma-112465_901014']
RED, WHITE, GLASS = '#cc4943', '#f1efe9', '#425365'
WOOD, DARK, STEEL = '#897460', '#514842', '#443f39'


def build(b, lod, m, pieces):
    # Across the southeast gable from vertex 2, then northwest along the ridge.
    a = Mesh()
    box = a.box
    front, rear = -1.26, 22.78

    def bar(p, q, r=.035, color=STEEL):
        a.tube(p, q, r, n=6, slot='metal', color=color)

    def section(xz, y0, y1, slot, color):
        # Closed prism running parallel to the eaves.
        s = Mesh()
        s.extrude([(-x,z) for x,z in xz], y0, y1, slot, color)
        a.add(s, yaw=pi/2)

    def slope(x, z, X, Z, depth, y, Y, mat, col):
        section([(x,z),(X,Z),(X,Z-depth),(x,z-depth)], y,Y,mat,col)

    for x,z,X,Z in [(0,4.12,5.36,7.84),(5.36,7.84,18.47,4.48)]:
        slope(x,z,X,Z,.16,-1.61,23.12,'roof_asphalt','#8d7974')
        for y in [-1.68,23.12]:
            slope(x,z-.025,X,Z-.025,.19,y,y+.07,'paint',WHITE)
        if not lod:
            for j in range(17):
                y = -1.35 + 1.51*j
                slope(x,z-.16,X,Z-.16,.12,y,y+.085,'wood',DARK)
    for x,z in [(0,4.12),(18.47,4.48)]:
        box(x-.06,x+.06,-1.63,23.14,z-.22,z-.01,'paint',WHITE)
    for y in [front,rear-.16]:
        section([(.36,4.10),(5.36,7.72),(18.12,4.37),(10.36,4.13)],y,y+.16,'board_batten',RED)
        box(.32,10.47,y-.08,y+.24,3.95,4.19,'paint',WHITE)
        box(10.47,18.16,y-.07,y+.23,4.13,4.34,'paint',WHITE)
        slope(5.32,7.78,10.59,4.15,.15,y-.12,y+.28,'paint',WHITE)
    # Enclosed side with exposed foundation on the low side.
    box(.39,10.37,front,rear,-1.49,1.29,'concrete','#918a80')
    box(.58,10.18,front+.19,rear-.19,4,4.17,'wood',DARK)

    def sash(s, x, w, low, high, door=False):
        B = s.box
        l, r = x-w/2, x+w/2
        B(l,r,.04,.135,low+(.85 if door else 0),high,'glass',GLASS)
        if door:
            B(l+.07,r-.07,-.015,.14,low+.04,low+.86,'wood',DARK)
        for t in [l,r]:
            B(t-.075,t+.075,-.075,.15,low-.06,high+.06,'paint',WHITE)
        for z in [low,high]:
            B(l+.075,r-.075,-.085,.15,z-.06,z+.06,'paint',WHITE)
        if lod:
            return
        base = low+.86 if door else low
        for t in [x-w/6,x+w/6]:
            B(t-.014,t+.014,-.012,.045,base+.01,high-.06,'paint',WHITE)
        for j in (1,2,3):
            z = base+(high-base)*j/4
            h = .031 if j==2 else .012
            B(l+.07,r-.07,-.022,.038,z-h,z+h,'paint',WHITE)
        B(l-.095,r+.095,-.13,.04,low-.075,low-.027,'paint',WHITE)

    face = Mesh()
    last = .39
    for i,x in enumerate([1.47,2.94,4.4,6.42,7.83,9.24]):
        w = 1.06 if not i else 1
        low,high = (1.38,3.48) if not i else (2.04,3.78)
        l,r = x-w/2,x+w/2
        for left,right,bottom,top in [(last,l,1.29,4),(l,r,1.29,low),(l,r,high,4)]:
            face.box(left,right,0,.2,bottom,top,'board_batten',RED)
        sash(face,x,w,low,high,i==0)
        last = r
    face.box(last,10.37,0,.2,1.29,4,'board_batten',RED)
    a.add(face,(0,front,0))
    for x in [.4,10.32]:
        for y in [front,rear]:
            box(x-.11,x+.11,y-.125,y+.125,1.3,4.08,'paint',WHITE)
    for x in [4.83,5.89]:
        s = Mesh()
        sash(s,x,.91,5.31,6.79)
        a.add(s,(0,front-.17,0))
    section([(.72,3.52),(1.47,3.82),(2.22,3.52)],front-.24,front,'paint',WHITE)

    # Deck, guard and stair. The deck is on posts above falling ground.
    box(.48,10.47,-6.48,front,1.16,1.36,'wood',WOOD)
    for x in [.65,3.08,5.46,7.87,10.29]:
        box(x-.085,x+.085,-6.36,-6.17,-.86,.98,'wood',WOOD)
        box(x-.145,x+.145,-6.41,-6.12,-.95,-.3,'concrete','#aaa393')
    for y in [-6.34,-3.51]:
        box(.49,10.45,y-.09,y+.09,.98,1.16,'wood',DARK)

    for x in [.65,3.08,7.87,10.29]:
        box(x-.085,x+.085,-3.65,-3.48,-.89,.98,'wood',WOOD)

    def guard(x,y,X,Y,count):
        g = Mesh()
        length = ((X-x)**2+(Y-y)**2)**.5
        for z in [1.48,2.36]:
            g.box(0,length,-.055,.055,z,z+.072,'wood',DARK)
        for j in range(int(x==X),count+1):
            t = length*j/count
            g.box(t-.06,t+.06,-.06,.06,1.36,2.39,'wood',WOOD)
        if not lod:
            for j in range(count*13):
                t = length*(j+.5)/(count*13)
                g.box(t-.017,t+.017,-.022,.022,1.55,2.36,'wood',DARK)
        a.add(g,(x,y,0),atan2(Y-y,X-x))
    guard(.59,-6.36,10.36,-6.36,5)
    guard(.59,-6.3,.59,front,3)
    guard(10.36,-6.3,10.36,-3.42,2)
    for j in range(6):
        y = -5+.32*j
        box(10.47,12.08,y,y+.32,-.08,.56+.16*j,'wood',WOOD)

    # Tee slab and a clear through aisle, structural columns inset from drip line.
    box(10.37,17.5,-3.08,rear,-.45,1.36,'concrete','#77736c')
    box(15.78,16,-1.32,22.85,4.55,5.05,'metal',STEEL)
    for j in range(5):
        y = -1.2+5.94*j
        box(15.81,15.97,y-.08,y+.08,1.5,4.64,'metal','#6d4739')
        box(15.7,16.08,y-.19,y+.19,1.36,1.5,'concrete','#ada899')
    for j in range(8):
        y = -.98+2.94*j
        box(13.84,15.55,y+.63,y+2.31,1.36,1.4,'paint','#22694d')
        if not lod:
            for x in [13.1,17.1]:
                bar((x,y,1.36),(x,y,2.49),.025)
            bar((13.1,y,2.49),(17.1,y,2.49),.047)
            bar((13.1,y,1.4),(17.1,y,1.4),.025)
    # Inferred NW landing and steps stop on the bank before the ground falls away.
    steps = [(rear,1.36),(23.80,1.36),(23.80,1.20),(24.15,1.20),
             (24.15,1.04),(24.50,1.04),(24.50,.45),(rear,.45)]
    a.extrude(steps,11.67,13.35,'concrete','#938c80')
    rail = [(rear,2.34),(23.80,2.34),(24.50,2.02),
            (24.50,1.94),(23.80,2.26),(rear,2.26)]
    for x in [11.72,13.30]:
        for y,z in [(22.84,1.36),(23.75,1.36),(24.45,1.04)]:
            box(x-.045,x+.045,y-.045,y+.045,z-.04,z+.94,'wood',WOOD)
        a.extrude(rail,x-.04,x+.04,'wood',DARK)
    # Rail, end screen frame and timber stair nosings.
    for j in range(6):
        y = -5+.32*j
        z = .56+.16*j
        box(10.45,12.1,y-.04,y+.29,z-.012,z+.028,'wood','#b09a7b')
    bar((12.04,-4.93,1.47),(12.04,-3.07,2.31),.05,WOOD)
    for y,z in [(-4.93,.56),(-3.07,1.36)]:
        box(11.985,12.095,y-.055,y+.055,z-.04,z+.95,'wood',WOOD)
    if not lod:
        box(.78,2.16,front-.21,front+.09,1.355,1.405,'metal','#999183')
        box(1.85,1.93,front-.085,front,2.21,2.44,'metal',STEEL)
        bar((1.89,front-.13,2.31),(1.68,front-.13,2.31),.023,WHITE)
        bar((1.89,front-.13,2.31),(1.89,front-.04,2.31),.028)
        box(10.98,11.29,front-.23,front,5.84,6.02,'metal',STEEL)
        box(11.02,11.25,front-.24,front-.23,5.86,5.94,'paint','#d5c899')
        for x in [1.82,2.53,3.38]:
            z = 4.12+.694*x
            bar((x,18,z-.14),(x,18,z+.31),.064,'#bdb9af')
        for x in [1.7,2.1]:
            bar((x,1,4+.694*x),(x,1,4.37+.694*x),.085,'#b9b5ab')
        for y in [-1.2,22.56]:
            bar((15.96,y,1.48),(15.96,y,4.61),.055,WHITE)
        for j in range(8):
            y = -.98+2.94*j
            box(12.58,13.12,y+.63,y+2.31,1.36,1.398,'paint','#286049')
            for k in range(1,25):
                x = 13.1+.16*k
                box(x-.008,x+.008,y-.009,y+.009,1.4,2.49,'metal','#322f2a')
            for k in range(1,7):
                z = 1.4+.15*k
                box(13.1,17.1,y-.008,y+.008,z-.008,z+.008,'metal',STEEL)
        for j in range(4):
            y = 11.4+2.94*j
            box(13.1,14.26,y,y+.41,4.87,5.1,'metal','#999385')
            bar((13.23,y+.2,5.09),(13.23,y+.2,5.75),.024)
            bar((14.1,y+.2,5.09),(14.1,y+.2,5.52),.024)
    # Side walls. Preserve the clear route along the covered tees.
    for side, centers, pos, yaw in [
        ('range', [2.1,5.3,8.5,11.7,14.9,18.1,21.3], (10.37,0,0),pi/2),
        ('yard', [-20.8,-18.7,-12.1,-6.4,-4.3], (.39,0,0),-pi/2),
        ('end', [-7.6,-3.15], (0,rear,0),pi)]:
        s = Mesh()
        lo,hi = {'range':(front+.2,rear-.2),'yard':(.2-rear,-front-.2),
                 'end':(-10.37,-.39)}[side]
        for j,t in enumerate(centers):
            door = side=='range' and j in (0,5)
            low = 1.38 if door else 2.18
            high = 3.48 if door else 3.61
            col = '#9f3936' if j%2 else RED
            w = 1.06 if door else 1.16
            l,r = t-w/2,t+w/2
            if lod:
                s.box(l-.09,r+.09,-.05,.04,low-.08,high+.08,'paint',WHITE)
                s.box(l,r,-.062,-.05,low,high,'glass',GLASS)
            else:
                for L,R,B,T in [(lo,l,1.29,4.18),(l,r,1.29,low),(l,r,high,4.18)]:
                    s.box(L,R,0,.2,B,T,'board_batten',col)
                sash(s,t,w,low,high,door)
                if door:
                    s.box(r-.21,r-.13,-.12,-.01,2.28,2.36,'metal',STEEL)
                    s.box(l-.4,l-.21,-.17,0,3,3.26,'metal',DARK)
                    s.box(l-.38,l-.23,-.19,-.17,3.03,3.19,'paint','#dcd1b8')
            lo = r
        if not lod:
            s.box(lo,hi,0,.2,1.29,4.18,'board_batten',RED)
        a.add(s,pos,yaw)
    if lod:
        box(.39,.59,front+.2,rear-.2,1.29,4.18,'board_batten',RED)
        box(10.17,10.37,front+.2,rear-.2,1.29,4.18,'board_batten',RED)
        box(.39,10.37,rear-.2,rear,1.29,4.18,'board_batten',RED)
    else:
        for y in [1.1,21.8]:
            bar((-.02,y,4.03),(.27,y,3.68),.06,WHITE)
            bar((.27,y,3.68),(.27,y,-.36),.06,WHITE)
            bar((.27,y,-.36),(-.11,y,-.54),.06,WHITE)
        box(.1,.39,14.1,14.72,.56,1.49,'metal','#85867f')
        bar((.19,14.36,1.47),(.19,14.36,3.7),.035)
        for x in [1.15,8.98]:
            box(x,x+.67,rear,rear+.08,.2,.7,'metal',STEEL)
            for i in range(5):
                z = .25+i*.09
                box(x+.04,x+.63,rear+.08,rear+.125,z,z+.04,'metal','#948d81')
        for y in [-6.23,-3.51]:
            bar((.68,y,-.36),(3.08,y,1.05),.061,WOOD)
            bar((.68,y-.13,1.05),(3.08,y-.13,-.36),.061,WOOD)
        for j in range(31):
            y = -6.35+.16*j
            box(.51,10.45,y,y+.009,1.36,1.366,'wood',DARK)
    box(12.08,17.51,-3.21,-3.08,-.21,1.32,'stone','#756955')
    box(12.06,17.54,-3.24,-3.06,1.32,1.375,'stone','#8b806e')
    for y in [-2.98,22.63]:
        for x in [13.53,15.38,17.23]:
            box(x-.035,x+.035,y-.035,y+.035,1.36,2.39,'metal',STEEL)
        for z in [1.7,2.36]:
            box(13.49,17.27,y-.04,y+.04,z,z+.047,'metal',STEEL)
    m.add(a,(*b['ring'][2],0),atan2(16.16,8.07))
