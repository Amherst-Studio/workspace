"""Northampton Road. Three pedimented dormers, stacked central porch and
open west sun deck from the municipal exterior. Rear sash layout inferred."""
from math import pi
from mesh import Mesh

IDS = ['toa-8966']
NAME = 'northampton_sun_deck'


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    white = '#f5f3e9'
    cream = '#e0d3bf'
    slate = '#414143'

    def band(x,X,y,Y,z,Z):
        box(x,X,y,Y,z,Z,'paint',white)

    def sash(x,y,z,w=1.1,h=1.65,angle=0):
        f=Mesh()
        def trim(a,b,c,d,depth=.095):
            f.box(a,b,-depth,.015,c,d,'paint',white,'b')
        a=w/2
        f.box(-a,a,-.025,.01,0,h,'glass','#35434a','b')
        if lod:
            f.box(-a-.09,a+.09,-.017,.012,-.1,h+.12,'paint',white,'lrbud')
            house.add(f,(x,y,z),angle)
            return
        for i in (-a,a):
            trim(i-.066,i+.066,.035,h-.035)
        trim(-a-.12,a+.12,-.11,.035,.17)
        trim(-a-.1,a+.1,h-.035,h+.12,.135)
        trim(-a+.066,a-.066,h*.49,h*.49+.065,.075)
        if not lod:
            trim(-.018,.018,.035,h-.035,.057)
            for j in (.25,.76):
                trim(-a+.066,a-.066,h*j-.017,h*j+.017,.052)
            trim(-a-.15,a+.15,h+.115,h+.15,.17)
        house.add(f,(x,y,z),angle)

    # Front is split at the projecting entry. Leave the door behind the posts.
    box(-7.26,5.52,-5.93,6.82,-.96,.74,'stone','#81796e')
    box(-7.26,5.52,-5.93,6.82,.74,7.09,'clapboard',cream)
    for x in (-7.27,5.37):
        band(x,x+.16,-5.99,6.87,.8,7.1)
    band(-7.35,5.6,-6,6.91,.69,.8)
    band(-7.42,5.69,-6.08,6.98,6.8,7.08)
    band(-7.62,5.84,-6.27,7.16,7.05,7.25)
    def rect(x,X,y,Y,z):
        return [(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)]
    base=rect(-7.62,5.84,-6.27,7.16,7.25)
    crown=rect(-4.26,2.43,-2.76,3.83,10.8)
    for i in range(4):
        house.poly([base[i-1],base[i],crown[i],crown[i-1]],'roof_asphalt',slate)
    house.poly(crown,'roof_membrane','#696568')
    for x,y,X,Y,z in [(-5.64,-1.24,-4.28,-.48,13.19),(.09,.55,.95,1.72,13.21)]:
        box(x,X,y,Y,8.4,z-.24,'brick','#78483b')
        box(x-.07,X+.07,y-.07,Y+.07,z-.24,z,'brick','#673e32')
        box(x+.12,X-.12,y+.08,Y-.08,z,z+.17,'brick','#975846')

    def dormer(x,y,angle):
        d=Mesh()
        d.box(-.66,.66,0,2.05,7.85,9.61,'clapboard',cream)
        for side in (-1,1):
            d.box(side*.64-.045,side*.64+.055,-.09,.02,7.84,9.64,'paint',white)
            d.tube((side*.8,-.13,9.57),(0,-.13,10.22),.072,n=3 if lod else 5,color=white)
        d.poly([(-.78,0,9.57),(.78,0,9.57),(0,0,10.22)],'paint',white)
        d.poly([(-.53,-.03,9.66),(.53,-.03,9.66),(0,-.03,10.08)],'clapboard',cream)
        for i,j,z,Z in [(-.81,0,9.6,10.26),(0,.81,10.26,9.6)]:
            d.poly([(i,-.13,z),(j,-.13,Z),(j,2.35,Z),(i,2.35,z)],'roof_asphalt',slate)
        house.add(d,(x,y,0),angle)
        sash(x,y,8.08,.91,1.32,angle)
    for x in (-4.1,-1.03,2.05):
        dormer(x,-5.41,0)
    for x in (-3.83,1.93):
        dormer(x,6.27,pi)
    for y in (-3.15,.14,3.39):
        dormer(-6.72,y,-pi/2)
    dormer(5,-.48,pi/2)

    for z in (1.46,4.67):
        for x in (-5.07,3.15):
            sash(x,-5.93,z,1.18,1.72 if z<2 else 1.54)
        for x in (-5.05,-1.85,1.25,3.66):
            sash(x,6.82,z,1.03,1.54,pi)
        for y in (-3.61,-.88,2.18,4.99):
            sash(-7.26,y,z,1.02,1.56,-pi/2)
        for y in (-4.32,.03,3.15,5.05):
            sash(5.52,y,z,1,1.56,pi/2)

    # Balusters sit on the lower rail. Retain rails and newels at distance.
    def rail(x,y,X,Y,z):
        for h in (.1,.94):
            if x == X:
                band(x-.05,X+.05,y+.073,Y-.073,z+h,z+h+.07)
            else:
                band(x+.073,X-.073,y-.05,Y+.05,z+h,z+h+.07)
        n=round((X-x+Y-y)/.14)
        for i in range(1,n):
            if lod:
                continue
            a=x+(X-x)*i/n
            c=y+(Y-y)*i/n
            w=.024
            band(a-w,a+w,c-w,c+w,z+.14,z+.94)

    for x,X,y,Y in [(-2.62,.54,-7.42,-5.9),(5.51,8.64,-5.76,1.08)]:
        box(x,X,y,Y,.59,.76,'wood','#958775')
        band(x-.09,X+.09,y-.09,Y,3.92,4.25)
        for a in (x+.12,X-.12):
            for c in ([y+.13,Y-.12] if x<0 else [y+.12,-2.34,Y-.12]):
                box(a-.17,a+.17,c-.17,c+.17,-.62,.78,'stone','#81796e')
                house.tube((a,c,.75),(a,c,3.96),.118,.097,n=4 if lod else 12,color=white)
                for h in (.76,3.76):
                    band(a-.16,a+.16,c-.16,c+.16,h,h+.17)
        ends=[(x+.08,y+.08),(X-.08,y+.08),(X-.08,Y-.08)]
        ends.append((x+.08,Y-.08))
        for a,c in ends:
            band(a-.073,a+.073,c-.073,c+.073,4.25,5.39)
            band(a-.1,a+.1,c-.1,c+.1,5.39,5.45)
        rail(x+.08,y+.08,X-.08,y+.08,4.25)
        rail(X-.08,y+.08,X-.08,Y-.08,4.25)
        if x>0:
            rail(x+.08,Y-.08,X-.08,Y-.08,4.25)
        else:
            rail(x+.08,y+.08,x+.08,Y-.08,4.25)
            for a in (x+.12,X-.12):
                band(a-.08,a+.08,y+.05,y+.21,5.45,6.98)
            band(x-.08,X+.08,y-.09,Y,6.81,7.14)
            box(x-.12,X+.12,y-.12,Y,7.14,7.23,'roof_membrane',slate)
    for x in (-1.94,-1.04,-.14):
        sash(x,-5.93,4.44,.79,2.18)
    for x in (-2.06,-.02):
        sash(x,-5.93,1.04,.44,1.98)
    box(-1.66,-.42,-6.012,-5.92,.76,3.19,'wood','#ede7d9')
    band(-1.79,-.29,-6.14,-5.93,3.13,3.32)
    for x in (-1.69,-.39):
        band(x-.067,x+.067,-6.11,-5.94,.76,3.15)
    if not lod:
        for x in (-1.31,-.77):
            for z in (1,1.67,2.37):
                box(x-.22,x+.22,-6.035,-6,z,z+.51,'wood','#cdc7bc')
                band(x-.18,x+.18,-6.06,-6.03,z+.05,z+.46)
        house.tube((-.58,-6.055,1.8),(-.58,-6.17,1.8),.046,slot='metal',color='#896432')
        box(-1.18,-.9,-6.77,-6.5,3.58,3.93,'metal','#473e33')
        box(-1.15,-.93,-6.79,-6.49,3.62,3.84,'lit_glass','#f6deb1')
    # Five rises from the falling approach.
    for i in range(4):
        box(-2.05,-.15,-7.74-.32*i,-7.42-.32*i,-.32,.76-.146*(i+1),'concrete','#a59e90')
    for x in (-2.03,-.17):
        for y,z in [(-7.43,.76),(-8.58,.176)]:
            house.tube((x,y,z),(x,y,z+.88),.028,n=6,slot='metal',color='#373635')
        house.tube((x,-7.43,1.64),(x,-8.58,1.056),.031,n=6,slot='metal',color='#373635')
    m.add(house,yaw=-2.60619017)
