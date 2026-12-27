"""Corner house, north front and west return from Amherst card 3266.
B24 gables, east walk and porch from the 2025 orthophoto. Rear bays inferred.
"""
from mesh import Mesh
from math import pi

NAME = 'cloud_toa_9490'
IDS = ['toa-9490']


def build(b,lod,m,pieces):
    a = Mesh()
    box = a.box
    trim,white,dark = '#eeece5','#e3e3de','#222426'
    asphalt,stone,glass = '#595b5c','#776f69','#39444a'

    def ridge(l,r,y,Y,c,peak,pitch,base):
        # Section faces north. Profile coordinates run from east to west.
        g = Mesh()
        u,v = peak-(c-l)*pitch,peak-(r-c)*pitch
        g.box(y,Y,-r,-l,base,.41,'stone',stone)
        g.extrude([(-r,.41),(-l,.41),(-l,u),(-c,peak),(-r,v)],y,Y,'clapboard',white)
        for x,z,d in [(l,u,-1),(r,v,1)]:
            q = -x-d*.23
            h = z-.23*pitch
            g.extrude([(q,h),(-c,peak),(-c,peak+.125),(q,h+.125)],y-.19,Y+.19,'roof_asphalt',asphalt)
            g.box(y-.2,Y+.2,q-.054,q+.054,h-.145,h+.014,'wood',trim)
            for end,k in [(y,-1),(Y,1)]:
                t=end+k*.19
                g.extrude([(q,h-.13),(-c,peak-.13),(-c,peak),(q,h)],t-.046,t+.046,'wood',trim)
                if abs(end+5.33)<.01 or (l==.87 and x==l):
                    continue
                g.box(end-.06,end+.06,-x-.06,-x+.06,.38,z-.1,'wood',trim)
                if not lod:
                    g.tube((end-k*.18,-x-d*.1,base),(end-k*.18,-x-d*.1,z-.14),.049,slot='metal',color='#bdbcb6')
        a.add(g,yaw=pi/2)

    ridge(-4.33,3.55,-5.33,10.55,-.36,7.68,.481,-1.21)
    ridge(-4.28,.87,-13.83,-5.33,-1.61,4.22,.47,-1.29)
    ridge(.87,3.57,-6.98,-5.33,2.02,6.44,.54,-.68)
    box(-4.52,3.73,10.53,10.74,5.63,5.81,'wood',trim)
    box(-.76,.04,10.55,10.67,6.03,7.04,'wood',dark)
    if not lod:
        for j in range(13):
            box(-.71,-.01,10.66,10.69,6.09+j*.068,6.12+j*.068,'wood','#323435')
    box(-3.08,-2.35,7.22,7.97,5.97,7.75,'brick','#865546')
    box(-3.13,-2.3,7.17,8.02,7.72,7.87,'brick','#734c3e')

    def light(x,y,yaw,z,w=.92,h=1.58,shutter=False):
        f=Mesh()
        r=w/2
        f.box(-r,r,-.048,.02,0,h,'glass',glass)
        for k in (-1,1):
            if shutter:
                p=k*(r+.288)
                f.box(p-.184,p+.184,-.103,.01,0,h,'wood',dark)
                if not lod:
                    for j in range(15):
                        f.box(p-.155,p+.155,-.124,-.1,.07+j*.095,.10+j*.095,'wood','#303333')
            if not lod:
                f.box(k*r-.055,k*r+.055,-.13,.025,.016,h-.016,'wood',trim)
        if not lod:
            f.box(-r-.105,r+.105,-.16,.006,-.06,.018,'wood',trim)
            f.box(-r-.08,r+.08,-.135,.003,h-.025,h+.066,'wood',trim)
            for t in (.25,.5,.75):
                u=.029 if t==.5 else .012
                f.box(-r,r,-.105,-.045,t*h-u,t*h+u,'wood','#d1d0c9')
        a.add(f,(x,y,z),yaw)

    for z in (1.17,3.92):
        for x in (-2.16,1.45):
            light(x,10.55,pi,z,shutter=True)
        for y in (9.05,6.14,3.01,-.21,-3.53):
            light(-4.33,y,-pi/2,z,.81)
    for y in (8.28,5.34,2.25,-.95,-4.31):
        light(3.55,y,pi/2,4.02,.84)
    for y in (-7.32,-10.23,-12.49):
        light(-4.28,y,-pi/2,.84,.82,1.32)
    for x in (-3.04,-.49):
        light(x,-13.83,0,.68,.78,1.29)
    light(-1.52,-5.33,0,4.61,.83,1.18)
    light(2.23,-6.98,0,3.92,.76,1.33)
    light(.87,-11.66,pi/2,.91,.9,1.32)

    # East lean-to, enclosed along the middle, open at the north approach.
    box(3.55,5.53,-2.37,5.43,-.25,.65,'stone',stone)
    box(3.55,5.53,5.43,10.55,.45,.65,'wood','#88827a')
    box(3.55,5.53,-2.37,5.43,.65,3.37,'clapboard',white)
    lean=Mesh()
    lean.extrude([(-5.76,3.43),(-3.45,3.86),(-3.45,3.98),(-5.76,3.55)],-2.58,10.73,'roof_asphalt',asphalt)
    lean.extrude([(-5.53,3.37),(-3.55,3.37),(-3.55,3.85),(-5.53,3.48)],-2.37,5.43,'wood',white)
    a.add(lean,yaw=pi/2)
    box(5.7,5.81,-2.6,10.75,3.26,3.46,'paint',trim)
    for y in (5.6,8.04,10.43):
        box(5.32,5.51,y-.103,y+.103,-.19,3.52,'wood',trim)
        box(5.26,5.57,y-.15,y+.15,.65,.83,'wood','#d5d3cb')
        if not lod:
            box(5.27,5.56,y-.14,y+.14,3.17,3.36,'wood',trim)
    for y in (-1.38,-.16,3.35,4.56):
        light(5.53,y,pi/2,1.29,.77,1.55)
    light(3.55,6.36,pi/2,1.27)
    for x,y in [(3.55,9.27),(5.53,1.55)]:
        box(x-.01,x+.087,y-.504,y+.504,.65,2.89,'wood','#34474d')
        light(x+.087,y,pi/2,1.65,.76,1.08)
        for s in (-1,1):
            box(x,x+.17,y+s*.55-.05,y+s*.55+.05,.63,2.91,'wood',trim)
        box(x,x+.22,y-.68,y+.68,2.9,3.04,'wood',trim)
        if not lod:
            box(x+.08,x+.112,y-.4,y+.4,.76,1.51,'wood','#41565c')
            a.tube((x+.09,y+.41,1.53),(x+.22,y+.41,1.53),.043,slot='metal',color='#a28952')
            box(x,x+.23,y-.91,y-.72,2.22,2.52,'metal','#353638')

    def rail(x,y,Y,z):
        box(x-.054,x+.054,y,Y,z+.83,z+.91,'wood',trim)
        if not lod:
            n=round((Y-y)/.15)
            for j in range(n):
                t=y+(j+.5)*(Y-y)/n
                box(x-.022,x+.022,t-.022,t+.022,z+.012,z+.83,'wood',trim)
    rail(5.42,5.68,10.36,.65)
    box(5.35,5.4,5.44,10.5,-.06,.45,"wood","#605e56")
    if not lod:
        for j in range(32):
            v=5.53+j*.155
            box(5.4,5.43,v,v+.045,.025,.44,"wood","#d3d3ca")
        for z in (.14,.29,.42):
            box(5.42,5.45,5.48,10.49,z-.018,z+.018,"wood",trim)
    for y in (5.58,7.98,10.4):
        box(3.56,5.46,y-.072,y+.072,.31,.45,"wood","#81786f")
    for x in (3.8,5.28):
        box(x-.06,x+.06,10.47,10.59,.63,1.57,"wood",trim)
    for j in range(2):
        box(3.8,5.28,10.55+j*.32,10.87+j*.32,-.16,.48-.17*j,'wood','#89867e')
    for x in (3.85,5.23):
        a.tube((x,10.56,1.52),(x,11.14,1.16),.046,n=6,color=trim)
        box(x-.05,x+.05,11.09,11.19,.3,1.17,'wood',trim)
    for j in range(4):
        box(5.53+j*.31,5.84+j*.31,.84,2.26,-.17,.65-.154*j,'concrete','#9f9c96')
    if not lod:
        for y in (.88,2.22):
            a.tube((5.66,y,.65),(5.66,y,1.5),.025,slot="metal",color=dark)
            a.tube((5.66,y,1.5),(6.63,y,1.02),.027,slot='metal',color=dark)
            a.tube((6.63,y,.18),(6.63,y,1.02),.025,slot='metal',color=dark)
    m.add(a,yaw=.005)
