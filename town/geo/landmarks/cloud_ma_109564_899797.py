"""Offset Greek Revival end and lower rear ell on West Street."""
from mesh import Mesh
from math import pi

IDS = ['ma-109564_899797']
NAME = 'cloud_ma_109564_899797'


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box
    siding, white, glass = '#939fa8', '#e6e0ce', '#53636d'
    shingles = '#746f69'
    # Roof sections measured normal to the two parallel ridges.
    def slopes(x0,x1,points):
        for (a,z),(c,t) in zip(points,points[1:]):
            p = [(a,z),(c,t),(c,t-.145),(a,z-.145)]
            h.extrude(p,x0,x1,'roof_asphalt',shingles)
            for x in (x0-.08,x1):
                h.extrude(p,x,x+.08,'paint',white)
    slopes(-.25,12.19,[(-5.28,6.85),(-.75,9.49),(3.78,6.85)])
    slopes(-11.64,-.33,[(-2.91,4.26),(1.02,7.04),(4.47,4.58),(5.29,4.49)])
    slopes(-11.49,-.35,[(-6.12,2.87),(-2.48,3.75)])
    slopes(-.12,8.22,[(-7.45,3.13),(-4.46,3.65)])
    box(6.55,7.39,-1.96,-1.17,8.72,10.04,'brick','#985e49')
    box(6.48,7.46,-2.03,-1.10,10.04,10.16,'stone','#766759')

    for a,c,d,e,z in [(-.25,11.77,-4.47,3.55,6.36),
                      (-11.35,-.25,-2.48,3.56,4.28),
                      (-11.35,-1.5,3.56,5.07,4.28),
                      (-8.51,-.25,-4.47,-2.48,3.09)]:
        box(a,c,d,e,-.55,.32,'stone','#89877b')
        box(a,c,d,e,.32,z,'clapboard',siding)
    h.extrude([(-4.47,6.36),(-4.47,7.21),(-.75,9.38),(3.55,6.88),(3.55,6.36)],-.25,11.77,'clapboard',siding)
    h.extrude([(-2.48,4.28),(-2.48,4.45),(1.02,6.93),(3.56,5.12),(3.56,4.28)],-11.35,-.25,'clapboard',siding)
    h.extrude([(3.56,4.28),(3.56,5.12),(4.47,4.47),(5.07,4.40),(5.07,4.28)],-11.35,-1.50,'clapboard',siding)
    h.extrude([(-4.47,3.09),(-4.47,3.16),(-2.48,3.64),(-2.48,3.09)],-8.51,-.25,'clapboard',siding)
    # Enclosed tympanum over a full-width, stepped entablature.
    h.extrude([(-5.22,6.7),(-5.22,6.77),(-.75,9.38),(3.72,6.77),(3.72,6.7)],11.77,12.13,'paint','#797c80')
    for z,w,t in [(5.81,.12,.3),(6.11,.15,.26),(6.37,.39,.33)]:
        box(11.77,11.77+w,-5.24 if z>6.3 else -4.54,3.75 if z>6.3 else 3.66,z,z+t,'paint',white if z!=6.11 else siding)
    for y in (-4.48,3.14):
        box(11.77,11.89,y,y+.42,.26,5.67,'wood',white)
        box(11.77,11.94,y-.04,y+.46,5.67,5.8,'paint',white)
    # Sashes assembled in a south-facing plane.
    def window(x,y,z,w=.8,height=1.45,angle=0,fan=False):
        q=Mesh()
        r=w/2
        q.box(-r-.085,r+.085,-.065,0,0,height+.16,'paint',white)
        q.box(-r,r,-.08,-.065,.08,height+.08,'glass',glass)
        if not lod:
            q.box(-r-.13,r+.13,-.175,-.06,-.055,.02,'wood',white)
            q.box(-r-.12,r+.12,-.14,-.065,height+.13,height+.21,'wood',white)
            q.box(-r-.018,r+.018,-.11,-.08,height*.5+.05,height*.5+.1,'paint',white)
            for k in range(1,6 if fan else 1):
                u=-r+w*k/(6 if fan else 3)
                q.box(u-.012,u+.012,-.1,-.08,.1,height*.5+.05,'paint',white)
                q.box(u-.012,u+.012,-.1,-.08,height*.5+.1,height+.06,'paint',white)
            for u in (-r-.062,r+.032):
                q.box(u,u+.03,-.123,-.065,.02,height+.12,'wood',white)
        h.add(q,(x,y,z),angle)

    for y in (-3.03,-.48,2.05):
        for z in (1.08,3.99):
            window(11.77,y,z,angle=pi/2)
    window(12.13,-.75,7.03,1.58,.76,pi/2,True)
    if not lod:
        box(11.85,12.13,-.75,-.2,4.08,4.37,'metal','#c5c0af')
        for k in range(7):
            box(12.13,12.15,-.71,-.25,4.11+k*.033,4.125+k*.033,'metal','#545756')
    for x in (1.1,3.7,6.3,8.81,10.67):
        for z in (1.03,4):
            window(x,3.55,z,angle=pi)
            if x!=1.1 or z==4:
                window(x,-4.47,z)
    for x in (-9.56,-6.4,-3.4):
        window(x,5.07,1.08,1.02,angle=pi)
    for x in (-6.78,-4.1,-1.82):
        window(x,-4.47,1.04,.93,1.22)
    for y in (-.87,2.74):
        window(-11.35,y,.96,.92,1.37,-pi/2)
    for x in (-11.17,-8.73,-5.78,-2.85,-.61):
        box(x-.065,x+.065,-5.92,-5.79,-.48,2.8,"wood",white)
    box(-11.41,-.41,-5.97,-5.73,2.61,2.79,"paint",white)
    # Low return visible in the southern strip of classified returns.
    box(.49,1.71,-4.58,-4.47,.34,2.68,'paint',white)
    box(.61,1.59,-4.62,-4.58,.34,2.54,'wood','#3b4a50')
    box(.72,1.48,-4.64,-4.62,1.46,2.39,'glass',glass)
    box(.23,1.97,-5.77,-4.47,-.24,.34,'stone','#a29b8e')
    box(.23,1.97,-6.1,-5.77,-.24,.165,'stone','#a29b8e')
    for x in (.15,2.6,5.24,7.91):
        box(x-.085,x+.085,-7.21,-7.04,-.5,3.06,'wood',white)
        box(x-.16,x+.16,-7.28,-6.97,-.54,.19,'stone','#88867c')
        box(x-.15,x+.15,-7.25,-6.99,2.84,3.04,'paint',white)
    box(-.1,8.19,-7.31,-6.96,2.96,3.12,'wood',white)
    if not lod:
        for x in (.71,1.14):
            box(x,x+.35,-4.67,-4.62,.5,1.29,'wood','#4e6068')
        h.tube((1.48,-4.62,1.33),(1.48,-4.75,1.33),.046,color='#b69257')
        box(1.85,2.01,-4.69,-4.47,1.98,2.29,'lit_glass','#edd4a5')
    m.add(h,yaw=.033)
