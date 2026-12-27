"""Two-storey hip with canted bay overlooking the southern aisle."""
from mesh import Mesh
from math import radians, atan2

NAME='cloud_toa_9169'
IDS=['toa-9169']


def build(b,lod,m,pieces):
    w=Mesh()
    pale='#dddcd0'
    trim='#ebe9df'
    green='#25352b'
    slate='#777675'
    def box(x,X,y,Y,z,Z,c=trim,s='paint'):
        w.box(x,X,y,Y,z,Z,s,c)

    box(-3.7,6.24,-5.9,6,-.55,1.03,'#805447','brick')
    box(-3.71,6.25,-5.91,6.01,1,7.02,pale,'clapboard')
    # Four planar slopes around a short nearly flat crown.
    e=[(-4.09,-6.28,7.08),(6.64,-6.28,7.08),(6.64,6.38,7.08),(-4.09,6.38,7.08)]
    h=[(.96,-1.94,9.79),(2.47,-1.94,9.79),(2.47,1.89,9.79),(.96,1.89,9.79)]
    for i in range(4):
        w.poly([e[i-1],e[i],h[i],h[i-1]],'roof_asphalt',slate)
    w.poly(h,'roof_membrane','#71716d')
    box(-4.09,6.64,-6.28,6.38,6.91,7.08,trim,'wood')
    box(-3.91,6.45,-6.11,6.2,6.72,6.97)
    for x in [-3.68,6.15]:
        box(x-.08,x+.08,-5.98,-5.88,1,6.85)

    # West cross hip rises above the main slope. Two isolated stack clusters.
    w.extrude([(-1.72,6.96),(1.59,6.96),(1.59,8.87),(-1.72,8.87)],-3.59,-.47,'clapboard',pale)
    a,b1,c,d=(-3.82,-1.92,8.96),(-.38,-1.92,8.96),(-.38,1.79,8.96),(-3.82,1.79,8.96)
    u,v=(-2.02,-.06,9.63),(-.38,-.06,9.63)
    for face in [[a,b1,v,u],[c,d,u,v],[d,a,u],[b1,c,v]]:
        w.poly(face,'roof_asphalt',slate)
    box(-3.82,-.38,-1.92,1.79,8.83,8.96)
    for x,y,z in [(1.13,-1.87,11.14),(.94,3.13,10.64)]:
        box(x-.41,x+.41,y-.52,y+.52,8.43,z,'#81574a','brick')
        box(x-.46,x+.46,y-.57,y+.57,z-.02,z+.08,'#aba69a','stone')

    # Narrow rear appendage and deep west porch.

    t=Mesh()
    t.extrude([(6.22,-.46),(8.19,-.46),(8.19,3.77),(6.22,4.56)],-5.3,-2.1,'clapboard',pale)
    t.extrude([(6.2,4.51),(8.4,3.62),(8.4,3.8),(6.2,4.69)],-5.51,-1.94,'roof_asphalt',slate)
    t.extrude([(-7.3,-.6),(-3.68,-.6),(-3.68,4.55),(-7.3,3.76)],-4.8,4.99,'clapboard','#b9ad8a')
    t.extrude([(-7.55,3.7),(-3.66,4.5),(-3.66,4.66),(-7.55,3.86)],-5,5.19,'roof_asphalt',slate)
    t.extrude([(-7.54,3.61),(-3.67,4.42),(-3.67,4.55),(-7.54,3.75)],5.02,5.18,'paint',trim)
    w.add(t,yaw=radians(-90))
    box(-7.35,-3.69,-5.04,4.87,-.59,.94,'#674738','brick')
    box(-7.57,-7.23,-5.17,4.99,3.59,3.78)
    # Dark screened return beneath the trees.
    box(-7.26,-3.74,-5.03,-4.96,1.12,3.51,'#343c38','glass')
    for x in [-7.22,-6.14,-5.04,-3.91]:
        box(x-.062,x+.062,-5.1,-4.95,.9,3.76+(x+7.22)*.21)
    box(-7.31,-3.72,-5.12,-4.98,.94,1.13)

    def sash(x,z,width,height,angle=0,y=-5.92,shutters=True):
        f=Mesh()
        a=width/2
        f.box(-a,a,-.05,.025,z,z+height,'glass','#38433e')
        for u in (-a,a):
            f.box(u-.046,u+.046,-.11,.04,z-.04,z+height+.04,'paint',trim)
            if shutters:
                p=u*1.53
                f.box(p-.19,p+.19,-.083,.03,z-.015,z+height+.02,'wood',green)
                if not lod:
                    for j in range(13):
                        v=z+.07+j*(height-.16)/13
                        f.box(p-.162,p+.162,-.104,-.074,v,v+.025,'paint','#334537')
        f.box(-a-.09,a+.09,-.16,.05,z-.11,z+.01,'paint',trim)
        f.box(-a-.07,a+.07,-.12,.06,z+height-.01,z+height+.1,'paint',trim)
        f.box(-a,a,-.086,-.036,z+height*.5,z+height*.5+.06,'paint',trim)
        if not lod:
            for u in (-a/3,a/3):
                f.box(u-.012,u+.012,-.068,-.046,z+.02,z+height-.02,'paint','#cbcabc')
        w.add(f,at=(x,y,0),yaw=angle)
    for x in (-1.32,1.13,4.44):
        sash(x,4.66,1,1.68)
    for x in (2.41,4.63):
        sash(x,1.64,.99,1.79)
    sash(-3.72,4.68,.92,1.65,radians(-90),-4.4)

    box(-7.29,-3.75,-5.078,-4.93,3.48,3.6)
    box(-7.32,-7.18,-4.96,4.78,.91,1.065)
    # Projected base, returns and roof follow ring vertices 3–8.
    P=[(-3.4,-5.87),(-3.4,-6.19),(-2.5,-6.19),(-1.91,-7.09),(.52,-7.09),(1.31,-5.87)]
    for i,(a,d) in enumerate(zip(P,P[1:])):
        for z,Z,col,slot in [(-.57,1.04,'#875445','brick'),(1.04,3.86,pale,'clapboard'),(3.86,4.05,trim,'wood')]:
            w.poly([(*a,z),(*d,z),(*d,Z),(*a,Z)],slot,col)
        if i>=2:
            x,y=(a[0]+d[0])/2,(a[1]+d[1])/2
            sash(x,1.55,1.78 if i==3 else .81,1.97,atan2(d[1]-a[1],d[0]-a[0]),y,False)
    w.poly([(x,y,4.05) for x,y in P],'roof_seam','#676d6e')
    box(-.72,-.66,-7.21,-7.08,1.54,3.54)
    m.add(w,yaw=radians(10.9))
