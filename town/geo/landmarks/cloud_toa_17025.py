"""Orchard ranch. Front after refacing from assessor photo, separate laser
pitches. Rear fenestration, short entry stair and vent details inferred."""
from mesh import Mesh
from math import atan2

NAME = 'orchard_blue_ranch'
IDS = ['toa-17025']


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    white = '#f3f1e6'
    siding = '#9eafc9'
    roof = '#4c4a4b'
    glass = '#26313a'
    front = -4.706
    def trim(x, X, y, Y, z, Z):
        box(x, X, y, Y, z, Z, 'paint', white)

    # Survey jog behind the lower garage, shared party wall inside the jog.
    for l, r, f, back, plate, ridge, peak in [
            (-6.18, 10.08, front, 5.35, 3.02, .29, 4.86),
            (-10.87, -5.86, -5.357, 2.58, 2.72, -1.62, 4.16)]:
        foot = .12 if l > -10 else .06
        box(l, r, f, back, -1 if l > -10 else -.72, foot, 'concrete', '#87837b')
        box(l, r, f, back, foot, plate, 'clapboard', siding)
        house.extrude([(f,plate),(back,plate),(ridge,peak-.11)],l,r,'wall_shingle',siding)
        e = plate-.06
        for y in (f-.32,back+.32):
            house.extrude([(y,e),(ridge,peak),(ridge,peak-.13),(y,e-.13)],
                          l-.22,r+.22,'roof_asphalt',roof)
            trim(l-.24,r+.24,y-.04,y+.04,e-.15,e)
            for x in (l-.23,r+.23):
                house.extrude([(y,e),(ridge,peak),(ridge,peak-.14),(y,e-.14)],
                              x-.025,x+.025,'paint',white)
        for x in (l+.04,r-.04):
            trim(x-.05,x+.05,f-.03,f+.01,.1,plate)
        if not lod:
            for x in (l+.16,r-.16):
                house.tube((x,f-.06,.02),(x,f-.06,plate-.24),.044,color=white)
                house.tube((x,f-.06,plate-.24),(x,f-.32,plate-.11),.044,color=white)
    # Paired sashes and the wide bank against the entry.
    def sash(x, y, count, width, sill, out):
        l,r = x-width/2,x+width/2
        box(l,r,y+.003*out,y+out*.035,sill,2.48,'glass',glass)
        for i in range(count+1):
            u = l+i*width/count
            trim(u-.034,u+.034,y+.006*out,y+out*.096,sill+.04,2.45)
        for z in (sill,2.49):
            trim(l-.06,r+.06,y+.009*out,y+out*.12,z-.04,z+.04)
        if not lod:
            trim(l,r,y+out*.04,y+out*.069,(sill+2.48)/2,(sill+2.48)/2+.042)
            trim(l-.08,r+.08,y,y+out*.16,sill-.07,sill-.035)
    for x in (-3.48,4.73,8.28):
        sash(x,front,2,1.34,.91,-1)
    sash(-.08,front,3,2.35,.77,-1)
    for x in (-4.7,-1.4,3.8,8):
        sash(x,5.35,2,1.47,1.04,1)
    # Single overhead leaf and a ruled apron stitched to edge 2, B profile.
    trim(-9.97,-7.07,-5.42,-5.35,-.022,2.32)
    for x in (-9.98,-7.06):
        trim(x-.065,x+.065,-5.49,-5.36,-.15,2.42)
    trim(-10.05,-6.98,-5.51,-5.36,2.32,2.43)
    if not lod:
        for i in range(1,5):
            z=-.02+.46*i
            box(-9.96,-7.08,-5.432,-5.42,z,z+.018,'metal','#a4a4a0')
    # The earlier southwest view shows a narrow white-cased garage sash.
    box(-10.91,-10.87,-2.23,-1.47,1.12,2.25,'glass',glass)
    for y in (-2.26,-1.44):
        trim(-10.99,-10.86,y-.04,y+.04,1.08,2.3)
    for z in (1.04,1.65,2.26):
        trim(-11.01,-10.859,-2.32,-1.38,z,z+.055)

    # Linear threshold clears the high side by 16 mm. Join to measured
    # grade across the drive with a skirt underneath each exposed edge.
    toe = [(-10,-.101),(-8.52,-.118),(-7.04,-.092)]
    for (x,z),(X,Z) in zip(toe,toe[1:]):
        pts=[(x,-6.857,z),(X,-6.857,Z),(X,-5.357,-.022),(x,-5.357,-.022)]
        for k in (1,2):
            house.poly([pts[0],pts[k],pts[k+1]],'concrete','#96948d')
        for k in (0,1,3):
            if (k==1 and X!=-7.04) or (k==3 and x!=-10):
                continue
            a,c = pts[k],pts[(k+1)%4]
            house.poly([(*a[:2],-.25),(*c[:2],-.25),c,a],'concrete','#908e89')
    # White entry, rectangular lite and latch.
    trim(1.87,2.91,-4.754,front,.46,2.65)
    for x in (1.86,2.92):
        trim(x-.05,x+.05,-4.86,-4.72,.46,2.7)
    trim(1.8,2.98,-4.88,-4.73,2.62,2.73)
    box(2.1,2.68,-4.77,-4.75,1.71,2.44,'glass',glass)
    if not lod:
        for x in (2.14,2.6):
            trim(x-.16,x+.16,-4.777,-4.75,.64,1.5)
        box(2.68,2.82,-4.85,-4.77,1.39,1.43,'metal','#af9d73')
        for x in (-10.35,-6.72,1.53):
            y=front if x>0 else -5.357
            box(x-.09,x+.09,y-.17,y,2,2.32,'metal','#292b2c')
            box(x-.06,x+.06,y-.18,y-.16,2.04,2.25,'lit_glass','#f5e8ca')
    # Railing turns back toward the street beside the stair opening.
    trim(-5.56,3.16,-6.21,-4.70,.32,.46)
    for x in (-5.48,-3.2,-.9,1.47,3.08):
        trim(x-.061,x+.061,-6.21,-6.09,-.25,1.42)
        trim(x-.09,x+.09,-6.24,-6.06,1.42,1.47)
    for z in (.51,1.32):
        trim(-5.52,1.47,-6.2,-6.1,z,z+.07)
        trim(3.03,3.13,-6.16,-4.706,z,z+.07)
        trim(-5.53,-5.43,-6.16,-4.706,z,z+.07)
    if not lod:
        for i in range(46):
            x=-5.4+i*.15
            trim(x,x+.036,-6.17,-6.13,.56,1.33)
        for x in (-5.48,3.08):
            for i in range(9):
                y=-6+i*.15
                trim(x-.02,x+.02,y,y+.04,.56,1.33)
    # Intermediate tread, terrain rises to the right.
    step = Mesh()
    step.extrude([ (1.54,-.18), (3.01,-.18), (3.01,.31), (1.54,.28) ],
                 6.21,6.57, "concrete", "#aba799")
    house.add(step, yaw=-1.57079632679)
    house.tube((-6.6,-2.3,3.65),(-6.6,-2.3,4.79),.073,slot='metal',color='#828080')
    a,c=b['ring'][4:6]
    m.add(house,yaw=atan2(c[1]-a[1],c[0]-a[0]))
