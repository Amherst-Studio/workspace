"""Slate cross roof over an uphill entrance. Evidence, measurements and designed elevations in out/research/toa-9667.md."""
NAME = 'cloud_toa_9667'
IDS = ['toa-9667']
wall, trim, roof, leaf, glass = '#fbfcf7 #fcfbf4 #bfc6b5 #214639 #354552'.split()

from mesh import Mesh
from math import pi, sin, cos

def build(b, lod, target, pieces):
    m = Mesh()
    box = m.box
    def slab(points, depth=.15, material='roof_slate', tone=roof):
        low = [(x,y,z-depth) for x,y,z in points]
        m.poly(points, material, tone)
        m.poly(low[::-1], 'paint', trim)
        for j,a in enumerate(points):
            k = (j+1)%len(points)
            m.poly([low[j],low[k],points[k],a], 'paint', trim)

    def block(x,X,y,Y,h):
        box(x,X,y,Y,-1.28,.51,'concrete','#88837b','ud')
        box(x,X,y,Y,.51,h,'clapboard',wall,'d')

    def opening(x,y,z,w,h,angle=0,door=False,bays=1):
        f = Mesh()
        def part(l,r,d,D,a,b,c=trim,slot='paint'):
            f.box(l,r,-D,-d,a,b,slot,c,'b' if not lod else 'bdulr')
        a = w/2
        part(-a,a,-.012,.035,.012,h-.012,leaf if door else glass,'wood' if door else 'glass')
        for u in [-a,a]:
            part(u-.068,u+.068,-.024,.145,0,h)
        part(-a-.09,a+.09,-.015,.18,h,h+.105)
        part(-a-.08,a+.08,-.02,.21,-.07,0)
        if not lod:
            for i in range(1,bays):
                u = -a+i*w/bays
                part(u-.044,u+.044,.014,.12,.008,h-.048)
            if door:
                part(-a+.12,a-.12,.032,.055,.91,h-.14,glass,'glass')
                for u in [-.18,.18]:
                    part(u-.135,u+.135,.03,.067,.14,.76,leaf,'wood')
                part(a-.16,a-.085,.03,.11,.83,1.07,'#aa9062','metal')
                f.tube((a-.12,-.1,.95),(a-.12,-.18,.95),.04,slot='metal',color='#c5aa79')
            else:
                part(-a,a,.02,.102,h*.49,h*.49+.064)
                part(-a,a,.02,.085,h-.05,h-.008)
                for i in range(bays):
                    u = -a+(i+.5)*w/bays
                    part(u-.018,u+.018,.03,.062,h*.53,h-.064)
        m.add(f,(x,y,z),angle)

    # Offset high front gable and the deeper rear bar
    def ridge(l,r,a,b,x,z,k):
        q=Mesh()
        bottom=min(z-(x-l)*k,z-(r-x)*k)-.2
        q.extrude([(-r,bottom),(-r,z-(r-x)*k-.17),(-x,z-.17),
                   (-l,z-(x-l)*k-.17),(-l,bottom)],a,b,'clapboard',wall)
        m.add(q,yaw=pi/2)
        for i,j in [(l-.31,x),(x,r+.31)]:
            slab([(u,v,z-abs(u-x)*k) for u,v in [(i,a-.42),(j,a-.42),(j,b+.33),(i,b+.33)]],.18)
        return bottom
    h=ridge(-3.94,5.61,-1.16,6.92,.62,10.8,.742)
    block(-3.94,5.61,-1.16,6.92,h)
    u=ridge(-5.05,-.22,-7.26,-1.22,-2.55,10.79,1.08)
    block(-5.05,-.22,-7.26,-1.22,u)
    # Great transverse roof with shallow end returns
    block(-6.37,6.59,-1.87,1.82,7.15)
    block(-5.17,6.58,1.81,2.73,7.1)
    block(-5.04,6.58,-3.09,-1.85,7.12)
    block(-.23,5.04,-4.89,-3.08,7.68)
    # Cropped central hip between the projecting side ridges
    a,b1,c,d=(-5.31,-5.27,8.24),(5.55,-5.27,8.24),(5.55,3.37,7.36),(-5.31,3.37,7.36)
    l,r=(-1.18,-1.32,11.63),(1.13,-1.32,11.63)
    for plane in ([a,b1,r,l],[b1,c,r],[c,d,l,r],[d,a,l]):
        slab(plane,.19)
    box(-4.99,5.03,-4.88,2.71,7.08,7.62,'clapboard',wall)
    for x,X,y,Y,z in [(-6.37,-2.06,-1.87,1.82,9.56),(3.68,6.59,-3.08,2.73,10.46)]:
        m.extrude([(y,7.13),(y,7.48),(-.12,z-.17),(Y,7.49),(Y,7.13)],x,X,'clapboard',wall)
        for a,b1,c,d in [(y-.33,-.12,7.36,z),(-.12,Y+.33,z,7.36)]:
            slab([(x-.32,a,c),(X+.32,a,c),(X+.32,b1,d),(x-.32,b1,d)],.18)
    box(.18,1.08,-.79,.5,10.03,12.83,'brick','#865a43')
    box(.13,1.13,-.84,.55,12.81,12.98,'brick','#785140')
    # Side service room stepping down toward the west
    block(-7.03,-3.95,2.28,5.68,3.76)
    block(-4.81,-3.94,5.68,6.91,3.77)
    slab([(-7.38,2.08,4),(-3.69,2.08,4.74),(-3.69,5.98,4.74),(-7.38,5.98,4)])
    box(-5,-3.85,5.91,7.16,3.74,4.06,'metal','#95968b')
    q=Mesh()
    q.extrude([(3.95,3.76),(3.95,4.55),(7.03,3.88),(7.03,3.76)],2.28,5.68,'clapboard',wall)
    m.add(q,yaw=pi/2)
    opening(-7.03,4.03,1.14,2.12,1.74,-pi/2,bays=3)
    opening(-5.62,5.68,.91,1.07,1.52,pi)
    # East porch and upper enclosed projecting room
    box(-.23,5.05,-7.26,-4.87,-.65,.86,'wood',leaf)
    box(-.21,2.58,-6.98,-4.88,4,6.18,'clapboard',wall)
    slab([(-.48,-7.54,4.09),(5.34,-7.54,4.09),(5.34,-4.81,4.42),(-.48,-4.81,4.42)],.2,'metal','#c2c7c7')
    slab([(-.41,-7.32,6.84),(2.82,-7.32,6.84),(2.82,-4.7,8.41),(-.41,-4.7,8.41)],.19)
    m.extrude([(-6.98,6.18),(-4.88,6.18),(-4.88,8.07),(-6.98,6.87)],-.21,2.58,'clapboard',wall)
    for x in [.02,2.27,4.9]:
        box(x-.067,x+.067,-7.17,-7.04,.84,4,'wood',trim)
        if not lod:
            for r,z in [(.12,.86),(.093,1.38),(.1,3.47),(.14,3.78)]:
                box(x-r,x+r,-7.1-r,-7.1+r,z,z+.16,'wood',trim)
            for k in [-1,1]:
                m.tube((x,-7.11,3.48),(x+.4*k,-7.11,3.93),.052,n=7,color=trim)
    # Four rises across a small crossfall at the uphill walk.
    stairs=Mesh()
    for j in (1,2,3):
        left=.86+(.185-.86)*j/4
        right=.86+(.156-.86)*j/4
        stairs.extrude([(-2.13,-.39),(-.02,-.39),(-.02,left),(-2.13,right)],
                       -7.26-.31*j,-6.95-.31*j,'wood',leaf)
    m.add(stairs,yaw=pi/2)
    opening(1.02,-4.89,.91,1.03,2.35,door=True)
    opening(3.64,-4.89,1.34,1.32,1.89)
    opening(3.85,-4.89,4.44,.8,1.67)
    opening(1.2,-6.98,4.43,1.5,1.55,bays=2)
    for j in [0,1]:
        z=1.38+3.36*j
        for x in [-3.26,-1.93]:
            opening(x,-7.26,z,.89,2.02)
        for x in [-4.23,-1.29]:
            box(x,x+.42,-7.39,-7.25,z-.03,z+2.08,'wood',leaf)
        for y in [-5.81,-3.58]:
            opening(-5.05,y,z,.95,1.72,-pi/2)
        for x in [-2.73,-.69,2.23,4.34]:
            opening(x,6.92,z-.31,1.03,1.72,pi)
        for y in [-2.16,.03,1.74]:
            opening(6.59,y,z-.13,.92,1.81,pi/2)
        for y in [4,5.88]:
            opening(5.61,y,z-.25,.96,1.7,pi/2)
        opening(-6.37,-.1,z,1.98,1.8,-pi/2,bays=2)
    opening(.73,6.92,7.69,1.2,1.62,pi,bays=2)
    opening(-2.55,-7.26,8.21,.89,1.39)
    opening(6.59,-.12,7.64,.84,1.54,pi/2)
    opening(-3.94,4.02,5.09,1.06,1.56,-pi/2)
    for j in range(2 if lod else 15):
        x=.04+j*(2.37 if lod else .17)
        box(x,x+.042,-7.32,-7.26,4.11,4.71,'wood',trim)
    box(-.04,2.53,-7.36,-7.23,4.68,4.77,'wood',trim)
    m.extrude([(-4.89,7.68),(-3.08,7.68),(-3.08,8.41),(-4.89,8.41)],-.23,5.04,'clapboard',wall)
    for x in [.32,1.77]:
        box(x-.07,x+.07,-5.12,-4.86,2.48,2.75,'metal',leaf)
        box(x-.061,x+.061,-5.14,-5.1,2.52,2.7,'lit_glass','#eedebb')
    for x in [3.12,4.31]:
        box(x,x+.26,-5.04,-4.87,4.39,6.15,'wood',leaf)
    if not lod:
        for x in [-3.77,5.42]:
            m.tube((x,7.01,-1.17),(x,7.01,6.94),.062,n=8,color=trim)
        for x in [-2.7,2.25]:
            opening(x,6.92,-.27,.83,.38,pi)
        box(5.61,5.79,3.19,3.55,.56,1.18,'metal','#838686')
        m.tube((5.69,3.36,-.97),(5.69,3.36,.58),.044,slot='metal',color='#777777')
    target.add(m,yaw=1.79996414)
