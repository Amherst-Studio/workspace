"""Gunness Engineering Laboratory.
MEASURED USGS 2015 roof deck and central monitor, record perimeter.
FOUND https://www.umass.edu/engineering/75th-Buildings historic stone entrance.
INFERRED south approach, flat gravel surface from World Imagery.
MADE UP brick tone, ordinary openings, services and present entrance leaves.
"""
from letters import sign
from mesh import Mesh
import math

steel = '#42464a'
silver = '#bcbcb3'
glass = '#3d5460'
detail = True


def elevation(m, a, b, height, openings, slot, colour, lod):
    """Local x runs along the wall, positive y into the building."""
    w = Mesh()
    length = math.dist(a, b)
    box = w.box

    def panel(x, r, z, top, depth, material='metal', tint=steel):
        box(x-r, x+r, -depth, .035, z, top, material, tint, skip='b')

    def fill(l, r, z, h):
        if r > l and h > z:
            w.poly([(l,0,z),(r,0,z),(r,0,h),(l,0,h)], slot, colour)

    last = 0
    for x, width, z, h, kind in sorted(openings):
        l, r = x-width/2, x+width/2
        assert last <= l and r <= length, (a, last, l, r, length)
        fill(last, l, -1.18, height)
        fill(l, r, -1.18, z)
        fill(l, r, h, height)
        last = r
        door = kind == 'door'
        vent = kind == 'vent'
        tint = steel if vent or door else glass
        mat = 'metal_panel' if door else 'metal' if vent else 'glass'
        if lod:
            w.poly([(l,0,z),(r,0,z),(r,0,h),(l,0,h)], mat, tint)
            continue
        box(l,r,.16,.19,z+.04,h-.05,mat,tint,skip='lrdu')
        for j in (l,r):
            box(j-.045,j+.045,-.045,.175,z,h,'metal',steel,skip='du')
        box(l-.05,r+.05,-.065,.18,h-.06,h+.04,'metal',steel)
        box(l-.06,r+.06,-.13,.19,z-.07,z+.045,'concrete',silver)
        if not detail:
            continue
        if vent:
            count = round((h-z)/.115)
            for j in range(1,count):
                u = z+j*(h-z)/count
                box(l+.04,r-.04,.09,.155,u,u+.06,'metal','#858780')
        elif door:
            box(l+.12,r-.12,.132,.153,z+1.12,h-.21,'glass',glass)
            box(l+.07,r-.07,.126,.154,z+.07,z+.28,'metal',silver)
            box(l+.09,l+.35,.07,.15,h-.16,h-.08,'metal',silver)
            handle = l+.14 if width < .9 and x>4 else r-.14
            for u in (.87,1.08):
                w.tube((handle,.02,z+u),(handle,.16,z+u),.019,slot='metal',color=silver)
            w.tube((handle,.02,z+.87),(handle,.02,z+1.08),.022,slot='metal',color=silver)
            panel(r+.21,.06,z+1,z+1.19,.055)
        else:
            for j in range(1,max(1,round(width/1.1))):
                u = l+j*width/round(width/1.1)
                box(u-.026,u+.026,.035,.163,z,h,'metal',steel)
            box(l+.05,r-.05,.055,.15,h-.59,h-.54,'metal',steel)
    fill(last,length,-1.18,height)
    m.add(w, (*a,0), math.atan2(b[1]-a[1],b[0]-a[0]))


NAME = 'codex_gunness'
IDS = ['toa-3541']
stone = '#d2c7b1'


