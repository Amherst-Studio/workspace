"""West Street porch house. 2024 USGS ridge, garage, hip and twin stacks.
Guide p16, contemporary right photo, south gable and east entrance.
https://www.hadleyma.org/sites/g/files/vyhlif651/f/uploads/west_street_walking_tour_3-21-2025.pdf
Screen spacing, apron, steps and obscured lower trim inferred. North and west unseen.
"""
from math import pi
from mesh import Mesh

NAME = 'west_screen_porch'
IDS = ['ma-109563_899986']


def build(b, lod, m, pieces):
    q = Mesh()
    wall, trim, shutter = '#f9f7f2', '#ebe7de', '#262329'
    slate = '#36383c'
    house = Mesh()
    house.box(-8.11,4.60,-3.29,7.33,-1.38,.85,'stone','#978e81')
    house.extrude([(-3.29,.84),(7.33,.84),(7.33,7.29),(2.19,10.32),(-3.29,7.07)],
                  -8.11,4.60,'clapboard',wall)
    for side,z in [(-3.98,6.79),(8.06,6.99)]:
        house.extrude([(side,z-.17),(2.19,10.26),(2.19,10.44),(side,z)],
                      -8.23,5.28,'roof_asphalt',slate)
        house.extrude([(side,z-.29),(2.19,10.14),(2.19,10.33),(side,z-.11)],
                      5.25,5.34,'wood',trim)
        house.box(-8.24,5.3,side-.06,side+.06,z-.29,z-.09,'wood',trim)
    q.add(house,yaw=-pi/2)
    for y in [-3.1,5.18]:
        q.box(1.72,2.62,y-.46,y+.46,9.87,11.79,'brick','#835447')
        q.box(1.63,2.71,y-.54,y+.54,11.76,11.92,'brick','#704b43')
    # Low flat bay behind the ridge and attached west double garage
    q.box(-4.54,-3.28,1.85,8.1,-1.32,4.32,'clapboard',wall)
    q.box(-4.65,-3.23,1.81,8.14,4.31,4.47,'roof_membrane','#727273')
    q.extrude([(-6.68,-1.39),(1.85,-1.39),(1.85,2.32),(-2.86,5.14),(-6.68,2.79)],
              -11.55,-3.29,'clapboard',wall)
    for y,z in [(-7.09,2.68),(2.03,2.39)]:
        q.extrude([(y,z-.18),(-2.86,5.06),(-2.86,5.24),(y,z)],-11.8,-3.18,'roof_asphalt',slate)
        q.box(-11.84,-3.17,y-.06,y+.06,z-.22,z-.07,'wood',trim)
    for x,sill,grade in [(-9.51,-.875,[-.995,-.948,-.901]),(-5.78,-.755,[-.882,-.830,-.779])]:
        q.box(x-1.52,x+1.52,-6.83,-6.65,sill,1.73,'wood',trim)
        q.box(x-1.4,x+1.4,-6.86,-6.8,sill+.01,1.6,'paint','#c5c4c0')
        if not lod:
            for j in range(5):
                z = sill+.05+j*.47
                for a in [-1.02,-.34,.34,1.02]:
                    q.box(x+a-.3,x+a+.3,-6.89,-6.85,z,z+.39,'wood','#d4d2cc')
        for j in range(2):
            a = x-1.54+j*1.54
            # Two planar triangles accommodate the crossfall at each toe.
            toe = (a,-8.18,grade[j])
            end = (a+1.54,-8.18,grade[j+1])
            l, r = (a,-6.68,sill),(a+1.54,-6.68,sill)
            q.poly([toe,end,r],'concrete','#908c82')
            q.poly([toe,r,l],'concrete','#908c82')
            if j == 0:
                q.poly([toe,l,(a,-6.68,-1.24),(a,-8.18,-1.24)],'concrete','#908c82')
            else:
                q.poly([r,end,(a+1.54,-8.18,-1.24),(a+1.54,-6.68,-1.24)],'concrete','#908c82')

    def pair(x,y,z,angle):
        w = Mesh()
        w.box(-.52,.52,-.078,.03,-.08,1.74,'wood',trim)
        w.box(-.437,.437,-.096,-.06,0,1.64,'glass','#45535c')
        for d in [-1,1]:
            w.box(d*.74-.19,d*.74+.19,-.105,.01,-.01,1.65,'wood',shutter)
            if not lod:
                w.box(d*.46-.04,d*.46+.04,-.155,-.07,-.02,1.69,'wood',trim)
                w.box(d*.145-.013,d*.145+.013,-.125,-.09,.84,1.62,'wood',trim)
        if not lod:
            for v in [.81,1.22]:
                w.box(-.43,.43,-.141,-.084,v,v+.034,'wood',trim)
            w.box(-.57,.57,-.19,-.047,-.06,.025,'wood',trim)
        q.add(w,(x,y,z),angle,scale=(1,1,.91 if z>5 and angle else 1))

    for x in [-1.68,.43,4.02,6.16]:
        pair(x,-4.6,4.85,0)
    pair(2.19,-4.6,7.63,0)
    for x in [-1.68,.43]:
        pair(x,-4.6,1.55,0)
    for y in [-3.26,-1.1,1.51,4.06,6.49]:
        pair(7.33,y,5.34,pi/2)
    pair(7.33,6.49,1.55,pi/2)

    # L-shaped screen wraps the southeast corner under a hipped cap
    q.box(5.28,9.94,-7.7,-4.58,-.92,.855,'wood',wall)
    q.box(7.32,9.95,-4.58,2.94,-.89,.86,'wood',trim)
    q.box(7.33,9.95,-4.59,2.94,4.02,4.23,'wood',trim)
    q.box(5.27,9.96,-7.71,-4.56,4.03,4.29,'wood',trim)
    # Class 6 medians descend from 5.05 at x=7.5 to 4.45 at 9.9.
    # Keep a strip of siding below the east sill casings at 5.26.
    shed = Mesh()
    shed.extrude([(7.24,4.19),(10.18,4.19),(10.18,4.38),(7.24,5.11)],
                 -3.1,4.58,'roof_asphalt','#baa990')
    q.add(shed,yaw=-pi/2)
    rim = [(5.1,-7.91,4.26),(10.19,-7.91,4.26),(10.19,-4.53,4.26),(5.1,-4.53,4.26)]
    for a,c in zip(rim,rim[1:]+rim[:1]):
        q.poly([a,c,(7.74,-5.43,5.46)],'roof_asphalt','#b9b19a')
    for x,y in [(5.49,-7.48),(7.5,-7.48),(9.74,-7.48),(9.74,-3.93),(9.74,.63),(9.74,2.72)]:
        for dx in [-.16,.16]:
            cx,cy = (x+dx,y) if y < -7 else (x,y+dx)
            q.tube((cx,cy,.83),(cx,cy,4.07),.096,.076,n=6 if lod else 10,slot='wood',color=trim)
            if not lod:
                for z in [.9,3.78,3.96]:
                    q.box(cx-.117,cx+.117,cy-.117,cy+.117,z,z+.085,'wood',trim)
    for x0,x1,y,angle in [(5.36,9.735,-7.51,0),(-7.475,.898,-9.71,pi/2),(4.555,7.52,5.49,-pi/2)]:
        screen = Mesh()
        screen.box(x0+.035,x1-.035,y+.02,y+.06,.85,4.04,'glass','#303538')
        for z in [1.05,1.81,3.86]:
            screen.box(x0+.018,x1-.018,y-.052,y+.09,z,z+.07,'wood',trim)
        for j in range(round(x1-x0)+1):
            x = x0+j*(x1-x0)/round(x1-x0)
            screen.box(x-.031,x+.031,y-.061,y+.082,.815 if angle else .845,4.06 if angle else 4.05,'wood',wall)
        for j in range(int((x1-x0)/.14)):
            x = x0+.08+j*.14
            if min(abs(x-(x0+jamb*(x1-x0)/round(x1-x0)))
                   for jamb in range(round(x1-x0)+1)) < .06:
                continue
            if lod:
                # Seen only from outside against the dark screen.
                screen.poly([(x-.023,y-.095,1.08),(x+.023,y-.095,1.08),
                             (x+.023,y-.095,1.83),(x-.023,y-.095,1.83)],'wood',trim)
            else:
                screen.box(x-.023,x+.023,y-.095,y-.012,1.08,1.83,'wood',trim)
        q.add(screen,yaw=angle)

    # Outer screen entry between the last paired columns. The stair top
    # and sill meet here. No second leaf on the house wall behind it.
    q.box(9.56,10.02,.92,2.47,.84,.882,'wood',trim)
    q.box(9.65,9.71,.87,2.478,.875,4.035,'glass','#343738')
    for y in [.925,2.085,2.445]:
        q.box(9.68,9.82,y-.045,y+.045,.88,4.065,'wood',trim)
    for z,height in [(.91,.09),(1.94,.085),(3.07,.16),(3.94,.09)]:
        q.box(9.69,9.835,.94,2.43,z,z+height,'wood',trim)
    if not lod:
        for y in [1.01,2.0]:
            q.box(9.708,9.846,y-.032,y+.032,.97,3.075,'wood',wall)
        q.box(9.7,9.81,1.49,1.53,3.22,3.96,'wood',wall)
        q.box(9.72,9.85,.99,2.02,3.01,3.085,'wood',wall)
    for j in range(4):
        q.box(9.94+j*.31,10.25+j*.31,1.12,2.59,-.45,.86-.174*j,'stone','#928e81')
    q.box(1.25,5.32,-5.81,-4.56,-.98,.851,'wood',wall)
    q.box(1.17,5.39,-5.9,-4.54,3.57,3.79,'wood',trim)
    for x in [1.43,5.09]:
        q.box(x-.11,x+.11,-5.75,-5.53,.83,3.65,'wood',trim)
    q.box(1.77,3.01,-4.72,-4.58,.85,3.12,'wood','#443b35')
    for i in range(8):
        q.box(1.45,3.24,-6.12-i*.31,-5.81-i*.31,-1.03,.693-i*.158,'stone','#999688')
    # Embed each baluster through its supporting tread at the nosing.
    for x in [1.48,3.21]:
        q.tube((x,-5.8,1.75),(x,-8.29,.41),.052,n=6,slot='wood',color=trim)
        for i in range(9):
            q.box(x-.035,x+.035,-5.88-i*.3,-5.81-i*.3,.58-i*.158,1.78-i*.158,'wood',trim)
    m.add(q,yaw=.0654)
