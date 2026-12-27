"""Knights Inn Hadley. Measured April 2024 main ridge, north shed,
south twin gables and registration hip. Operator exterior views 1 and 2
https://www.knightsinn.com/us/ma/hadley/knights-inn-hadley
show the court siding, AC, registration and fanlight. Inferred bay spacing.
Inferred stepped red walk and ramp crossfall from review grades.
Invented rear openings and utilities. See the ID research note for limits.
"""
from math import pi, cos, sin
from mesh import Mesh
from letters import sign

NAME = 'knights_inn_hadley'
IDS = ['ma-111210_899971']
WHITE, WALL, RED = '#f6f4ef', '#ebe8e0', '#9e4242'
ROOF = '#b3b4b1'


def build(b, lod, m, pieces):
    # Local x follows the guest wing. South registration is at y=-21.6.
    h = Mesh()
    box = h.box

    def plane(points):
        h.poly(points, 'roof_asphalt', ROOF)

    def bar(a, b, radius=.055):
        h.tube(a, b, radius, n=6, color=WHITE)

    def face(x, y, angle, width, top, bays):
        # Each opening cuts the siding, including its own side reveals.
        w = Mesh()
        def panel(a, b, low, high):
            if b-a > .001 and high-low > .001:
                w.box(a, b, 0, .19, low, high, 'clapboard', WALL, 'lr')
        def trim(a, b, low, high):
            w.box(a,b,-.039,.124,low,high,'paint',WHITE)
        end = 0
        for centre, span, sill, head, kind in sorted(bays):
            a, e = centre-span/2, centre+span/2
            assert end <= a < e <= width
            if kind in ('door','entry'):
                # Keep the rear service threshold embedded below its +.09 grade.
                base = -.12 if angle == pi else sill-.11
                w.box(a-.06,e+.06,-.18,.075,base,sill-.012,'concrete','#bfbab1')
            if lod:
                panel(end,e,-1.15,top)
                w.box(a,e,-.03,-.01,sill,head,'glass' if kind!='door' else 'wood',
                      '#51626a' if kind!='door' else '#874d35','lrudb')
                end=e
                continue
            panel(end,a,-1.15,top)
            panel(a,e,-1.15,sill)
            panel(a,e,head,top)
            for j in [a,e]:
                trim(j-.04,j+.04,sill-.05,head+.05)
            trim(a,e,head-.04,head+.04)
            trim(a,e,sill-.04,sill+.04)
            if kind=='door':
                w.box(a,e,.08,.15,sill,head,'wood','#865236')
                for k in range(2):
                    w.box(a+.13,e-.13,.05,.075,sill+.22+k*.91,sill+.98+k*.91,'wood','#96644b')
            else:
                w.box(a,e,.065,.16,sill,head,'glass','#475962' if centre%3<1 else '#52616a','lrud')
                if span>1.25:
                    trim(centre-.027,centre+.027,sill,head)
                trim(a,e,(sill+head)/2-.024,(sill+head)/2+.024)
            if kind in ('door','entry'):
                w.box(e-.18,e-.08,-.02,.09,sill+.84,sill+1.1,'metal','#ad9164')
                w.tube((e-.13,-.08,sill+.88),(e-.13,-.08,sill+1.06),.024,n=6,slot='metal',color='#a98955')
            if kind=='room':
                w.box(centre-.49,centre+.49,-.18,.03,sill-.52,sill-.09,'metal_panel','#d6d3cc')
                for k in range(6):
                    w.box(centre-.42,centre+.42,-.2,-.17,sill-.46+k*.05,sill-.437+k*.05,'metal','#797b78','lrudb')
            end=e
        panel(end,width,-1.15,top)
        w.box(0,width,-.024,.02,-1.18,.14,'paint',RED,'lr')
        if angle or width>20:
            w.box(0,width,-.07,.04,top-.14,top+.01,'paint',WHITE,'lr')
        for j in [.06,width-.06]:
            w.box(j-.06,j+.06,-.04,.08,.135,top-.12,'paint',WHITE,'udlr')
        h.add(w,(x,y,0),angle)

    # Rear part of the double-depth range, with its exposed north gable.
    for y,rev in [(14.08,True),(-17.65,False)]:
        q=[(1.23,y,3.02),(17.26,y,3.02),(9.25,y,6.52)]
        h.poly(q[::-1] if rev else q,'clapboard',WALL)
    for x1,z1,x2,z2 in [(.22,2.82,9.25,6.52),(9.25,6.52,18.08,2.86)]:
        plane([(x1,-17.65,z1),(x2,-17.65,z2),(x2,14.55,z2),(x1,14.55,z1)])
        for y in [-17.65,14.55]:
            bar((x1,y,z1),(x2,y,z2),.1)
        x=x1 if x1<1 else x2
        box(x-.06,x+.06,-17.65,14.55,2.68,2.87,'paint',WHITE)
    # Twin projecting lobby gables with a shallow valley between.
    for a,peak,e,z in [(1.05,5.32,9.48,4.98),(9.48,13.52,17.6,5.04)]:
        for l,L,r,R in [(a,3.17,peak,z),(peak,z,e,3.17)]:
            plane([(l,-22.1,L),(r,-22.1,R),(r,-17.64,R),(l,-17.64,L)])
            bar((l,-22.1,L),(r,-22.1,R),.105)
        h.poly([(a,-21.58,3.18),(e,-21.58,3.18),(peak,-21.58,z)],'clapboard',WALL)
    # Tall one-way guest roof above the recessed court walk.
    plane([(-36.25,7.52,5.12),(5.88,7.52,5.12),(1,14.39,2.95),(-36.25,14.39,2.95)])
    box(-36.14,5.7,7.54,7.7,3.02,5.1,'clapboard',WALL)
    h.poly([(-36.02,14.09,3),(-36.02,7.54,5.11),(-36.02,7.54,3)][::-1],'clapboard',WALL)
    plane([(-36.23,4.87,2.73),(1.9,4.87,2.73),(1.9,7.57,3.44),(-36.23,7.57,3.44)])
    box(-36.23,1.9,4.83,4.95,2.56,2.75,'paint',WHITE)
    box(-36.25,5.85,7.46,7.66,4.97,5.13,'paint',WHITE)
    # The operator photo shows a continuous red edge. Infer a level upper
    # walk and a lower tread halfway to the sloping court, inside the drip line.
    box(-36.02,1.23,5.23,6.115,-.42,.119,'concrete',RED)
    tread = [(-36.02,-.042),(-20,-.034),(-8,-.021),(1.23,.044)]
    for (x,z),(u,w) in zip(tread,tread[1:]):
        h.poly([(x,4.88,z),(u,4.88,w),(u,5.23,w),(x,5.23,z)],'concrete',RED)
        h.poly([(x,4.88,-.42),(u,4.88,-.42),(u,4.88,w),(x,4.88,z)],'concrete',RED)
    for x,z in [tread[0],tread[-1]]:
        end = [(x,4.88,-.42),(x,5.23,-.42),(x,5.23,z),(x,4.88,z)]
        h.poly(end if x>0 else end[::-1],'concrete',RED)
    for i in range(10):
        x=-35.9+i*4.04
        box(x-.055,x+.055,5,5.11,-.37,2.8,'paint',WHITE)
    # Court bays and east return
    rooms=[]
    for k in range(9):
        start=k*4.13
        rooms.extend([(start+1.4,1.65,.89,2.19,'room'),(start+3.3,.95,.16,2.26,'door')])
    face(-36.02,6.1,0,37.27,3.4,rooms)
    face(-36.02,14.09,-pi/2,8,3.1,[])
    face(17.26,14.09,pi,53.28,3.05,[(5,.94,.22,2.32,'door'),(11,1.45,1,2.2,'win')])
    face(17.26,-21.58,pi/2,35.67,3.12,
         [(4+i*3.76,1.61,.94,2.24,'room') for i in range(9)])
    face(1.23,6.1,-pi/2,27.68,3.13,
         [(1.64+i*3.68,1.59,.9,2.23,'room') for i in range(5)]+
         [(19.2,.82,.9,2.23,'win'),(25.95,1.06,.18,2.28,'entry')])
    face(1.23,-21.58,0,16.03,3.18,[(1.07+i*.99,.91,.34,2.48,'win') for i in range(7)])
    for x in [4.31,5.3,6.29]:
        box(x-.42,x+.42,-21.608,-21.56,2.65,3.34,'glass','#495a60')
        if not lod:
            for d in [-.44,-.15,.15,.44]:
                box(x+d-.02,x+d+.02,-21.68,-21.59,2.61,3.38,'paint',WHITE)
    arc=[(5.3+.46*cos(i*pi/16),-21.621,3.46+.52*sin(i*pi/16)) for i in range(17)]
    h.poly(arc,'glass','#42555d')
    if not lod:
        for p,q in zip(arc,arc[1:]):
            bar(p,q,.035)
    # Porte cochere, open below the hip. Ramp against the registration wall.
    A,B,C,D=(-5.5,-21.7,3.21),(4.37,-21.7,3.21),(4.37,-14.3,3.21),(-5.5,-14.3,3.21)
    E,F=(-2.05,-18,4.4),(4.37,-18,4.4)
    plane([A,B,F,E])
    plane([E,F,C,D])
    plane([A,E,D])
    box(-5.45,1.23,-21.65,-14.35,2.86,3.214,'clapboard',WHITE)
    for y in [-21.19,-14.78]:
        box(-5.21,-4.97,y-.12,y+.12,-.24,2.91,'paint',WHITE)
        box(-5.34,-4.84,y-.27,y+.27,-.28,.78,'clapboard',WALL)
        box(-5.4,-4.78,y-.32,y+.32,.76,.84,'paint',WHITE)
        if not lod:
            bar((-5.09,y,2.23),(-4.41,y,2.88),.07)
    box(-1.75,.95,-21.73,-21.65,2.82,3.16,'paint','#343148')
    sign(h,'REGISTRATION',-.4,-21.74,2.89,.194,0,.018,'paint',WHITE,lod=lod)
    box(-.47,1.26,-21.47,-19.25,-.35,.16,'concrete',RED)
    # Ease from the flat registration landing to three measured toe levels.
    # Short ruled strips distribute the change in crossfall along the run.
    toe = [(-.47,-.042),(.4,-.013),(1.24,.023)]
    def ramp_point(i,t):
        x,z = toe[i]
        return (x,-19.25+4.05*t,.16+(z-.16)*t)
    for k in range(8):
        for i in (0,1):
            a,b0 = ramp_point(i,k/8),ramp_point(i+1,k/8)
            c,d = ramp_point(i+1,(k+1)/8),ramp_point(i,(k+1)/8)
            h.poly([a,b0,c],'concrete',RED)
            h.poly([a,c,d],'concrete',RED)
    for i in (0,2):
        x,z = toe[i]
        end = [(x,-19.25,-.3),(x,-15.2,-.3),ramp_point(i,1),ramp_point(i,0)]
        h.poly(end if i else end[::-1],'concrete',RED)
    for i in (0,1):
        h.poly([(toe[i+1][0],-15.2,-.3),(toe[i][0],-15.2,-.3),
                ramp_point(i,1),ramp_point(i+1,1)],'concrete',RED)
    if not lod:
        for k in range(45):
            y=-21.42+k*.14
            z=.16-max(0,y+19.25)*.05
            box(-.47,-.425,y-.022,y+.022,z,z+.93,'paint',WHITE)
        for a,y,z in [(-21.46,-19.25,.16),(-19.25,-15.2,-.042)]:
            bar((-.45,a,1.09),(-.45,y,z+.93),.045)
        box(1.46,1.78,-21.78,-21.55,1.7,2.36,'metal','#534234')
        box(1.5,1.74,-21.8,-21.77,1.8,2.28,'lit_glass','#f7d79c')
        for x in [-35.75,-18.3,16.99]:
            bar((x,14.2,.12),(x,14.2,2.98),.066)
        box(9.4,10.6,14.08,14.3,.61,1.59,'metal_panel','#969d99')
    for x,y,z in [(9.36,-10,6.91),(9.56,9.88,7.26)]:
        box(x-.61,x+.61,y-.42,y+.42,5.94,z,'clapboard','#d9d1be')
        box(x-.67,x+.67,y-.47,y+.47,z-.04,z+.075,'metal','#777574')
    if not lod:
        # Registration kick plate, perimeter gasket, closer and an inner rail.
        for y in [-20.31,-19.39]:
            box(1.16,1.27,y-.038,y+.038,.23,2.24,'wood','#8b6549')
        box(1.15,1.24,-20.29,-19.44,.22,.47,'metal','#99765c')
        box(1.12,1.24,-20.25,-19.96,2.09,2.215,'metal','#7d7160')
        bar((.91,-19.22,1.05),(.91,-15.24,.9),.033)
        for y,z in [(-19.22,1.05),(-15.24,.9)]:
            bar((.91,y,z-.94),(.91,y,z),.035)
        for x in [1.09]:
            for y in [-20.1,-19.82,-19.55]:
                box(x+.052,x+.092,y-.014,y+.014,.51,2.19,'wood','#b69c7a')
        for y in [-21.19,-14.78]:
            bar((-5.09,y,2.22),(-5.09,y+(.72 if y<-18 else -.72),2.9),.065)
        for x in [4.31,5.3,6.29]:
            for z in [2.62,3.37]:
                box(x-.48,x+.48,-21.69,-21.6,z-.036,z+.036,'paint',WHITE)
    m.add(h,yaw=.0957)
