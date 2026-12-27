"""Amity Place, parking court. Five projecting gables on three ridge levels.
Town cards 1869 and 206 show the court and west end. Rear openings inferred.
"""
from math import pi, cos, sin
from mesh import Mesh

NAME = 'Amity Place court row'
IDS = ['toa-9381']
TRIM = '#e5e5dd'
SLATE = '#828797'
ROOF = '#696565'


def build(b,lod,m,pieces):
    # Local axes follow the long ridge. Keep all the small return walls.
    a = Mesh()
    angle = .099
    ring = [(x*cos(angle)+y*sin(angle),y*cos(angle)-x*sin(angle)) for x,y in b['ring']]
    for i,(u,v) in enumerate(zip(ring,ring[1:]+ring[:1])):
        base = -.57 if i<8 else -.47
        cap = 2.92 if i in (8,9,10,38,39,40) else 4.28
        for lo,hi,slot,c in [(-1.32,base,'concrete','#898582'),(base,cap,'clapboard',SLATE)]:
            a.poly([(*u,lo),(*v,lo),(*v,hi),(*u,hi)],slot,c)

    def ridge(l,r,y,half,h,slope,cross=False,base=4.22):
        t = Mesh()
        e = h-slope*half
        t.extrude([(y-half,base),(y+half,base),(y+half,e),(y,h),(y-half,e)],l,r,'clapboard',SLATE)
        for sign in (-1,1):
            end = y+sign*(half+.15)
            z = e-.15*slope
            t.extrude([(end,z),(y,h),(y,h+.105),(end,z+.105)],l-.14,r+.14,'roof_asphalt',ROOF)
            for x in (l-.17,r+.15):
                t.extrude([(end,z-.025),(y,h-.025),(y,h+.12),(end,z+.12)],x,x+.018,'paint',TRIM)
            t.box(l-.13,r+.13,end-.037,end+.037,z-.075,z+.085,'metal',TRIM)
        a.add(t,yaw=pi/2 if cross else 0)

    ridge(-13.26,-2.96,-1.50,5.29,8.79,.75)
    ridge(-2.96,7.86,-.98,5.39,9.32,.75,base=4.19)
    ridge(7.71,13.11,3.92,5.32,9.42,.75,base=4.15)

    def window(x,y,z,w,h,yaw=pi,door=False,shade='#485c70'):
        f = Mesh()
        k = w/2
        f.box(-k,k,-.085,.04,0,h,'wood' if door else 'glass',shade)
        if not lod:
            for u in (-k,k):
                f.box(u-.044,u+.044,-.171,.005,-.04,h+.04,'paint',TRIM)
            for s in (0,h):
                f.box(-k-.058,k+.058,-.19,.017,s-.037,s+.037,'paint',TRIM)
            if door:
                f.box(-.32,.32,-.107,-.083,.79,1.91,'glass','#354353')
                f.box(.34,.39,-.21,-.084,.88,.98,'metal','#c0a573')
                f.box(-.62,-.49,-.19,.012,1.54,1.81,'metal','#353737')
                f.box(-.595,-.51,-.201,-.18,1.57,1.77,'lit_glass','#ffe6b5')
            else:
                f.box(-k,k,-.14,-.065,h*.49,h*.49+.039,'wood',TRIM)
        a.add(f,(x,y,z),yaw)

    bays = [(-11.38,4.738,6.29,-.48),(-6.2,4.734,6.31,-.40),
            (-1.05,5.353,6.87,-.22),(4.22,5.351,6.91,-.05),(11.25,10.25,7.04,.02)]
    for j,(x,y,h,floor) in enumerate(bays):
        ridge(y-2.86,y,-x,1.87,h,.62,True,4.05-.02*j)
        for u in (-1.12,0,1.12):
            window(x+u,y,floor+.58,.98,1.59)
            window(x+u*.92,y,floor+3.15,.98 if u==0 else .81,1.70 if u==0 else 1.05)
        if not lod:
            for side in (-1,1):
                u=x+side*1.83
                a.box(u-.055,u+.055,y-.045,y+.068,floor-.05,h-1.14,'wood',TRIM)
            a.box(x-1.73,x+1.73,y+.01,y+.213,floor+.461,floor+.536,'paint',TRIM)
            a.box(x+1.73,x+1.81,y+.058,y+.146,floor-.18,h-1.26,'metal','#b6b9bc')
            for n in range(5):
                a.box(x-.19,x+.19,y+.002,y+.072,h-.64+n*.075,h-.59+n*.075,'metal','#93979a')
        dx=x+(2.58 if j<4 else -2.68)
        dy=(3.855,3.85,4.412,4.463,9.254)[j]
        window(dx,dy,floor,1,2.13,door=True,shade=TRIM if j==4 else '#453d3c')
        a.box(dx-.65,dx+.65,dy-.04,dy+1.09,-.96,floor-.018,'concrete','#948d82')

    # The two short ends have projecting one-storey gabled rooms.
    # Behind the low roofs the original end walls continue up to the attic.
    # Overlap the adjoining returns on each side of the break in the ring.
    a.box(-13.226,-13.06,-3.12,.86,2.69,4.32,'clapboard',SLATE)
    a.box(12.91,13.078,2.24,6.84,2.68,4.33,'clapboard',SLATE)
    for x,X,y,rot in [(-14.22,-12.83,-1.11,-pi/2),(12.78,14.19,4.54,pi/2)]:
        ridge(x,X,y,1.78 if x<0 else 2.14,4.51,.73,base=2.74)
        face=x if x<0 else X
        for u in (-.57,.57):
            window(face,y+u,.45,.89,1.5,rot)
        for u in (-.84,0,.84):
            window(-13.26 if x<0 else 13.11,y+u,5.27,.7,1.91 if not u else 1.13,rot)
    for j,(x,y) in enumerate([(-10.3,-7.77),(-5.2,-7.73),(-.1,-7.21),(5.15,-7.21),(10.3,-2.29)]):
        a.box(x-1.47,x+1.47,y-.01,y+1.34,4.18,4.51,'clapboard',SLATE)
        a.extrude([(y-.13,4.48),(y+1.44,5.77),(y+1.44,5.87),(y-.13,4.58)],x-1.57,x+1.57,'roof_asphalt',ROOF)
        for u in (-.65,.65):
            window(x+u,y,.16,1.07,1.61,0)
            window(x+u,y,2.87,.91,1.25,0)
        if not lod:
            a.box(x+1.32,x+1.41,y-.12,y-.018,-1.22,4.5,'metal',TRIM)
    for x,y,h in [(-8.3,-4.67,9.66),(-3.2,-4.6,9.65),(2,-4.22,10.12),(7,-4.06,10.11)]:
        a.box(x-.43,x+.43,y-.34,y+.34,5.9,h,'brick','#785543')
        a.box(x-.51,x+.51,y-.4,y+.4,h,h+.14,'concrete','#b6b3a9')
    m.add(a,yaw=angle)
