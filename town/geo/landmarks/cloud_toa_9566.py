"""Steep cedar cross gables and a low west verandah."""
from math import pi,radians,sin,cos
from mesh import Mesh
NAME='cloud_toa_9566'
IDS=['toa-9566']

def build(b,lod,m,pieces):
    t=Mesh()
    B=t.box
    lime='#d3c6a8'
    cedar='#dbccaa'
    chalk='#f6f2dd'
    def stucco(x,X,y,Y,h):
        B(x,X,y,Y,-2.14,.64,'stone','#786956')
        B(x,X,y,Y,.64,h,'stucco',lime)
    stucco(-7.69,6.11,-5.32,5.88,7)
    # Wall tops intersect the underside at the inset, not the barge edge.
    t.extrude([(-5.32,7),(.38,11.78),(5.88,7.16),(5.88,7)],-7.69,6.11,'stucco',lime)
    t.extrude([(-5.81,6.59),(.38,11.78),(6.37,6.75),(6.37,6.97),(.38,12),(-5.81,6.81)],-8.08,6.49,'roof_asphalt',cedar)
    def cross(x,f,g,w,h,s):
        q=Mesh()
        e=h-w*s
        q.extrude([(-x-w,6.87),(-x+w,6.87),(-x+w,e-.16),(-x,h-.16),(-x-w,e-.16)],f,g,'stucco',lime)
        E=e-.35*s
        q.extrude([(-x-w-.35,E-.16),(-x,h-.16),(-x+w+.35,E-.16),(-x+w+.35,E),(-x,h),(-x-w-.35,E)],f-.33,g+.33,'roof_asphalt',cedar)
        for depth in ([f-.34] if f<0 else [g+.34]):
            for j in [-1,1]:
                q.tube((depth,-x,h-.1),(depth,-x+j*(w+.35),E-.1),.097,n=6,color=chalk)
        t.add(q,yaw=pi/2)
    cross(.08,-5.43,-.96,4.5,10.82,.812)
    cross(-3.13,1.18,5.74,2.28,10.91,1.04)
    cross(3.04,1.27,5.74,2.31,10.69,1.02)
    B(4.09,5.05,-.26,.66,9.3,13.34,'brick','#894833')
    B(4.01,5.13,-.34,.74,13.34,13.53,'brick','#723828')
    # North low return, falling towards the approach.
    stucco(6.11,10.05,-4.53,-.88,3.3)
    u=Mesh()
    u.extrude([(-10.05,3.3),(-6.11,3.3),(-6.11,5.68),(-10.05,3.45)],-4.53,-.88,'stucco',lime)
    u.extrude([(-10.35,3.28),(-5.97,5.76),(-5.97,5.94),(-10.35,3.46)],-4.77,-.64,'roof_asphalt',cedar)
    t.add(u,yaw=pi/2)
    t.extrude([(5.8,4.48),(9.34,4.19),(9.34,4.39),(5.8,4.68)],-7.55,6.13,'roof_seam','#565348')
    B(-7.44,6,5.88,9.22,.42,.67,'wood','#817264')
    for x in [-7.26,-4.02,-.76,2.5,5.8]:
        B(x-.105,x+.105,8.86,9.07,-2.3,4.27,'paint',chalk)
    for x in [-7.26,-.76,5.8]:
        B(x-.18,x+.18,6.01,6.37,-2.19,.42,"stone","#756857")
    for z in [.8,1.55]:
        B(-7.33,5.9,8.9,9.03,z,z+.075,'wood','#9d876a')
    for j in range(1,23 if lod else 73):
        x=-7.32+13.2*j/(23 if lod else 73)
        B(x-.024,x+.024,8.94,9,.875,1.55,'wood','#917153')
    def casement(x,y,z,a=0,w=1.09,h=1.49):
        q=Mesh()
        d=w/2
        q.box(-d,d,-.064,.02,0,h,'glass','#353b37',skip='b')
        for k in [-d,d]:
            q.box(k-.064,k+.064,-.144,.025,-.06,h+.06,'paint',chalk,skip='b')
        if not lod:
            for v in [0,h]:
                q.box(-d-.13,d+.13,-.17,.03,v-.055,v+.055,'paint',chalk,skip='b')
            q.box(-.031,.031,-.115,.011,.02,h-.02,'paint',chalk,skip='b')
            for f in [.33,.66]:
                q.box(-d+.02,d-.02,-.09,.01,f*h-.02,f*h+.02,'paint',chalk,skip='b')
        t.add(q,(x,y,z),a)
    for x in [-6.49,-4.99,-2.06,.11,2.23,4.93]:
        casement(x,-5.32,4.69)
        if abs(x)>.2 and x!=-2.06:
            casement(x,-5.32,1.5)
    casement(.08,-5.43,8.02,0,.74,1.09)
    for x in [-3.13,3.04]:
        casement(x,5.74,8.31,pi,1.19,1.11)
    for x in [-5.94,-3.26,-.71,2.05,4.55]:
        for z in [1.44,4.78]:
            casement(x,5.88,z,pi,1.45)
    for z in [1.49,4.83]:
        for y in [-3.69,-.92,1.74,4.32]:
            casement(-7.69,y,z,-pi/2)
            if y>0 or z>4:
                casement(6.11,y,z,pi/2)
    casement(10.05,-2.68,1.24,pi/2,1.44)
    casement(8.01,-4.53,1.14)
    casement(8.01,-.88,1.14,pi)
    # Round eastern light in a segmented white reveal.
    def circle(r,y):
        return [(-2.06+r*cos(i*pi/12),y,2.75+r*sin(i*pi/12)) for i in range(24)]
    t.poly(circle(.59,-5.41),'glass','#374342')
    outside,inside=circle(.69,-5.5),circle(.55,-5.5)
    outer,inner=circle(.69,-5.31),circle(.55,-5.31)
    for j in range(24):
        t.poly([outside[j-1],outside[j],inside[j],inside[j-1]],'paint',chalk)
        t.poly([outside[j-1],outer[j-1],outer[j],outside[j]],"paint",chalk)
        t.poly([inside[j],inner[j],inner[j-1],inside[j-1]],"paint",chalk)
    B(-2.09,-2.03,-5.46,-5.31,2.19,3.31,'paint',chalk)
    B(-2.6,-1.52,-5.47,-5.3,2.72,2.78,'paint',chalk)
    B(-.68,.84,-5.47,-5.3,.65,3.4,'paint',chalk)
    B(-.54,.7,-5.51,-5.46,.66,3.23,'wood','#60402e')
    for x in [-.42,.14]:
        B(x,x+.44,-5.54,-5.5,1.82,3.02,'glass','#394442')
    for x in [-.91,1.07]:
        B(x-.09,x+.09,-5.53,-5.31,2.56,2.86,"lit_glass","#edd291")
        B(x-.12,x+.12,-5.56,-5.3,2.86,2.94,"metal","#46382d")
    B(.51,.61,-5.63,-5.49,1.63,1.81,'metal','#c59355')
    B(-1.04,1.2,-6.46,-5.32,-.35,.65,'stone','#897c71')
    # Fade the east walk crossfall to zero at the door landing.
    for j in [1,2]:
        y=-7.12+(j-1)*.33
        l=.195+(.65-.195)*j/3
        r=.112+(.65-.112)*j/3
        top=[(-.82,y,l),(.98,y,r),(.98,y+.33,r),(-.82,y+.33,l)]
        t.poly(top,'stone','#938675')
        for k in range(4):
            a,bottom=top[k-1],top[k]
            t.poly([a,(*a[:2],-.34),(*bottom[:2],-.34),bottom],'stone','#887765')
    m.add(t,yaw=radians(102))
