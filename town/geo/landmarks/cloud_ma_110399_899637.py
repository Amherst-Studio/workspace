"""West Russell house. The 2026 adjacent listing (MLS PIN 73558179,
views 36–38) identifies the split front porch and two upper sash windows.
Survey fixes porch hip and offsets of side and rear projections.
Unseen openings, door treatment and drainage are inferred.
"""
from math import pi
from mesh import Mesh

NAME = 'russell_west_porch'
IDS = ['ma-110399_899637']


def build(b,lod,m,pieces):
    q = Mesh(NAME)
    box = q.box
    paint, white, grey = '#dfdfda','#f3f0e8','#b7bdba'
    glass, iron = '#41515a','#414445'
    # Local frame faces the road. Left is the east drive.
    box(-3.88,3.88,-4.68,7.89,-.56,.46,'stone','#817e77')
    box(-1.98,3.84,-7.08,-4.67,-.58,.462,'concrete','#888782')

    def siding(at,angle,w,low,high,lights):
        f = Mesh('sash')
        def wall(a,c,z,t):
            if c>a and t>z:
                f.box(a,c,0,.16,z,t,'clapboard',paint,skip='lrdbu')
        x0 = 0
        for x,rows in lights:
            a,c = x-.48,x+.48
            wall(x0,a,low,high)
            z0 = low
            for z in rows:
                door = z==.46
                t = z+(2.12 if door else 1.45)
                wall(a,c,z0,z)
                f.box(a,c,.093,.16,z,t,'wood' if door else 'glass','#5d5145' if door else glass,skip='blrdu')
                for j in (a,c):
                    f.box(j-.06,j+.06,-.053,.115,z-.01,t+.01,'paint',white,skip='b')
                for k in (z,t):
                    f.box(a-.08,c+.08,-.095,.106,k-.049,k+.049,'wood',white,skip='b')
                if door:
                    f.box(x-.34,x+.34,.072,.097,z+.94,t-.15,'glass','#34414a')
                    if not lod:
                        for j in (a+.09,x+.04):
                            f.box(j,j+.35,.054,.10,z+.12,z+.8,'wood','#706355')
                        f.tube((c-.11,.11,1.43),(c-.11,-.032,1.43),.047,slot='metal',color='#c09c63')
                else:
                    f.box(a,c,-.009,.095,z+.7,z+.75,'paint',white,skip='b')
                    if not lod:
                        f.box(x-.014,x+.014,.045,.097,z,t,'paint','#d0d0c9')
                        for k in (.36,1.09):
                            f.box(a,c,.041,.096,z+k,z+k+.023,'paint','#c5c7c0')
                        f.box(a-.1,c+.1,-.12,.035,t+.05,t+.11,'wood','#e5e1d9')
                z0 = t
            wall(a,c,z0,high)
            x0 = c
        wall(x0,w,low,high)
        q.add(f,at,angle)

    siding((-3.88,-4.68,0),0,7.76,.46,6.14,[(1.02,[.46]),(2.26,[4.57]),(5.83,[4.57])])
    siding((-1.98,-7.08,0),0,5.82,.462,3.46,[(1.33,[1.22]),(4.57,[1.22])])
    for x in (-1.98,3.68):
        box(x,x+.16,-7.065,-4.67,.46,3.47,'clapboard',paint)
    siding((-3.88,7.89,0),-pi/2,12.57,.46,6.08,
           [(1.42,[4.41]),(4.66,[1.21,4.41]),(8.36,[1.21,4.41]),(11.24,[1.21,4.41])])
    siding((3.88,-4.68,0),pi/2,12.57,.46,6.07,
           [(1.56,[1.19,4.43]),(4.71,[1.19,4.43]),(7.11,[4.43]),(10.84,[1.19,4.43])])
    siding((3.88,7.89,0),pi,7.76,.46,6.12,[(1.9,[1.17,4.45]),(5.96,[4.45])])

    # North-south crest and gable boards terminating on its underside.
    roof = Mesh('rakes')
    roof.extrude([(-3.87,6.02),(3.87,6.02),(3.87,6.13),(.08,8.46),(-3.87,6.13)],
                 -4.665,7.875,'clapboard',paint)
    for y in (-4.18,4.24):
        roof.extrude([(y,6.11),(.08,8.61),(.08,8.46),(y,5.96)],
                     -5.04,8.19,'roof_asphalt',grey)
        roof.box(-5.06,8.21,y-.042,y+.042,5.91,6.12,'wood',white)
        for x in (-5.07,8.19):
            roof.extrude([(y,6.12),(.08,8.62),(.08,8.41),(y,5.91)],x,x+.03,'paint',white)
    q.add(roof,yaw=pi/2)
    for x in [-3.84,3.84]:
        for y in [-4.64,7.85]:
            box(x-.089,x+.089,y-.09,y+.09,.42,6.113,'paint',white)
        box(x-.085,x+.085,-4.72,7.91,3.506,3.619,'wood','#cac9c3')
    # Three facets of the dark porch hip. Its high edge abuts the gable.
    a,b,c,d = (-4.16,-7.45,3.49),(4.08,-7.45,3.49),(4.08,-4.58,3.49),(-4.16,-4.58,3.49)
    l,r = (-1.54,-4.58,4.53),(1.46,-4.58,4.53)
    for face in [[a,b,r,l],[b,c,r],[d,a,l]]:
        q.poly(face,'roof_asphalt','#4a5053')
    box(-4.17,4.09,-7.48,-7.36,3.31,3.49,'paint',white)
    for x in (-4.15,4.065):
        box(x-.04,x+.04,-7.44,-4.59,3.32,3.49,'paint',white)
    box(-4.14,4.05,-7.39,-4.65,3.27,3.34,'wood','#bebeb6')
    box(-3.89,-1.974,-7.12,-4.66,.287,.46,'wood','#81786d')
    for y in (-7.,-4.86):
        box(-3.87,-3.72,y-.075,y+.075,-.48,3.29,'wood',white)
        if not lod:
            box(-3.92,-3.67,y-.121,y+.121,.45,.69,'wood','#c7c5c0')
            box(-3.94,-3.65,y-.135,y+.135,3.11,3.28,'wood',white)
    # Edge 3 drops from east to west at the porch. Full swing between rails.
    for j in range(4):
        box(-3.68,-2.09,-8.4+j*.32,-8.08+j*.32,-.49,-.155+j*.154,'concrete','#99978e')
    for x in (-3.695,-2.07):
        for y,z in [(-8.29,.76),(-7.09,1.36)]:
            box(x-.028,x+.028,y-.028,y+.028,-.47,z,'metal',iron)
        q.tube((x,-8.34,.72),(x,-7.03,1.36),.036,n=6,slot='metal',color=iron)
    if not lod:
        for y in [-6.89,-6.56,-6.23,-5.9,-5.57,-5.24]:
            box(-3.82,-3.775,y-.026,y+.026,.434,1.34,'wood',white)
        box(-3.85,-3.743,-7,-4.81,1.32,1.403,'wood',white)
        box(-2.21,-2.02,-4.88,-4.67,2.16,2.43,'lit_glass','#dfc9a3')
        box(-2.25,-1.98,-4.9,-4.65,2.43,2.51,'metal',iron)
        for x in (-3.96,3.96):
            box(x-.059,x+.059,7.74,7.86,.04,6.02,'metal','#aeafa9')
    # Low west bay and shorter rear projection in the classified returns.
    for a,c,y,v,h,t in [(3.84,4.99,.93,4.19,4.15,3.66),(-3.22,-.46,7.84,9.76,4.23,3.22)]:
        box(a,c,y,v,-.49,.53,'block','#85837d')
        box(a,c,y,v,.53,t-.11,'clapboard',paint)
        if a>0:
            wing = Mesh('west')
            wing.extrude([(-c,t),(-a-.014,h),(-a-.014,t-.15),(-c,t-.15)],y,v,'clapboard',paint)
            wing.extrude([(-c-.16,t-.06),(-a,h),(-a,h-.12),(-c-.16,t-.18)],y-.16,v+.16,'roof_asphalt',grey)
            q.add(wing,yaw=pi/2)
        else:
            q.extrude([(y+.012,t-.15),(v,t-.15),(v,t),(y+.012,h)],a,c,'clapboard',paint)
            q.extrude([(y,h+.03),(v+.18,t-.05),(v+.18,t-.18),(y,h-.1)],a-.19,c+.19,'roof_asphalt',grey)
    if not lod:
        box(-4.2,4.1,-7.56,-7.43,3.36,3.48,"metal","#c3c5c4")
        box(3.78,3.887,-7.25,-7.115,.12,3.39,"metal","#c1c4c2")
        q.tube((3.83,-7.2,3.32),(3.83,-7.49,3.42),.053,slot="metal",color="#c1c4c2")
    for x in (-1.97,3.78):
        box(x-.07,x+.07,-7.14,-6.97,.43,3.39,'paint',white)
    if not lod:
        for x in (-3.96,3.96):
            box(x-.054,x+.054,-4.64,7.88,5.94,6.059,'metal','#b4b5b3')
        for z in (1.31,1.56,1.81):
            box(-2.47,-1.18,9.74,9.84,z,z+.18,'wood','#b9b7ae')
        for j in range(3):
            box(-3.54,-3.16,7.858,7.99,.83+j*.34,1.12+j*.34,'metal','#92928a')
    m.add(q,yaw=pi+.035)