def portal(m, lod):
    box = m.box
    box(-4,4,-.48,-.075,3.57,5.03,'stone',stone)
    box(-4.08,4.08,-.58,.02,5.04,5.16,'metal',steel)
    for x in (-3.69,-1.25,1.25,3.69):
        box(x-.31,x+.31,-.42,.075,-.4,3.57,'stone',stone)
        if detail and not lod:
            for j in range(-4,5):
                u = x+j*.073
                box(u-.019,u+.019,-.456,-.41,.28,3.46,'stone','#b9ad98')
            box(x-.34,x+.34,-.49,.04,.05,.29,'stone',stone)
    if lod:
        return
    sign(m,'GUNNESS',0,-.49,4.53,.29,depth=.012,color='#998b7b')
    sign(m,'ENGINEERING LABORATORIES',0,-.49,4.08,.31,depth=.012,color='#998b7b')
    sign(m,'1948',0,-.49,3.76,.18,depth=.012,color='#998b7b')
    if detail:
        for j in range(-24,25):
            u = j*.16
            box(u-.05,u+.05,-.51,-.1,3.43,3.56,'stone',stone)
        for x in (-2.46,2.46):
            for j in range(1,8):
                z = .93+j*.28
                box(x-.83,x+.83,.01,.06,z,z+.023,'metal',silver)
            for j in (-1,0,1):
                u = x+j*.41
                box(u-.013,u+.013,-.01,.025,.94,3.17,'metal',silver)
        for j in range(3):
            box(-1.03,1.03,-.34+j*.08,.055,2.42+j*.13,2.54+j*.13,'stone',stone)
        box(-.86,.86,-.07,.03,2.84,3.34,'stone','#b3a58e')
        box(-1.5,1.5,-1.54,-.1,-.32,.14,'concrete','#aca598')


def build(b, lod, m, pieces):
    ring = b['ring']
    m.poly([(x,y,4.68) for x,y in ring],'roof_membrane','#d2d3bc')
    for i,a in enumerate(ring):
        c = ring[(i+1)%len(ring)]
        length = math.dist(a,c)
        yaw = math.atan2(c[1]-a[1],c[0]-a[0])
        bays = []
        if i == 14:
            bays = [(1.84,1.72,.9,3.22,'light'),(3.78,.89,.16,2.26,'door'),
                    (4.82,.89,.16,2.26,'door'),(6.76,1.72,.9,3.22,'light')]
            entry = Mesh()
            portal(entry,lod)
            m.add(entry,(a[0]+4.3*math.cos(yaw),a[1]+4.3*math.sin(yaw),0),yaw)
        start = 8.55 if i==14 else 0
        n = int((length-start)/3.08)
        for j in range(n):
            x = start+(length-start)*(j+.5)/n
            if (i,j) in [(27,2),(23,8),(5,1)]:
                bays.append((x,1.1,.12,2.22,'door'))
            elif (i,j) in [(27,8),(23,2),(3,0)]:
                bays.append((x,2.35,1.5,3.47,'vent'))
            else:
                bays.append((x,2.22,.91,3.52,'window'))
        elevation(m,a,c,4.7,bays,'brick',['#824d40','#875243'][i%2],lod)
        edge = Mesh()
        edge.box(0,length,-.05,.18,4.69,4.96 if length>1 else 4.95,'stone',stone,skip='du' if not lod else 'd')
        if not lod:
            edge.box(0,length,-.09,.22,4.96,5.03 if length>1 else 5.045,'metal',steel,skip='d')
            edge.box(0,length,-.04,.02,-.85,.1,'concrete','#908879',skip='du')
        m.add(edge,(*a,0),yaw)
    deck = Mesh()
    deck.box(-5.05,4.65,-6.05,3,4.63,7.82,'metal_panel',steel)
    deck.box(-5.15,4.75,-6.15,3.1,7.82,7.94,'roof_membrane','#596533')
    for j in range(8):
        x = -4.7+1.22*j
        deck.box(x,x+.1,-6,3,7.94,8,'metal','#767571')
    for x,y in [(-8,7),(25,11),(27,-11),(-26,-12)]:
        deck.box(x-1,x+1,y-.65,y+.65,4.65,5.22,'metal_panel','#adaea4')
        deck.box(x-.77,x+.77,y-.49,y+.49,5.22,5.32,'metal_panel','#fafafa')
    m.add(deck,yaw=.4242)
