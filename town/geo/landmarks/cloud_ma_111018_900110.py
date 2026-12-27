"""East Street Commons. South double gable beside the north path.
USGS sections set the transverse roof, rear ridge and short west return.
Film establishes the front. Other openings and porch details inferred.
"""
NAME = 'commons_double_peak'
IDS = ['ma-111018_900110']

from math import pi
from mesh import Mesh


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    trim = '#f4f3ef'
    cement = '#aba8a0'

    def pitch(start, end, profile, cross=False):
        # Profile in section, including the rake boards under the shingles.
        part = Mesh()
        inner = [(y, z-.15) for y, z in profile]
        for (a, h), (d, k) in zip(profile, profile[1:]):
            part.extrude([(a,h), (d,k), (d,k-.15), (a,h-.15)],
                         start, end, 'paint', trim)
            part.extrude([(a,h+.036), (d,k+.036), (d,k), (a,h)],
                         start-.025, end+.025, 'roof_asphalt', roof)
        if len(profile) == 3:
            part.extrude(inner, start+.28, end-.28, 'clapboard', siding)
        house.add(part, yaw=pi/2 if cross else 0)

    def body(l, r, f, back, h):
        box(l,r,f,back,-.52,.13,'concrete',cement,skip="du")
        box(l,r,f,back,.13,h,'clapboard',siding,skip="d")
        if not lod:
            box(l-.022,r+.022,f-.023,back+.023,.12,.26,'paint',trim)
            for x in (l,r):
                for y in (f,back):
                    if abs(x-1.8)<.01 or (y == -3.02 and x < 0):
                        continue
                    if x == -.19 and y == -4.68:
                        continue
                    if 3.8 < y < 4.3 and -11.1 < x < 5.2:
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

    def approach(l,r,y,depth,levels,toe):
        # Two ruled strips with a surveyed centre station and independent corners.
        for j in range(2):
            a = l+(r-l)*j/2
            d = a+(r-l)/2
            slab = [(a,y,levels[j]),(a,y-depth,toe[j]),
                    (d,y-depth,toe[j+1]),(d,y,levels[j+1])]
            house.poly(slab[:3],'concrete',cement)
            house.poly([slab[0],*slab[2:]],'concrete',cement)
            for u,v in zip(slab,slab[1:]+slab[:1]):
                house.poly([u,(*u[:2],-.5),(*v[:2],-.5),v],'concrete',cement)

    siding = '#938e82'
    roof = '#b7ada2'
    # Ridge line extends across the sheltered entry to the wide garage.
    body(-10.98,-4.9,-4.30,4.1,3.23)
    body(-12.77,-10.98,.09,4.08,3.34)
    body(-6.42,1.8,-3.02,6.8,3.19)
    body(-6.42,-.19,-4.68,-3.02,3.24)
    body(1.8,5.07,-3.02,4.19,3.22)
    body(5.07,12.03,-4.63,4.19,3.21)
    body(-4.49,-.19,-6.02,-4.68,3.34)
    pitch(-11.23,12.51,[(-5.15,3.25),(-.8,6.85),(4.35,3.14)])
    pitch(-13.02,-10.17,[(-.13,3.38),(1.9,5.07),(4.21,3.32)])
    pitch(-4.86,7.03,[(-1.95,3.18),(2.33,7.43),(6.62,3.16)],True)
    pitch(-6.44,-3.68,[(.01,3.32),(2.34,5.67),(4.69,3.32)],True)
    # North eave extends to the survey wall behind the falling plane.
    box(-10.99,12.05,3.55,4.24,3.05,3.20,'paint',trim)
    # Front singles, projecting triple with small high light, porch pair.
    for x in (-9.65,-7.24):
        light(x,-4.30,.83,.85,1.51)
    light(-2.34,-6.02,2.13,.89,1.38,3)
    light(-2.34,-6.16,.78,3.57,.77)
    light(2.68,-3.02,1.66,.96,1.44,2)
    light(-11.9,.09,.76,.95,1.3)
    light(-12.77,2.3,1.04,angle=-pi/2)
    light(-10.98,-2.2,.86,angle=-pi/2)
    light(-2.31,6.8,1.89,n=2,angle=pi)
    light(3.45,4.19,1.4,n=2,angle=pi)
    light(9.45,4.19,.84,1.2,.97,angle=pi)
    light(12.03,.84,.84,1.1,1.04,angle=pi/2)
    light(-8.4,4.1,1.67,n=2,angle=pi)

    # Door left of the pair, on the same recessed plane. The roof
    # bridges the entire opening to the garage corner.
    box(.34,1.32,-3.11,-3.01,.106,2.21,'wood','#795033')
    for x in (.29,1.37):
        box(x-.05,x+.05,-3.23,-3,.095,2.23,'wood',trim)
    box(.22,1.44,-3.24,-3,2.21,2.32,'wood',trim)
    box(.20,1.46,-3.33,-3,.065,.108,'metal',cement)
    box(-.20,5.08,-5.04,-2.95,3.01,3.17,'wood',trim)
    box(4.94,5.09,-4.95,-4.79,-.54,3.12,'wood',trim)
    box(-.22,5.17,-5.09,-4.91,2.98,3.19,'wood',trim)

    # Landing, straight leg and crosswalk. The two legs share a full
    # edge at the turn. Match the apron slope along the opposite edge.
    approach(-.19,5.07,-3.01,2,[.086]*3,[.022]*3)
    approach(.14,1.86,-5.01,1.24,[.022]*3,[-.074,-.078,-.082])
    approach(.14,1.86,-6.25,1.38,[-.074,-.078,-.082],[-.184,-.194,-.204])
    join = -.10 - .193*1.56/2.94
    approach(1.86,5.87,-6.25,1.38,[-.082,-.148,join],[-.204,-.238,-.293])
    # Double door. Top strip has four separate banks of lites.
    box(5.9,11.31,-4.69,-4.62,-.1,2.51,'metal_panel',trim)
    for x in (5.84,11.37):
        box(x-.06,x+.06,-4.82,-4.61,-.12,2.56,'wood',trim)
    box(5.75,11.46,-4.84,-4.60,2.51,2.64,'wood',trim)
    for x in (6.58,7.93,9.28,10.63):
        box(x-.56,x+.56,-4.72,-4.68,2,2.36,'glass','#24303b')
        if not lod:
            for j in (-.28,0,.28):
                box(x+j-.018,x+j+.018,-4.744,-4.71,1.99,2.37,'paint',trim)
            box(x-.57,x+.57,-4.747,-4.71,2.16,2.19,'paint',trim)
            for z in (.02,.67,1.32):
                box(x-.55,x+.55,-4.705,-4.68,z,z+.52,'metal_panel','#ebeaea')
    approach(5.87,11.34,-4.69,2.94,[-.1]*3,[-.293,-.31,-.30])
    if not lod:
        for x in (.53,.83,1.13):
            box(x-.13,x+.13,-3.13,-3.08,1.58,2.05,'glass','#1f3035')
        box(1.17,1.23,-3.20,-3.1,.91,1.11,'metal','#ab9766')
        for x in (-4.41,-.26,11.91):
            y = -6.1 if x<0 else -4.72
            house.tube((x,y,-.33),(x,y,3.36),.059,slot='metal',color=trim)
        for x in (1.63,5.46,11.7):
            y = -3.02 if x<4 else -4.63
            box(x-.08,x+.08,y-.17,y+.01,1.8,2.11,'metal','#342e28')
            box(x-.057,x+.057,y-.19,y-.16,1.86,2.06,'glass','#e9dabc')
        house.tube((-8.2,-.8,6.58),(-8.2,-.8,7.15),.085,slot='metal',color='#555555')
    m.add(house,yaw=.228)
