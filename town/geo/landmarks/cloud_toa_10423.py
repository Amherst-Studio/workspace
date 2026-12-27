"""Kappa Kappa Gamma. Local X follows the seven bays on edge 5.
Measured ridge and rear deck, UMass entrance, inferred service fenestration.
See out/research/toa-10423.md for observations.
"""
from mesh import Mesh
from math import pi

NAME = 'nutting_georgian'
IDS = ['toa-10423']
brick, cream, slate = '#c16e5c', '#e5e1d9', '#504950'
iron, glass, stone = '#272429', '#39414a', '#968d82'


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    # Cap the rear volume where it intersects the descending back slope.
    box(-12.84,13.13,-10.48,10.13,.38,8.29,'brick',brick)
    box(-12.83,13.12,-3.04,10.12,8.28,11.18,'brick','#964e41')
    box(-12.91,13.19,-3.17,10.19,11.18,11.34,'roof_membrane','#434143')
    # Follow the underside to the point where the rear deck takes over.
    front_z = 8.15 + .35 * (12.72-8.15) / 5.83
    join_y = -5 + (12.72-11.18) * 2.3 / (12.72-10.92)
    house.extrude([(-10.48,8.29),(-10.48,front_z),(-5,12.72),
                   (join_y,11.18),(join_y,8.29)],-12.84,13.13,'brick',brick)
    house.extrude([(-10.83,8.34),(-5,12.91),(-2.7,11.11),(-2.7,10.92),
                   (-5,12.72),(-10.83,8.15)],-13,13.29,'roof_asphalt',slate)
    house.extrude([(-10.81,7.95),(-10.43,7.95),(-10.43,front_z+.04),
                   (-10.81,8.166)],-12.98,13.27,'wood',cream)
    box(-12.14,-6.38,10.12,11.59,-1.57,5.32,'brick','#934f40')
    box(-12.23,-6.29,10.1,11.7,5.32,5.48,'roof_membrane',slate)
    # Vary the bottom around the falling rear grade, in both resolutions.
    for a,c,h in [(-12.84,-6,-1.43),(-6,4,-1.65),(4,13.13,-2.25)]:
        box(a,c,-4,10.13,h,.38,'stone',stone)
    for a,c,h in [(-12.84,-7,-1.14),(-7,7,-.54),(7,13.13,-1.47)]:
        box(a,c,-10.48,-4,h,.38,'stone',stone)
    bays = [-10.45,-6.95,-3.55,.16,3.85,7.2,10.65]

    def opening(w,x,y,z,width,height,shutters=False):
        a,c=x-width/2,x+width/2
        w.box(a,c,y-.039,y+.015,z,z+height,'glass',glass)
        if lod:
            w.box(a-.07,c+.07,y-.021,y+.01,z-.07,z+height+.07,'paint',cream)
            return
        for u in [a,c]:
            w.box(u-.065,u+.065,y-.15,y,z-.06,z+height+.05,'wood',cream)
        for v in [z,z+height*.49,z+height]:
            w.box(a,c,y-.12,y-.04,v-.043,v+.043,'wood',cream)
        w.box(a-.14,c+.14,y-.22,y+.01,z-.15,z-.055,'stone','#cfc7b9')
        for u in [-.18,.18]:
            w.box(x+u-.012,x+u+.012,y-.06,y-.03,z,z+height,'wood',cream)
        if shutters:
            panel = cream if shutters == "light" else iron
            for u in [a-.33,c+.33]:
                w.box(u-.23,u+.23,y-.1,y,z,z+height,'wood',panel)
                for v in [.1,.5,.9]:
                    w.box(u-.21,u+.21,y-.13,y-.09,z+v*height,z+v*height+.035,'wood',cream if panel == cream else '#39353a')

    for j,x in enumerate(bays):
        if j!=3:
            opening(house,x,-10.48,2.03,1.29,1.98,True)
        opening(house,x,-10.48,5.66,1.22,1.72,"light" if j == 3 else True)
        r=1.19 if j==3 else .72
        box(x-r,x+r,-9.61,-7.43,9.19,10.9,'wall_shingle','#474249')
        box(x-r-.11,x+r+.11,-9.76,-7.36,10.9,11.02,'metal',cream)
        for u in ([-.51,.51] if j==3 else [0]):
            opening(house,x+u,-9.61,9.37,.91,1.32)
    for side in [-1,1]:
        w=Mesh()
        for x in [-7,-3.6,0,3.6,7]:
            for z in [1.89,5.57]+([8.75] if x*side>=0 else []):
                opening(w,x,0,z,1.08,1.55)
        house.add(w,at=(13.13 if side>0 else -12.84,0,0),yaw=side*pi/2)
    w=Mesh()
    for x in [-10.6,-7,-3.5,0,3.5,7,10.6]:
        for z in [1.86,5.55,8.78]:
            if x<6 or z>5:
                opening(w,x,0,z,1.3,1.54)
    house.add(w,at=(0,10.12,0),yaw=pi)
    box(-9.8,-8.6,11.58,11.68,-1.24,.88,'metal','#605451')
    box(-10,-8.4,11.56,12,-1.59,-1.24,'concrete',stone)
    for x,y in [(-2,3),(.6,3),(3,3)]:
        house.tube((x,y,11.29),(x,y,11.76),.22,n=8,slot='metal',color=stone)
    # Raised brick court, central steps, paired columns and pediment.
    box(-5,5.3,-12.55,-10.46,-.2,1.32,'brick',brick)
    for a,c in [(-5,-.94),(1.26,5.3)]:
        box(a,c,-12.53,-12.18,1.32,2.1,'brick',brick)
        box(a-.04,c+.04,-12.59,-12.12,2.1,2.18,'stone',stone)
    for j in range(6):
        box(-.94,1.26,-14.47+j*.32,-14.15+j*.32,-.17-j*.005,.42+.18*j,'concrete',stone)
    for x in [-1.23,1.55]:
        house.tube((x,-12,1.32),(x,-12,4.69),.19,.14,n=12,caps=False,slot='paint',color=cream)
        for z in [1.32,4.51]:
            box(x-.25,x+.25,-12.25,-11.75,z,z+.19,'wood',cream)
    roof=Mesh()
    roof.extrude([(-1.68,4.7),(1.68,4.7),(0,5.67)],-12.52,-10.45,'wood',cream)
    house.add(roof,at=(.16,0,0),yaw=pi/2)
    box(-1.57,1.89,-12.58,-10.41,4.47,4.72,'paint',cream)
    box(-.65,.97,-10.62,-10.45,1.32,3.57,'wood','#403934')
    if not lod:
        for x in [-.77,1.09]:
            box(x-.1,x+.1,-10.77,-10.46,1.32,3.68,'wood',cream)
        opening(house,.16,-10.49,3.69,1.72,.51)
        for x in [-.23,.55]:
            opening(house,x,-10.63,2.44,.56,.87)
            box(x-.25,x+.25,-10.68,-10.61,1.51,2.29,'wood','#554c46')
        box(.04,.1,-10.8,-10.61,2.21,2.47,'metal','#b49a66')
        for x in [-1.23,1.55]:
            for u in [-.17,.17]:
                house.tube((x+u,-12.32,4.39),(x+u,-12.14,4.39),.088,n=12,color=cream)
            house.tube((x,-12,4.25),(x,-12,4.34),.2,n=16,color=cream)
        for sign in [-1,1]:
            house.tube((.16,-12.56,5.66),(.16+sign*1.73,-12.56,4.69),.072,n=8,color=cream)
        for x in [-.88,1.2]:
            house.tube((x,-14.4,1.27),(x,-12.51,2.2),.045,color=iron)
            for j in range(12):
                house.tube((x,-14.4+j*.16,.4+.18*(j//2)),(x,-14.4+j*.16,1.27+.079*j),.021,color=iron)
        # ΚΚΓ read from the court. Gamma has a rightward head only.
        stem = ((0,0),(0,.29))
        kappa = [stem, ((0,.12),(.19,.29)), ((.065,.18),(.2,0))]
        gamma = [stem, ((0,.29),(.2,.29))]
        for x, strokes in [(-.26,kappa),(.06,kappa),(.38,gamma)]:
            for a,c in strokes:
                house.tube((x+a[0],-12.54,4.83+a[1]),(x+c[0],-12.54,4.83+c[1]),.023,color=iron)
        for x in [-8.55,8.9]:
            house.tube((x,-10.57,.26),(x,-10.57,8.1),.065,slot='metal',color='#684136')
        for x in [-1.7,2.02]:
            box(x-.1,x+.1,-10.78,-10.47,3,3.36,'lit_glass','#e3cf9d')
            box(x-.14,x+.14,-10.83,-10.46,3.36,3.44,'metal',iron)
    m.add(house,yaw=1.96689)
