"""East Street Commons, north walk. See the matching research note.
Measured transverse garage, tall cross gable and stepped rear pitches.
Film shows the south porch. Rear fenestration and hardware are inferred.
"""
NAME = 'commons_blue_veranda'
IDS = ['ma-110993_900109']

from math import pi
from mesh import Mesh


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    trim = '#f4f3ef'
    cement = '#aba8a0'

    def pitch(start, end, profile, cross=False, inset=(.28,.28)):
        # Profile in section, including the rake boards under the shingles.
        part = Mesh()
        inner = [(y, z-.15) for y, z in profile]
        for (a, h), (d, k) in zip(profile, profile[1:]):
            part.extrude([(a,h), (d,k), (d,k-.15), (a,h-.15)],
                         start, end, 'paint', trim)
            part.extrude([(a,h+.036), (d,k+.036), (d,k), (a,h)],
                         start-.025, end+.025, 'roof_asphalt', roof)
        if len(profile) == 3:
            # The two north gables abut under their rakes.
            part.extrude(inner, start+inset[0], end-inset[1], 'clapboard', siding)
        house.add(part, yaw=pi/2 if cross else 0)

    def body(l, r, f, back, h):
        box(l,r,f,back,-.52,.13,'concrete',cement,skip="du")
        box(l,r,f,back,.13,h,'clapboard',siding,skip="d")
        if not lod:
            box(l-.022,r+.022,f-.023,back+.023,.12,.26,'paint',trim)
            for x in (l,r):
                for y in (f,back):
                    if 7.7 < y < 8 and (x > 7 or abs(x) < 1):
                        continue
                    box(x-.066,x+.066,y-.056,y+.056,.14,h-.02,'paint',trim)

    def light(x,y,w,z=.87,h=1.46,n=1,angle=0):
        sash = Mesh()
        a = w/2
        sash.box(-a,a,-.045,.01,z+.025,z+h-.025,'glass','#23313c')
        for j in range(n+1):
            u = j*w/n-a
            sash.box(u-.036,u+.036,-.134,.012,z+.04,z+h-.04,'paint',trim)
        for v in (z,z+h):
            sash.box(-a-.04,a+.04,-.137,.015,v-.04,v+.04,'paint',trim)
        if not lod:
            sash.box(-a-.07,a+.07,-.18,.019,z-.095,z-.04,'wood',trim)
            sash.box(-a,a,-.073,-.04,z+h*.5-.016,z+h*.5+.016,'paint',trim)
        house.add(sash,(x,y,0),angle)

    def approach(l,r,y,depth,levels,toe,target=house):
        # Two ruled strips with a surveyed centre station and independent corners.
        for j in range(2):
            a = l+(r-l)*j/2
            d = a+(r-l)/2
            slab = [(a,y,levels[j]),(a,y-depth,toe[j]),
                    (d,y-depth,toe[j+1]),(d,y,levels[j+1])]
            target.poly(slab[:3],'concrete',cement)
            target.poly([slab[0],*slab[2:]],'concrete',cement)
            for u,v in zip(slab,slab[1:]+slab[:1]):
                target.poly([u,(*u[:2],-.5),(*v[:2],-.5),v],'concrete',cement)

    siding = '#66828d'
    roof = '#bbaea2'
    body(-11.8,.4,-5.30,2.96,3.33)
    body(-.35,7.94,-8.65,7.85,3.17)
    body(1.61,7.92,7.85,9.78,3.14)
    body(-3.50,-.35,2.96,7.81,3.37)
    pitch(-12.06,3.45,[(-6.18,3.26),(-1.73,6.85),(3.21,3.19)])
    pitch(-9.35,6.87,[(-8.03,3.16),(-3.75,7.45),(.51,3.19)],True,(.28,0))
    pitch(6.74,10.05,[(-7.93,3.18),(-4.75,6.62),(-1.51,3.23)],True,(0,.28))
    pitch(2.4,7.98,[(-1.7,5.18),(3.65,3.37)],True)
    pitch(-.46,8.03,[(-11.56,3.46),(-9.03,4.36)])

    # Solid rear return. The shed rises above the smaller gable at its
    # high edge. Carry the cheek down into the wall head across the step.
    rear = Mesh()
    def underside(u):
        return 5.18 - (u+1.70)*1.81/5.35 - .15

    rear.extrude([(-1.70,3.10),(-1.70,underside(-1.70)),
                  (3.48,underside(3.48)),(3.48,3.11)],
                 2.83,7.80,'clapboard',siding)
    house.add(rear,yaw=pi/2)
    # The veranda roof bears on the front beam and terminates at the
    # tall gable face. Close both tapered sides down to the soffit.
    def soffit_top(y):
        return 3.46 + (y+11.56)*.90/2.53 - .15

    house.extrude([(-11.28,3.24),(-11.28,soffit_top(-11.28)),
                   (-9.03,soffit_top(-9.03)),(-9.03,3.24)],
                  -.34,7.91,'paint',trim)
    box(-.34,7.91,-11.22,-8.62,3.145,3.24,'wood',trim)
    box(-.31,7.88,-9.02,-8.60,3.12,3.215,'clapboard',siding)
    # Garage door with four groups of eight top lights.
    box(-10.94,-5.75,-5.36,-5.27,.0,2.44,'metal_panel',trim)
    for x in (-10.98,-5.71):
        box(x-.07,x+.07,-5.46,-5.29,0,2.54,'paint',trim)
    box(-11.075,-5.62,-5.47,-5.29,2.44,2.57,'paint',trim)
    for x in (-10.28,-8.99,-7.70,-6.41):
        box(x-.54,x+.54,-5.38,-5.35,1.95,2.31,'glass','#243344')
        if not lod:
            for dx in (-.27,0,.27):
                box(x+dx-.015,x+dx+.015,-5.4,-5.37,1.94,2.32,'paint',trim)
            box(x-.55,x+.55,-5.4,-5.37,2.11,2.14,'paint',trim)
            for z in (.10,.71,1.32):
                box(x-.54,x+.54,-5.386,-5.35,z,z+.48,'metal_panel','#e4e7e7')
    approach(-11,-5.7,-5.36,1.5,[0]*3,[-.087,-.092,-.09])
    light(-2.38,-5.3,1.73,n=2)
    light(3.76,-9.07,1.98,4.83,1.2,3)
    for x in (.60,3.73,6.35):
        light(x,-8.65,.92,.81,1.55)
    light(-.35,-7.24,.84,angle=-pi/2)
    light(7.94,-3.05,1.54,n=2,angle=pi/2)
    light(7.94,3.9,.78,angle=pi/2)
    light(4.65,9.78,1.65,n=2,angle=pi)
    light(-1.34,7.81,1.4,n=2,angle=pi)
    light(-6.7,2.96,.9,angle=pi)
    light(-11.8,.3,.78,angle=-pi/2)

    # Walk enters at the open west end of the porch.
    box(-.36,7.95,-11.34,-8.64,-.54,.11,'concrete',cement)
    box(-.38,7.97,-11.38,-8.64,.11,.15,'wood',trim)
    for x in (-.22,2.44,5.10,7.76):
        box(x-.09,x+.09,-11.25,-11.07,-.55,3.41,'paint',trim)
        if not lod:
            for z in (.19,3.07):
                box(x-.132,x+.132,-11.29,-11.03,z,z+.18,'paint',trim)
    box(-.39,7.96,-11.31,-11.01,3.05,3.465,'wood',trim)
    for z in (.31,1.04):
        box(-.25,7.78,-11.21,-11.11,z,z+.077,'paint',trim)
    for j in range(1,57 if not lod else 18):
        x = -.22+7.98*j/(57 if not lod else 18)
        box(x-.022,x+.022,-11.19,-11.13,.37,1.05,'paint',trim)
    box(1.51,2.47,-8.71,-8.63,.18,2.33,'wood','#7e5236',skip='d')
    for x in (1.47,2.51):
        box(x-.048,x+.048,-8.82,-8.64,.18,2.42,'paint',trim)
    box(1.42,2.56,-8.82,-8.64,2.33,2.45,'paint',trim)
    box(1.41,2.57,-8.89,-8.62,.15,.18,'metal',cement,skip='d')
    if not lod:
        for x in (1.76,1.99,2.22):
            box(x-.092,x+.092,-8.728,-8.703,1.59,2.15,'glass','#202a33')
        box(2.31,2.36,-8.79,-8.7,1.1,1.27,'metal','#967c57')
    house.tube((-6,-1.72,6.66),(-6,-1.72,7.14),.068,slot='metal',color='#635d55')
    # Return rail on the east. Open west landing meets the walk.
    for z in (.305,1.035):
        box(7.71,7.81,-11.12,-8.63,z,z+.08,'paint',trim)
    if not lod:
        for j in range(16):
            y = -10.98+.145*j
            box(7.735,7.785,y-.023,y+.023,.36,1.055,'paint',trim)
        for x in (-11.7,-.32,7.91):
            y = -5.39 if x < -10 else -11.32
            house.tube((x,y,-.18),(x,y,3.4),.047,slot='metal',color=trim)
        for x in (1.27,2.9):
            box(x-.06,x+.06,-8.87,-8.64,1.85,2.13,'metal','#404143')
            box(x-.05,x+.05,-8.89,-8.86,1.89,2.07,'glass','#eed7ae')
    # Crossfall at the last two surveyed stations. The final strip
    # runs to the drive edge, sharing its inner vertices with the walk.
    ramp = Mesh()
    mid = [-.170,-.197,-.237]
    approach(8.78,10.1,-.38,4.06,[.15]*3,mid,ramp)
    approach(8.78,10.1,-4.44,1.26,mid,[-.174,-.204,-.251],ramp)
    house.add(ramp,yaw=-pi/2)
    m.add(house,yaw=.219)
